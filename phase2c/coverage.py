"""Stand-alone public-source availability audit. No model imports or values exported."""

import argparse
import csv
import json
import math
import re
from datetime import date
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

FIRST = "2003-06-02"
END = "2022-01-01"
AA = "RIFSPPNAAD30_N.B"
A2 = "RIFSPPNA2P2D30_N.B"


def cp_dates(archive):
    dates = {AA: set(), A2: set()}
    key = None
    with ZipFile(archive) as z, z.open("CP_data.xml") as src:
        for line in src:
            if b"<kf:Series " in line:
                info = re.search(rb'SERIES_NAME="([^"]+)"', line)
                key = info[1].decode() if info else None
            if key in dates and b"<frb:Obs " in line:
                d = re.search(rb'TIME_PERIOD="([^"]+)"', line)[1].decode()
                if d < END and b'OBS_STATUS="A"' in line:
                    dates[key].add(d)
    dates["joint"] = dates[AA] & dates[A2]
    return dates


def available(path, cols, academic=False):
    dates = set()
    with path.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            d = (
                date(int(row["year"]), int(row["month"]), int(row["day"])).isoformat()
                if academic
                else row["Date"]
            )
            if d >= END:
                continue
            date.fromisoformat(d)
            if all(
                row[col] not in ("", ".", "NA") and math.isfinite(float(row[col]))
                for col in cols
            ):
                if d in dates:
                    raise ValueError("duplicate source date")
                dates.add(d)
    return dates


def summarize(dates):
    return {
        "first": min(dates),
        "last": max(dates),
        "pre_cutoff": len(dates),
        "from_2003_06_02": sum(d >= FIRST for d in dates),
        "from_2012": sum(d >= "2012-01-01" for d in dates),
        "date_set_sha256": sha256("\n".join(sorted(dates)).encode()).hexdigest(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("private_directory", type=Path)
    root = parser.parse_args().private_directory
    inputs = cp_dates(root / "cp.zip")
    inputs["Equity uncertainty"] = available(
        root / "em.csv", ["daily_equity_index"], True
    )
    inputs["OFR joint categories"] = available(
        root / "ofr.csv", ["Credit", "Volatility"]
    )
    print(json.dumps({k: summarize(v) for k, v in inputs.items()}, indent=2))
