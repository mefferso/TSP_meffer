"""Subset of Dom 08cebd60 acquire_qc.py, numeric ceiling tightened to 2002."""

import csv
import re
from collections import Counter
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import TextIOWrapper
from subprocess import run
from xml.etree.ElementTree import iterparse
from zipfile import ZipFile

LOW, HIGH = date(1926, 7, 1), date(2002, 12, 31)
FACTORS = ("Mkt-RF", "SMB", "HML", "RF")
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
        run(
            [
                "curl",
                "--fail",
                "--silent",
                "--show-error",
                "--location",
                "--max-time",
                "90",
                "--output",
                str(tmp),
                url,
            ],
            check=True,
        )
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
                elif (
                    not a
                    and b
                    and (
                        tuple(b) == FACTORS
                        or (
                            key == "US_SIZE"
                            and section in ("vw", "ew")
                            and {"Lo 30", "Hi 30"} <= set(b)
                        )
                    )
                ):
                    if len(set(b)) != len(b) or section in blocks:
                        raise ValueError("Duplicate French columns or section")
                    cols = b
                    blocks[section] = (cols, {})
                elif (d := parsed_day(a)) and cols is not None:
                    add(blocks[section][1], d, b, cols)
    if (
        set(blocks) != ({"vw", "ew"} if key == "US_SIZE" else {"factors"})
        or not release
    ):
        raise ValueError(f"Unexpected French {key} header")
    return blocks, release


def board_sdmx(path, release, keys):
    wanted = {v: k for k, v in keys.items()}
    blocks, statuses, meta, active, prepared = {}, {}, {}, None, None
    with ZipFile(path) as z, z.open(f"{release}_data.xml") as inp:
        for evt, el in iterparse(inp, events=("start", "end")):
            tag = el.tag.rsplit("}", 1)[-1]
            if evt == "start" and tag == "Series":
                name = el.attrib.get("SERIES_NAME")
                active = wanted.get(name)
                if active:
                    if (
                        active in blocks
                        or el.attrib.get("FREQ") != "9"
                        or el.attrib.get("UNIT_MULT") != "1"
                    ):
                        raise ValueError("Unexpected daily SDMX series metadata")
                    blocks[active] = ([active], {})
                    statuses[active] = Counter()
                    meta[active] = dict(el.attrib)
            if evt != "end":
                continue
            if tag == "Prepared":
                prepared = el.text
            if tag == "Obs" and active:
                day = parsed_day(el.attrib["TIME_PERIOD"])
                if day is None:
                    raise ValueError("Non-daily date in SDMX daily series")
                if LOW <= day <= HIGH:
                    status = el.attrib["OBS_STATUS"]
                    statuses[active][status] += 1
                    # Missing/withheld observations are not numeric outliers.
                    cells = [el.attrib["OBS_VALUE"]] if status == "A" else [""]
                    if status == "A" and cells[0] in {"-9999", "-99999"}:
                        raise ValueError("Unexpected accepted SDMX sentinel")
                    add(blocks[active][1], day, cells, [active])
            if tag == "Series":
                active = None
            el.clear()
    if set(blocks) != set(keys) or not prepared:
        raise ValueError(f"Missing requested SDMX metadata in {release}")
    return blocks, statuses, meta, prepared


def col(block, name):
    cols, rows = block
    ix = cols.index(name)
    return {d: v[ix] for d, v in rows.items() if v[ix] is not None}
