"""Phase 2C source QC only. Writes JSON metadata, never forecasts or price files."""
import argparse
import csv
from datetime import date, datetime, timezone
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
from subprocess import run
from zipfile import ZipFile

import numpy as np
import pandas as pd
from openpyxl import load_workbook

START, END = "2003-06-02", "2021-12-31"
NAV_HASH = "aa9dfd29c2c48baf01bd4446b889608ec2186cc912c7a0116763b332c0012074"
CBOE = "https://cdn.cboe.com/api/global/us_indices/daily_prices/"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv"
FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
SSGA = "https://www.ssga.com/library-content/products/fund-data/etfs/us/"
FILENAME = "49_Industry_Portfolios_Daily"
SECTORS = ["Banks", "Fin", "Chips", "Mach", "Food", "Util"]
FUNDS = ("xlf", "xli", "xlp", "xlu", "spy")
SOURCES = {
    **{s: (CBOE + f"{s}_History.csv", s + ".raw") for s in ("VIX", "VIX3M")},
    **{s: (FRED + f"?id={s}&cosd={START}&coed={END}", s + ".raw")
       for s in ("VIXCLS", "VXVCLS", "SP500")},
    "French49": (FRENCH + FILENAME + "_CSV.zip", FILENAME + ".zip"),
    **{s.upper(): (SSGA + f"navhist-us-en-{s}.xlsx", s + ".xlsx") for s in FUNDS},
}


def digest(raw):
    return sha256(raw).hexdigest()


def source_close(raw, s, cboe):
    text = StringIO(raw.decode("utf-8-sig"))
    r = csv.DictReader(text)
    dk, ck = ("DATE", "CLOSE") if cboe else ("observation_date", s)
    if not {dk, ck} <= set(r.fieldnames or []):
        raise ValueError(f"{s}: schema changed")
    pairs = []
    for row in r:
        d = (datetime.strptime(row[dk], "%m/%d/%Y").date() if cboe
             else date.fromisoformat(row[dk])).isoformat()
        if START <= d <= END:
            pairs.append((d, row[ck]))
    return pd.DataFrame(pairs, columns=["date", "close"]).set_index("date").replace(
        {"": np.nan, ".": np.nan}
    ).astype(float)


def french(raw):
    with ZipFile(BytesIO(raw)) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".csv")]
        if len(names) != 1:
            raise ValueError("French CSV inventory changed")
        lines = z.read(names[0]).decode("utf-8-sig").splitlines()
    at = next(i for i,s in enumerate(lines) if s.strip() == "Average Value Weighted Returns -- Daily")
    fields = [x.strip() for x in next(csv.reader([lines[at+1]]))]
    col = [fields.index(c) for c in SECTORS]
    values = []
    for row in csv.reader(lines[at+2:]):
        if not row or not row[0].strip().isdigit():
            break
        d = datetime.strptime(row[0].strip(), "%Y%m%d").date().isoformat()
        if START <= d <= END:
            values.append([d, *(float(row[i]) for i in col)])
    frame = pd.DataFrame(values, columns=["date", *SECTORS]).set_index("date")
    return frame.replace({-99.99: np.nan, -999.0: np.nan}), lines[0].strip()


def issuer_nav(raw, symbol):
    w = load_workbook(BytesIO(raw), data_only=True, read_only=True)
    try:
        r = w["navhist"].iter_rows(values_only=True, max_col=2)
        next(r)
        if next(r) != ("Ticker Symbol:", symbol):
            raise ValueError(f"{symbol}: workbook identity")
        next(r)
        if next(r) != ("Date", "NAV"):
            raise ValueError(f"{symbol}: workbook schema")
        pairs = []
        footer = False
        for d,val in r:
            if d is None:
                continue
            if isinstance(d, datetime):
                d=d.date().isoformat()
            else:
                try:
                    d=datetime.strptime(str(d), "%d-%b-%Y").date().isoformat()
                except ValueError:
                    if not pairs or val is not None:
                        raise
                    footer = True
                    continue
            if footer:
                raise ValueError(f"{symbol}: data after footer")
            if START <= d <= END:
                pairs.append((d, val))
        return pd.DataFrame(pairs, columns=["date", "nav"]).set_index("date").astype(float)
    finally:
        w.close()


def qc(f, nav_dates, positive):
    if f.empty or f.index.duplicated().any() or np.isinf(f.to_numpy()).any():
        raise ValueError("empty/duplicate/nonfinite series")
    if positive and (f <= 0).any().any():
        raise ValueError("nonpositive level")
    f=f.sort_index()
    usable=f.dropna()
    if usable.empty:
        raise ValueError("no complete rows")
    covered=nav_dates[(nav_dates>=usable.index[0]) & (nav_dates<=usable.index[-1])]
    return f, {
        "development_rows": len(f), "complete_rows": len(usable),
        "first_complete": usable.index[0], "last_complete": usable.index[-1],
        "nulls": {k:int(v) for k,v in f.isna().sum().items()},
        "expected_tsp_sessions_in_source_span": len(covered),
        "unmatched_tsp_sessions": covered.difference(usable.index).tolist(),
        "source_rows_on_nontsp_sessions_in_nav_span": len(
            usable.index[(usable.index>=nav_dates[0])&(usable.index<=nav_dates[-1])].difference(nav_dates)),
        "development_sha256": digest(f.to_csv(float_format="%.10f", lineterminator="\n").encode()),
    }


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--nav",required=True,type=Path)
    ap.add_argument("--out",required=True,type=Path)
    ap.add_argument("--source-dir",type=Path,help="Existing private source copies; do not commit them.")
    ap.add_argument("--fetch",action="store_true",help="Acquire directly into memory. Check vendor terms first.")
    a=ap.parse_args()
    if bool(a.source_dir)==a.fetch:
        ap.error("choose exactly one of --source-dir and --fetch")
    data=a.nav.read_bytes()
    if digest(data)!=NAV_HASH:
        raise ValueError("requires checksum-verified development artifact only")
    dates=pd.Index(pd.read_csv(BytesIO(data),usecols=[0]).iloc[:,0])
    if not dates.is_monotonic_increasing or dates.has_duplicates or dates[-1]>END:
        raise ValueError("invalid TSP dates")
    panels={}
    evidence={}
    stamp=datetime.now(timezone.utc).isoformat()
    for s,(url,name) in SOURCES.items():
        if a.fetch:
            raw=run(["curl","-fsSL","--max-time","25","--retry","2",url],check=True,capture_output=True).stdout
            http={"fetched_at_utc":datetime.now(timezone.utc).isoformat()}
        else:
            raw=(a.source_dir/name).read_bytes()
            http={"fetched_at_utc":None}
        if s=="French49":
            f,vintage=french(raw)
        else:
            vintage=None
            f=source_close(raw,s,s in ("VIX","VIX3M")) if name.endswith(".raw") else issuer_nav(raw,s)
        panels[s], stats=qc(f,dates,s!="French49")
        evidence[s]={"url":url,"raw_payload_sha256":digest(raw),"build_note":vintage,**http,**stats}
    pair={}
    for a_id,b_id in (("VIX","VIXCLS"),("VIX3M","VXVCLS")):
        same=panels[a_id].join(panels[b_id],how="inner",lsuffix="_first",rsuffix="_second").dropna()
        delta=(same.iloc[:,0]-same.iloc[:,1]).abs()
        pair[a_id]={"rows":len(delta),"mismatches_over_0_005_vol_points":int((delta>.005).sum()),
                    "max_abs_vol_points":float(delta.max())}
    joint=panels["VIX"].dropna().index.intersection(panels["VIX3M"].dropna().index)
    f=panels["VXVCLS"].dropna().loc[:"2009-09-17"]
    out={"qc_run_at_utc":stamp,"from":START,"through":END,"development_nav_sha256":NAV_HASH,
         "sources":evidence,"cross_checks":pair,"joint_cboe_source_rows":len(joint),
         "joint_cboe_tsp_session_overlap":len(joint.intersection(dates)),
         "early_fred_vxv_rows":len(f),"early_fred_first":f.index.min(),"early_fred_last":f.index.max()}
    a.out.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
