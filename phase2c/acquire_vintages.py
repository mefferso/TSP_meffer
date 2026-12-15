"""Phase 2C — ALFRED vintage acquisition for point-in-time reconstruction.

ALFRED serves a historical vintage of a FRED series without an API key:

    https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=<ID>&vintage_date=<YYYY-MM-DD>

The returned file is the series exactly as published on the vintage date.
This was verified live on 2026-12-15 for ANFCI and ICSA (see
INTEGRATION_SPEC.md for the revision measurements that motivate vintage
use). Downloads are sliced to before 2022-01-01 before being written;
vintage files are working data and must not be committed.

Usage:
    python3 acquire_vintages.py ANFCI 2015-01-01 2020-01-01
    python3 acquire_vintages.py ICSA 2020-01-01
"""

import sys
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent / "vintages"
URL = "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={id}&vintage_date={v}"
CUTOFF = pd.Timestamp("2022-01-01")


def fetch(series, vintage):
    import io
    import urllib.request

    req = urllib.request.Request(URL.format(id=series, v=vintage),
                                 headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=180) as r:
        raw = r.read()
    df = pd.read_csv(io.BytesIO(raw), index_col=0, parse_dates=True)
    df = df.apply(pd.to_numeric, errors="coerce")
    return df[df.index < CUTOFF].sort_index()


def main():
    series, vintages = sys.argv[1], sys.argv[2:]
    if not vintages:
        raise SystemExit("give at least one vintage date (YYYY-MM-DD)")
    OUT.mkdir(parents=True, exist_ok=True)
    for v in vintages:
        df = fetch(series, v)
        path = OUT / f"{series}_{v}.csv"
        df.to_csv(path)
        print(series, "vintage", v, "->", len(df), "development rows,",
              df.index.min().date(), "to", df.index.max().date(), "->", path.name)


if __name__ == "__main__":
    main()
