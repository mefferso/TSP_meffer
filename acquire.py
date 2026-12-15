"""Snapshot acquisition. Run serially per workspace."""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd

CACHE = Path("cache")
PIN = "84672835d3485eeea2cf23ccccd1535f44f68f4e"
DIGEST = "7fbb0e2bab0dbd24c73c7779ac2cd90fe337a84c4ada89fc5c956b5e97a90c61"
TSP = f"https://raw.githubusercontent.com/CAshad0w/tsp-share-price-history/{PIN}/data/tsp-share-price-history.csv"
FRED = {
    "B": "DGS3MO DGS2 DGS10 DGS30 T10Y2Y T10Y3M BAMLC0A0CM BAMLH0A0HYM2 DTWEXBGS DCOILWTICO DCOILBRENTEU VIXCLS VXVCLS NASDAQCOM SP500 DJIA DFF",
    "MS": "CPIAUCSL PAYEMS UNRATE INDPRO FEDFUNDS",
    "W-SAT": "ICSA",
    "QS": "GDPC1",
}
MARKETS = [
    "^SP500TR",
    "^SP400",
    "^RUT",
    "^GSPC",
    "^N225",
    "^FTSE",
    "^DJT",
    "^SOX",
    "^VIX",
    "^VIX9D",
    "^VIX3M",
    "^VIX6M",
    "^VVIX",
    "SPY",
    "VXF",
    "EFA",
    "VXUS",
    "IWM",
    "MDY",
    "RSP",
    "SMH",
    "IYT",
    "XLF",
    "XLI",
    "XLP",
    "XLU",
    "XLV",
    "XLK",
    "XLE",
    "XLY",
    "XLB",
    "XLRE",
    "XLC",
    "CAT",
    "JPM",
    "MSFT",
    "AAPL",
    "NVDA",
    "LQD",
    "HYG",
    "GLD",
    "DBC",
    "TLT",
    "DX-Y.NYB",
    "^NYAD",
    "^NYHGH",
    "^NYLOW",
    "^NYA200R",
    "^CPC",
]


def catalog():
    for name, source in [
        ("TSP", TSP),
        ("TSP_live", "https://www.tsp.gov/data/fund-price-history.csv"),
    ]:
        yield {
            "id": name,
            "url": source,
            "provider": "TSP",
            "frequency": "B",
            "treatment": "fund NAV including reinvestment",
            "availability": "next session assumption",
            "revisions": "corrections possible",
            "limitation": "mirror unverified"
            if name == "TSP"
            else "access may be restricted",
        }
    yield {
        "id": "TOTALPC",
        "provider": "Cboe",
        "frequency": "B",
        "url": "https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/totalpc.csv",
        "treatment": "volume and ratio",
        "availability": "after close, exact lag unknown",
        "revisions": "corrections possible",
        "limitation": "discontinued archive",
    }
    yield {
        "id": "GOLD_COT",
        "provider": "CFTC",
        "frequency": "W-TUE",
        "url": "https://publicreporting.cftc.gov/resource/jun7-fc8e.csv?%24where=cftc_contract_market_code%3D%27088691%27&%24limit=5000",
        "treatment": "noncommercial long and short contracts",
        "availability": "normally Friday after Tuesday report date, verify exceptions",
        "revisions": "current history",
        "limitation": "combined report, no release timestamps",
    }
    for year in range(2004, 2022):
        vintage = f"{year}-12-31"
        yield {
            "id": "UNRATE_" + str(year) + "1231",
            "provider": "ALFRED",
            "frequency": "MS",
            "url": "https://alfred.stlouisfed.org/graph/alfredgraph.csv?bgcolor=%23fff&id=UNRATE&vintage_date="
            + vintage,
            "treatment": "unemployment rate",
            "availability": "as of " + vintage + " only, use after vintage date",
            "revisions": "fixed vintage",
            "limitation": "annual snapshots only",
        }
    for freq, codes in FRED.items():
        for code in codes.split():
            yield {
                "id": code,
                "provider": "FRED",
                "frequency": freq,
                "url": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + code,
                "treatment": "published level, rate or spread, no dividend adjustment",
                "availability": "unknown release lag, excluded from signals",
                "revisions": "latest vintage, potentially revised",
                "limitation": "no real-time vintage",
            }
    for code in MARKETS:
        yield {
            "id": code,
            "provider": "Yahoo",
            "frequency": "B",
            "url": "https://query1.finance.yahoo.com/v8/finance/chart/"
            + code.replace("^", "%5E"),
            "treatment": (
                "total return index"
                if code == "^SP500TR"
                else "index level"
                if code.startswith("^") or code == "DX-Y.NYB"
                else "close and vendor adjusted close"
            ),
            "availability": "unknown publication time, excluded from signals",
            "revisions": "corporate actions and vendor corrections",
            "limitation": "local calendar, symbol and volume require review, selected survivors",
        }


def validate(df):
    if (
        df.empty
        or df.index.hasnans
        or df.index.has_duplicates
        or not df.index.is_monotonic_increasing
        or df.index.max() > pd.Timestamp.now().normalize()
        or df.isna().all().any()
        or np.isinf(df.to_numpy()).any()
    ):
        raise ValueError("invalid dates or values")
    if "G" in df and (df.isna().any().any() or (df <= 0).any().any()):
        raise ValueError("invalid fund price")
    return df


def fetch(d, refresh=False):
    path = CACHE / (d["id"] + ".csv")
    old = pd.read_csv(path, index_col=0, parse_dates=True) if path.exists() else None
    provider = d["provider"]
    if old is not None:
        meta = json.loads(path.with_suffix(".json").read_text())
        if (
            "cache_sha256" in meta
            and meta["cache_sha256"] != sha256(path.read_bytes()).hexdigest()
        ):
            raise ValueError("cache checksum")
        validate(old)
    if old is not None and not refresh:
        return old
    url = d["url"]
    if provider == "Yahoo":
        start = (
            pd.Timestamp("1990-01-01")
            if old is None
            else old.index[-1] - pd.Timedelta(days=30)
        )
        url += (
            f"?period1={int(start.timestamp())}&period2={int(time.time())}&interval=1d"
        )
    with urlopen(
        Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25
    ) as response:
        raw = response.read()
    if d["id"] == "TSP" and sha256(raw).hexdigest() != DIGEST:
        raise ValueError("snapshot checksum")
    if provider == "Yahoo":
        r = json.loads(raw)["chart"]["result"][0]
        if r["meta"]["dataGranularity"] != "1d" or r["meta"]["symbol"] != d["id"]:
            raise ValueError("unexpected series")
        idx = (
            pd.to_datetime(r["timestamp"], unit="s", utc=True)
            .tz_convert(r["meta"]["exchangeTimezoneName"])
            .tz_localize(None)
            .normalize()
        )
        df = pd.DataFrame(r["indicators"]["quote"][0], index=idx)[["close", "volume"]]
        if not d["id"].startswith("^") and d["id"] != "DX-Y.NYB":
            df["adjusted"] = r["indicators"]["adjclose"][0]["adjclose"]
        validate(df)
        if old is not None:
            overlap = old.index.intersection(df.index)
            if (
                old.index[-1] not in overlap
                or len(old.index[old.index >= start].difference(df.index))
                or not np.allclose(
                    old.loc[overlap], df.loc[overlap], equal_nan=True, rtol=1e-5
                )
            ):
                raise ValueError("history changed, rebuild in fresh cache")
            df = pd.concat([old, df.loc[df.index > old.index[-1]]])
    elif provider == "Cboe":
        df = pd.read_csv(
            BytesIO(raw),
            skiprows=2,
            index_col=0,
            parse_dates=True,
            skipinitialspace=True,
        )
    elif provider == "CFTC":
        df = (
            pd.read_csv(
                BytesIO(raw), index_col="report_date_as_yyyy_mm_dd", parse_dates=True
            )[["noncomm_positions_long_all", "noncomm_positions_short_all"]]
            .sort_index()
            .loc["1990":]
        )
    else:
        df = pd.read_csv(BytesIO(raw), index_col=0, parse_dates=True, na_values=["."])
        if provider == "TSP":
            df = df[[c + " Fund" for c in "CSIG"]]
            df.columns = list("CSIG")
        else:
            df = df[[d["id"]]].loc["1990":]
    validate(df)
    if old is not None and (
        old.index.difference(df.index).size or df.index.max() < old.index.max()
    ):
        raise ValueError("truncated refresh")
    tmp = path.with_suffix(".tmp")
    df.to_csv(tmp)
    tmp.replace(path)
    path.with_suffix(".json").write_text(
        json.dumps(
            {
                "request": url,
                "retrieved": datetime.now(UTC).isoformat(),
                "raw_sha256": sha256(raw).hexdigest(),
                "cache_sha256": sha256(path.read_bytes()).hexdigest(),
            }
        )
    )
    return df


def audit(d, refresh=False):
    try:
        df = fetch(d, refresh)
        dates = df.dropna(how="all").index
        expected = pd.date_range(dates.min(), dates.max(), freq=d["frequency"])
        path = CACHE / (d["id"] + ".csv")
        return dict(
            id=d["id"],
            first=str(dates.min().date()),
            last=str(dates.max().date()),
            rows=len(df),
            candidate_gaps=len(expected.difference(dates)),
            nulls=df.isna().sum().to_dict(),
            sha256=sha256(path.read_bytes()).hexdigest(),
            **{
                k: v
                for k, v in json.loads(path.with_suffix(".json").read_text()).items()
                if k != "cache_sha256"
            },
        )
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError) as e:
        return {"id": d["id"], "error": str(e)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true")
    REFRESH = parser.parse_args().refresh
    CACHE.mkdir(exist_ok=True)
    entries = list(catalog())
    for entry in entries:
        entry.update(
            method="HTTPS GET CSV"
            if entry["provider"] != "Yahoo"
            else "HTTPS GET chart JSON",
            rights="local research only pending provider and underlying owner rights review, do not redistribute",
        )
    Path("catalog.json").write_text(json.dumps(entries, indent=2))
    with ThreadPoolExecutor(5) as pool:
        results = list(pool.map(lambda d: audit(d, REFRESH), entries))
    Path("quality.json").write_text(json.dumps(results, indent=2))
    print([r for r in results if "error" in r])
