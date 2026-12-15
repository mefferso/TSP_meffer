"""Private acquisition and exact-session joins. No data access on import."""

import argparse
import csv
import json
from datetime import UTC, date, datetime
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

from study import require_development

ROOT = Path(__file__).parent
META = json.loads((ROOT / "manifest.json").read_text())
SRC = META["sources"]
PRIVATE = Path("private2c")
NEED = {
    "A": ["VIX"],
    "B": ["BAA10Y", "AAA10Y"],
    "C": ["VIX", "BAA10Y", "AAA10Y"],
    "D": ["VIX", "VIX3M"],
}
V = "VIX_LOG"
T = "TERM_VIX_VIX3M"
L = "BAA_AAA_LEVEL"
H = "BAA_AAA_CHG63"
FEATURES = {"A": [V], "B": [L, H], "C": [V, L, H], "D": [V, T]}


def clearance(name):
    """A reviewer must verify supporting documents before changing the manifest."""
    provider = SRC[name]["provider"]
    rights = META["rights"][provider]
    if rights["status"] != "cleared" or not rights.get("review_id"):
        raise PermissionError(f"{provider}: unresolved source rights")
    return rights["review_id"]


def calendars():
    import exchange_calendars as xc
    import pandas_market_calendars as mc

    start, end = "2003-06-02", "2021-12-31"
    return {
        "XNYS": xc.get_calendar("XNYS", start=start, end=end).sessions,
        "SIFMA_US": mc.get_calendar("SIFMA_US").valid_days(start, end, tz=None),
    }


def normalize(raw, name):
    cboe = name.startswith("VIX")
    rows = []
    for r in csv.DictReader(StringIO(raw.decode("utf-8-sig"))):
        d = (
            datetime.strptime(r["DATE"], "%m/%d/%Y").date()
            if cboe
            else date.fromisoformat(r["observation_date"])
        )
        if d.year >= 2022 or (cboe and d < date(2003, 6, 2)):
            continue
        rows.append((d.isoformat(), r["CLOSE" if cboe else name]))
    key, val = ("date", "close") if cboe else ("observation_date", name)
    df = pd.DataFrame(rows, columns=[key, val]).set_index(key).sort_index()
    df[val] = pd.to_numeric(df[val].replace({"": np.nan, ".": np.nan})).astype(float)
    digest = sha256(
        df.to_csv(float_format="%.10f" if cboe else None).encode()
    ).hexdigest()
    if digest != SRC[name]["qc_sha256"]:
        raise ValueError("different vintage; reconcile privately before use")
    df.index = pd.to_datetime(df.index)
    df = df.loc[max(SRC[name]["start"], "2003-06-02") :]
    df = df.drop(index=pd.Timestamp("2004-06-11"), errors="ignore") if cboe else df
    require_development(df.index)
    return df[val].dropna().rename(name)


def fetch(name):
    approval = clearance(name)
    url = SRC[name]["channel"]
    with urlopen(url, timeout=60) as response:
        raw = response.read()
    series = normalize(raw, name)
    data = series.to_csv().encode()
    PRIVATE.mkdir(exist_ok=True)
    meta = {
        "series": name,
        "url": url,
        "review_id": approval,
        "retrieved": datetime.now(UTC).isoformat(),
        "raw": sha256(raw).hexdigest(),
        "qc": SRC[name]["qc_sha256"],
        "artifact": sha256(data).hexdigest(),
    }
    (PRIVATE / f"{name}.csv").write_bytes(data)
    (PRIVATE / f"{name}.json").write_text(json.dumps(meta, indent=2))


def read(name, cal):
    approval = clearance(name)
    meta = json.loads((PRIVATE / f"{name}.json").read_text())
    data = (PRIVATE / f"{name}.csv").read_bytes()
    if (
        meta["series"] != name
        or meta["review_id"] != approval
        or meta["qc"] != SRC[name]["qc_sha256"]
        or sha256(data).hexdigest() != meta["artifact"]
    ):
        raise ValueError("unverified artifact")
    s = pd.read_csv(BytesIO(data), index_col=0, parse_dates=True)[name]
    require_development(s.index)
    if len(
        s.index.difference(cal[SRC[name]["calendar"]])
    ) or s.index.min() < pd.Timestamp(SRC[name]["start"]):
        raise ValueError("reconcile calendar or launch mismatch")
    return s


def endpoint(nav, i, calendar, lag, names, series):
    if lag not in (1, 2) or not 0 <= i < len(nav):
        raise ValueError("invalid endpoint")
    cutoff = nav[i]
    j = calendar.searchsorted(cutoff) - lag
    if j < 0:
        return [np.nan] * len(names), (cutoff, pd.NaT, None, "no_history")
    obs = calendar[j]
    age = i + 1 - nav.searchsorted(obs, side="right")
    values = []
    errors = []
    for name in names:
        value = series[name].get(obs, np.nan)
        if obs < pd.Timestamp(SRC[name]["start"]):
            errors.append(name + "_prelaunch")
        elif obs == pd.Timestamp("2004-06-11") and name.startswith("VIX"):
            errors.append("closed")
        elif not np.isfinite(value) or (name.startswith("VIX") and value <= 0):
            errors.append(name + "_missing")
        values.append(value)
    if age > 5:
        errors.append("stale")
    if errors:
        values = [np.nan] * len(names)
    return values, (cutoff, obs, age, "|".join(errors) or "ok")


def align(nav, positions, family, lag, cal, series):
    require_development(nav)
    rules = []
    if V in FEATURES[family]:
        rules.append(("options", 0, ["VIX", "VIX3M"] if family == "D" else ["VIX"]))
    if L in FEATURES[family]:
        rules.extend(
            (label, offset, NEED["B"])
            for label, offset in [("credit", 0), ("lag63", 63)]
        )
    features = []
    receipts = []
    for i in positions:
        row = {}
        for label, offset, names in rules:
            values, receipt = endpoint(
                nav, i - offset, cal[SRC[names[0]]["calendar"]], lag, names, series
            )
            receipts.append([family, lag, nav[i], label, *receipt])
            if label == "options":
                row[V] = np.log(values[0])
                if len(values) == 2:
                    row[T] = np.log(values[0] / values[1])
            elif label == "credit":
                row[L] = values[0] - values[1]
            else:
                row[H] = row[L] - (values[0] - values[1])
        features.append(row)
    return pd.DataFrame(features, index=nav[positions]), pd.DataFrame(
        receipts,
        columns=[
            "family",
            "lag",
            "origin",
            "endpoint",
            "cutoff",
            "observed",
            "age",
            "reason",
        ],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("series", choices=list(SRC), nargs="+")
    args = parser.parse_args()
    for key in args.series:
        clearance(key)
    for key in args.series:
        fetch(key)
