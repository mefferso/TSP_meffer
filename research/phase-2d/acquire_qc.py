#!/usr/bin/env python3
"""Download or verify private source snapshots. Emit metadata only, never prices or labels."""
import argparse
import csv
from collections import Counter
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import TextIOWrapper
import json
from pathlib import Path
import re
from subprocess import run
from zipfile import ZipFile
from xml.etree.ElementTree import iterparse

LOW, HIGH = date(1926, 7, 1), date(2021, 12, 31)
FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
BOARD = "https://www.federalreserve.gov/datadownload/Output.aspx?"
FRENCH_FILES = {
    "US": "F-F_Research_Data_Factors_daily",
    "US_SIZE": "Portfolios_Formed_on_ME_Daily",
    "DEV_EX_US": "Developed_ex_US_3_Factors_Daily",
    "DEV_ALL": "Developed_3_Factors_Daily",
}
PACKAGES = {
    "UST": ("H15", "bf17364827e38702b42a58cf8eaa3f78"),
    "CP_OLD": ("CP", "c8dcbf05aa8de87df183bac5ee207354"),
}
SDMX = {
    "H15": {"DTB3":"RIFSGFSM03_N.B","OLD_CP":"H0.RIFSPPCM03_N.B",
            "DGS10":"RIFLGFCY10_N.B","DGS2":"RIFLGFCY02_N.B","DGS3MO":"RIFLGFCM03_N.B"},
    "CP": {"DCPF3M":"RIFSPPFAAD90_N.B","DCPN3M":"RIFSPPNAAD90_N.B"},
}
FRED_QC = ("DTB3","DGS3MO","DGS2","DGS10","DCPN3M","DCPF3M",
           "H15H0RIFSPPCM03NB","DAAA","DBAA","VIXCLS")
# These FRED files, if separately downloaded by the researcher, are for
# checking metadata/data only, not model inputs or a source fallback.
VINTAGES = ("2009-01-09", "2021-12-31")
FACTORS = ("Mkt-RF","SMB","HML","RF")
MISSING = {"", ".", "NA", "ND", "N/A", "-99.99", "-999", "-999.0", "-999.00"}

def hashfile(path):
    result = sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 18), b""):
            result.update(chunk)
    return result.hexdigest()

def fetch(url, path):
    if path.exists():
        return
    tmp = path.with_suffix(".partial")
    try:
        run(["curl","--fail","--silent","--show-error","--location",
             "--max-time","90","--output",str(tmp),url],check=True)
        if not tmp.stat().st_size:
            raise ValueError(f"Empty response: {url}")
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)

def parsed_day(s):
    if re.fullmatch(r"\d{8}", s):
        return date.fromisoformat(f"{s[:4]}-{s[4:6]}-{s[6:]}")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        return date.fromisoformat(s)
    return None

def num(s):
    if s in MISSING:
        return None
    d = Decimal(s)
    if not d.is_finite():
        raise ValueError("Non-finite observation")
    return d

def add(rows, d, cells, cols):
    # Deliberately before numeric parsing, comparisons or hash of clipped data.
    if not LOW <= d <= HIGH:
        return
    if len(cells) != len(cols) or d in rows or (rows and d <= next(reversed(rows))):
        raise ValueError(f"Malformed, repeated or unordered observation date: {d}")
    rows[d] = tuple(num(x) for x in cells)

def ff(path, key):
    blocks, cols, section, release = {}, None, "factors", None
    with ZipFile(path) as z:
        members = [n for n in z.namelist() if n.lower().endswith(".csv")]
        if len(members) != 1:
            raise ValueError("Expected exactly one French CSV")
        with z.open(members[0]) as fp:
            for row in csv.reader(TextIOWrapper(fp, encoding="latin1")):
                if not row:
                    continue
                a, *b = [s.strip() for s in row]
                low = a.lower()
                if release is None and "database" in low:
                    release = a.rstrip(".")
                if "value weighted returns -- daily" in low:
                    section, cols = "vw", None
                elif "equal weighted returns -- daily" in low:
                    section, cols = "ew", None
                elif not a and b and (tuple(b) == FACTORS or (key=="US_SIZE" and
                      section in ("vw","ew") and {"Lo 30","Hi 30"} <= set(b))):
                    if len(set(b)) != len(b) or section in blocks:
                        raise ValueError("Duplicate French columns or section")
                    cols = b
                    blocks[section] = (cols, {})
                elif (d := parsed_day(a)) and cols is not None:
                    add(blocks[section][1], d, b, cols)
    if set(blocks) != ({"vw","ew"} if key == "US_SIZE" else {"factors"}) or not release:
        raise ValueError(f"Unexpected French {key} header")
    return blocks, release

def flat(path, board=False):
    cols, rows = None, {}
    with path.open(encoding="utf-8-sig") as fh:
        for row in csv.reader(fh):
            if not row:
                continue
            a, *b = [x.strip() for x in row]
            if a.lower() in ({"time period"} if board else {"observation_date","date"}):
                cols = b
                if len(set(cols)) != len(cols):
                    raise ValueError("Duplicate columns")
            elif (d := parsed_day(a)) and cols is not None:
                add(rows, d, b, cols)
    if not cols or not rows:
        raise ValueError(f"Missing expected dates/header: {path.name}")
    return cols, rows

def board_sdmx(path, release, keys):
    wanted = {v:k for k,v in keys.items()}
    blocks, statuses, meta, active, prepared = {}, {}, {}, None, None
    with ZipFile(path) as z, z.open(f"{release}_data.xml") as inp:
        for evt, el in iterparse(inp, events=("start","end")):
            tag=el.tag.rsplit("}",1)[-1]
            if evt=="start" and tag=="Series":
                name=el.attrib.get("SERIES_NAME")
                active=wanted.get(name)
                if active:
                    if active in blocks or el.attrib.get("FREQ")!="9" or el.attrib.get("UNIT_MULT")!="1":
                        raise ValueError("Unexpected daily SDMX series metadata")
                    blocks[active]=([active],{})
                    statuses[active]=Counter()
                    meta[active]=dict(el.attrib)
            if evt!="end":
                continue
            if tag=="Prepared":
                prepared=el.text
            if tag=="Obs" and active:
                day=parsed_day(el.attrib["TIME_PERIOD"])
                if day is None:
                    raise ValueError("Non-daily date in SDMX daily series")
                if LOW <= day <= HIGH:
                    status=el.attrib["OBS_STATUS"]
                    statuses[active][status]+=1
                    # Missing/withheld observations are not numeric outliers.
                    cells=[el.attrib["OBS_VALUE"]] if status=="A" else [""]
                    if status=="A" and cells[0] in {"-9999","-99999"}:
                        raise ValueError("Unexpected accepted SDMX sentinel")
                    add(blocks[active][1],day,cells,[active])
            if tag=="Series":
                active=None
            el.clear()
    if set(blocks)!=set(keys) or not prepared:
        raise ValueError(f"Missing requested SDMX metadata in {release}")
    return blocks,statuses,meta,prepared

def col(block, name):
    cols, rows = block
    ix = cols.index(name)
    return {d: v[ix] for d, v in rows.items() if v[ix] is not None}

def descriptor(keys):
    s = sorted(keys)
    return {"first": s[0].isoformat() if s else None,
            "last": s[-1].isoformat() if s else None, "n": len(s)}

def stats(block):
    cols, rows = block
    h = sha256()
    h.update(("date," + ",".join(cols) + "\n").encode())
    for d, v in rows.items():
        h.update((str(d)+","+",".join("" if x is None else str(x.normalize())
                                     for x in v)+"\n").encode())
    return {**descriptor(rows), "normalized_sha256":h.hexdigest(),
            "calendar": {**dict(Counter(d.strftime("%a") for d in rows)),
                         "last_saturday": max((str(d) for d in rows if d.weekday()==5),
                                              default=None)},
            "columns": {c:{**descriptor(col(block,c)), "na":len(rows)-len(col(block,c))}
                        for c in cols}}

def intersect(*series):
    return set.intersection(*(set(s) for s in series))

def check_overlap(a, b):
    dates = intersect(a,b)
    return {**descriptor(dates),"unequal":sum(a[d]!=b[d] for d in dates),
            "difference_gt_0_01_native_units":sum(abs(a[d]-b[d])>Decimal("0.01") for d in dates)}

def window(anchor, *series):
    shared=intersect(anchor,*series)
    if not shared:
        raise ValueError("Empty common window")
    lo, hi = min(shared), max(shared)
    return {**descriptor(shared), "anchor_missing_in_span":sum(lo<=d<=hi and d not in shared
                                                                for d in anchor)}

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source-dir", required=True, type=Path,
                     help="Private cache outside repository")
    cli.add_argument("--fetch", action="store_true",help="Download missing direct provider sources")
    cli.add_argument("--output",required=True,type=Path)
    ns=cli.parse_args()
    ns.source_dir.mkdir(parents=True,exist_ok=True)
    out={"cutoff_exclusive":"2022-01-01","inputs":{},"checks":{}}
    blocks={}
    for key,name in FRENCH_FILES.items():
        name += "_CSV.zip"
        p=ns.source_dir/name
        url=FRENCH+name
        if ns.fetch:
            fetch(url,p)
        blk, release=ff(p,key)
        blocks[key]=blk
        out["inputs"][key]={"url":url,"bytes_sha256":hashfile(p),
                             "provider_release":release,
                             "sections":{k:stats(v) for k,v in blk.items()}}
    for oldkey,key in (("FIZ_US","US"),("FIZ_US_SIZE","US_SIZE")):
        name=FRENCH_FILES[key]+"_CSV.zip"
        url=FRENCH.replace("/ftp/","/ftp_202412/")+name
        p=ns.source_dir/("FIZ_"+name)
        if ns.fetch:
            fetch(url,p)
        blk,release=ff(p,key)
        blocks[oldkey]=blk
        out["inputs"][oldkey]={"url":url,"bytes_sha256":hashfile(p),"provider_release":release,
                              "sections":{k:stats(v) for k,v in blk.items()}}
    for key,(rel,pkg) in PACKAGES.items():
        url=(BOARD+f"rel={rel}&series={pkg}&lastobs=&from=07/01/1926&to=12/31/2021"
             "&filetype=csv&label=include&layout=seriescolumn&type=package")
        p=ns.source_dir/(pkg+".csv")
        if ns.fetch:
            fetch(url,p)
        blk=flat(p,board=True)
        blocks[key]=blk
        out["inputs"][key]={"url":url,"bytes_sha256":hashfile(p),"data":stats(blk)}
    direct={}
    for rel,names in SDMX.items():
        url=BOARD+f"rel={rel}&filetype=zip"
        p=ns.source_dir/f"{rel}-all.zip"
        if ns.fetch:
            fetch(url,p)
        blk,status,meta,prepared=board_sdmx(p,rel,names)
        out["inputs"]["BOARD_"+rel]={"url":url,"bytes_sha256":hashfile(p),
            "compressed_bytes":p.stat().st_size,"provider_prepared":prepared,
            "series":{k:{"source_fields":meta[k],"observation_status":dict(status[k]),
                         "data":stats(v)} for k,v in blk.items()}}
        direct.update({k:col(v,k) for k,v in blk.items()})
    fred={ }
    for key in FRED_QC:
        p=ns.source_dir/(key+".csv")
        if p.is_file():
            blk=flat(p)
            fred[key]=col(blk,key)
            out["inputs"]["QC_FRED_"+key]={"role":"QC only; not model input",
                "url":f"https://fred.stlouisfed.org/series/{key}",
                "bytes_sha256":hashfile(p),"data":stats(blk)}
    vint={}
    for v in VINTAGES:
        p=ns.source_dir/f"DTB3-{v}.csv"
        if p.is_file():
            blk=flat(p)
            vint[v]=col(blk,blk[0][0])
            out["inputs"]["QC_ALFRED_"+v]={"role":"QC only; not model input",
                "bytes_sha256":hashfile(p),"data":stats(blk)}
    us=col(blocks["US"]["factors"],"Mkt-RF")
    rf=col(blocks["US"]["factors"],"RF")
    sz=blocks["US_SIZE"]["vw"]
    ex=col(blocks["DEV_EX_US"]["factors"],"Mkt-RF")
    exrf=col(blocks["DEV_EX_US"]["factors"],"RF")
    rates={name:col(blocks["UST"],field) for name,field in
           {"DGS3MO":"RIFLGFCM03_N.B","DGS2":"RIFLGFCY02_N.B",
            "DGS10":"RIFLGFCY10_N.B"}.items()}
    oldcp=col(blocks["CP_OLD"],"H0.RIFSPPCM03_N.B")
    checks=out["checks"]
    checks["US_202412_FIZ_vs_current_market_excess"]=check_overlap(
        col(blocks["FIZ_US"]["factors"],"Mkt-RF"),us)
    checks["US_202412_FIZ_vs_current_RF"]=check_overlap(
        col(blocks["FIZ_US"]["factors"],"RF"),rf)
    checks["US_202412_FIZ_vs_current_size"]={k:check_overlap(
        col(blocks["FIZ_US_SIZE"]["vw"],k),col(sz,k)) for k in ("Lo 30","Hi 30")}
    checks["market_rf_size"]=window(us,rf,col(sz,"Lo 30"),col(sz,"Hi 30"))
    checks["US_developed_ex_US"]=window(us,ex,exrf)
    checks["US_treasury_10y_2y"]=window(us,rates["DGS10"],rates["DGS2"])
    checks["US_treasury_10y_3m"]=window(us,rates["DGS10"],rates["DGS3MO"])
    checks["US_DTB3"]=window(us,direct["DTB3"])
    checks["US_legacy_CP_DTB3"]=window(us,direct["OLD_CP"],direct["DTB3"])
    checks["US_AA_financial_CP_DTB3"]=window(us,direct["DCPF3M"],direct["DTB3"])
    checks["US_AA_nonfinancial_CP_DTB3"]=window(us,direct["DCPN3M"],direct["DTB3"])
    checks["US_both_AA_CP_and_DTB3"]=window(us,direct["DCPF3M"],direct["DCPN3M"],direct["DTB3"])
    checks["US_legacy_and_AA_overlap"]=window(us,direct["OLD_CP"],direct["DCPF3M"],direct["DCPN3M"])
    joint=intersect(us,direct["DCPF3M"],direct["DCPN3M"],direct["DTB3"])
    checks["US_both_AA_CP_joint_by_year"]={str(y):sum(d.year==y for d in joint)
                                          for y in range(1997,2022)}
    checks["ex_US_on_non_US_session_count"]=len(set(ex)-set(us))
    checks["board_CSV_vs_SDMX"]={k:check_overlap(a,direct[k]) for k,a in
                                               {**rates,"OLD_CP":oldcp}.items()}
    checks["board_vs_fred"]={k:check_overlap(a,fred[k]) for k,a in
        {**direct,"H15H0RIFSPPCM03NB":direct["OLD_CP"]}.items() if k in fred}
    if all(k in fred for k in ("DCPF3M","DCPN3M","DTB3")):
        checks["QC_only_US_AA_CP_and_DTB3"]=window(us,fred["DCPF3M"],
                                                    fred["DCPN3M"],fred["DTB3"])
        checks["QC_only_CP_joint_by_year"]={str(y):sum(d.year==y for d in
            intersect(us,fred["DCPF3M"],fred["DCPN3M"],fred["DTB3"]))
            for y in range(1997,2022)}
    if len(vint)==2:
        checks["QC_only_DTB3_vintage_comparison"]=check_overlap(*vint.values())
    ns.output.write_text(json.dumps(out,sort_keys=True,indent=2)+"\n",encoding="utf-8")

if __name__ == "__main__":
    main()
