"""Phase 2C external data acquisition — development period only.

Downloads each registered series from its public source, slices it to
observations dated before 2022-01-01 (the quarantine boundary) BEFORE any
value is written to the development data directory, and emits manifest.json
with provenance, release-timing, revision, licensing and point-in-time
metadata plus QC computed on the development slice only (coverage, counts,
missing values, calendar gaps). Raw full-history downloads stay in cache/
and must never be committed; only this script, the manifest and the QC
summary belong in Git (repository policy: metadata and aggregate results
only). No forecasting, scoring or strategy evaluation is performed here.

Usage:  python3 acquire_external.py [--refresh]
"""

import hashlib
import io
import json
import sys
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
DATA = HERE / "data"
CUTOFF = pd.Timestamp("2022-01-01")
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={id}"

# Release / revision / license facts were verified against the publisher
# pages on 2026-12-15; see DATA_VALIDATION.md for discussion and citations.
SERIES = [
    dict(id="EBP", source="Federal Reserve Board, FEDS Notes (Favara, Gilchrist, Lewis & Nakata update of Gilchrist & Zakrajsek 2012)",
         url="https://www.federalreserve.gov/econres/notes/feds-notes/ebp_csv.csv",
         columns=["gz_spread", "ebp", "est_prob"], frequency="monthly",
         release="Monthly file, updated irregularly roughly monthly; a month-t value is published with a lag of about 1-2 months after month-end.",
         pit_lag="Use month-t value no earlier than the first TSP decision date in month t+2 (conservative 2-month availability lag).",
         revisions="Whole history is revised in place when the file updates; no public vintage archive. Treat as revised-history research data, not strict point-in-time.",
         license="U.S. federal government work product, freely usable with attribution.",
         role="Credit: excess bond premium (credit-supply / risk-premium component of corporate spreads) and GZ spread."),
    dict(id="BAA10Y", source="FRED (Federal Reserve Bank of St. Louis), Moody's Seasoned Baa Corporate Bond Yield, via H.15",
         url=FRED.format(id="BAA10Y"), columns=["BAA10Y"], frequency="daily",
         release="H.15 published each business day for that day's value; not available before noon ET on its own date.",
         pit_lag="Value dated t usable from the next TSP posting session (t+1).",
         revisions="Essentially unrevised (occasional H.15 corrections). No ALFRED vintage needed in practice.",
         license="FRED download; Moody's data via Federal Reserve H.15. Research use with attribution; do not redistribute raw values in this public repository.",
         role="Credit: long corporate yield level; with AAA10Y forms the Baa-Aaa quality spread, the pre-ICE long-history credit proxy."),
    dict(id="AAA10Y", source="FRED, Moody's Seasoned Aaa Corporate Bond Yield, via H.15",
         url=FRED.format(id="AAA10Y"), columns=["AAA10Y"], frequency="daily",
         release="H.15 published each business day for that day's value; not available before noon ET on its own date.",
         pit_lag="Value dated t usable from the next TSP posting session (t+1).",
         revisions="Essentially unrevised.",
         license="FRED download; Moody's data via H.15. Research use with attribution; do not redistribute raw values.",
         role="Credit: high-grade corporate yield level; BAA10Y - AAA10Y is the derived quality spread (derived in QC, series id BAA_AAA)."),
    dict(id="NFCI", source="FRED, Chicago Fed National Financial Conditions Index",
         url=FRED.format(id="NFCI"), columns=["NFCI"], frequency="weekly",
         release="Chicago Fed releases Wednesdays 8:30 AM ET for the week ending the prior Friday.",
         pit_lag="Week-ending-Friday value usable from the Wednesday release; for a first-session-of-month TSP decision use the last release strictly before the decision date.",
         revisions="Revised as underlying components revise and at periodic re-estimations. ALFRED (alfred.stlouisfed.org) carries vintage dates for NFCI; strict point-in-time work must use vintages.",
         license="FRED / Chicago Fed public release, usable with attribution.",
         role="Financial stress composite (105 indicators): downside-model regime input."),
    dict(id="ANFCI", source="FRED, Chicago Fed Adjusted NFCI",
         url=FRED.format(id="ANFCI"), columns=["ANFCI"], frequency="weekly",
         release="Same Chicago Fed Wednesday release as NFCI.",
         pit_lag="Same as NFCI.",
         revisions="Same as NFCI; ALFRED vintages available.",
         license="FRED / Chicago Fed public release, usable with attribution.",
         role="NFCI variant isolating financial conditions from current macro conditions; preferred over NFCI when the macro block is modelled separately (avoids double-counting)."),
    dict(id="STLFSI4", source="FRED, St. Louis Fed Financial Stress Index (version 4)",
         url=FRED.format(id="STLFSI4"), columns=["STLFSI4"], frequency="weekly",
         release="St. Louis Fed, weekly (typically Thursday) for the week ending the prior Friday.",
         pit_lag="Use the last release strictly before the decision date.",
         revisions="Methodology has been revised across versions (STLFSI -> STLFSI4); current-version history is not the history a real-time observer saw in early years. ALFRED vintages available for the current version.",
         license="FRED / St. Louis Fed public release, usable with attribution.",
         role="Secondary financial stress composite (18 series). Justification for inclusion: independent construction from NFCI (different components/weights) — a cross-check, not a duplicate signal."),
    dict(id="ICSA", source="FRED, U.S. Department of Labor initial claims for unemployment insurance (seasonally adjusted)",
         url=FRED.format(id="ICSA"), columns=["ICSA"], frequency="weekly",
         release="DOL releases Thursdays 8:30 AM ET (Friday after federal holidays) for the week ending the prior Saturday.",
         pit_lag="Week-ending-Saturday value usable from its Thursday release; at a first-session-of-month decision the freshest usable observation is typically 1-2 weeks old.",
         revisions="Small weekly revisions plus annual seasonal-factor revisions each spring. ALFRED vintages available; development work on current-vintage data must disclose the seasonal-revision caveat.",
         license="FRED / DOL public release, usable with attribution.",
         role="Labor deterioration: trailing 4-week mean and its change are the candidate transforms (defined in DATA_VALIDATION.md; not evaluated here)."),
    dict(id="DGS3MO", source="FRED, H.15 Treasury constant maturity 3-month", url=FRED.format(id="DGS3MO"),
         columns=["DGS3MO"], frequency="daily",
         release="H.15 each business day for that day's value.", pit_lag="Value dated t usable from t+1 session.",
         revisions="Essentially unrevised.", license="FRED / H.15 public release.",
         role="Yield curve short leg; cash/G-fund opportunity-cost context."),
    dict(id="DGS2", source="FRED, H.15 Treasury constant maturity 2-year", url=FRED.format(id="DGS2"),
         columns=["DGS2"], frequency="daily",
         release="H.15 each business day for that day's value.", pit_lag="Value dated t usable from t+1 session.",
         revisions="Essentially unrevised.", license="FRED / H.15 public release.",
         role="Yield curve belly; 10Y-2Y spread leg."),
    dict(id="DGS10", source="FRED, H.15 Treasury constant maturity 10-year", url=FRED.format(id="DGS10"),
         columns=["DGS10"], frequency="daily",
         release="H.15 each business day for that day's value.", pit_lag="Value dated t usable from t+1 session.",
         revisions="Essentially unrevised.", license="FRED / H.15 public release.",
         role="Yield level; curve spreads; real-rate decomposition with DFII10."),
    dict(id="T10Y2Y", source="FRED, 10Y minus 2Y Treasury spread (St. Louis Fed calculation)",
         url=FRED.format(id="T10Y2Y"), columns=["T10Y2Y"], frequency="daily",
         release="Computed from H.15; available with the H.15 release.", pit_lag="Value dated t usable from t+1 session.",
         revisions="Essentially unrevised.", license="FRED public release.",
         role="Yield-curve slope (recession prior; slow variable — see ranking caveats)."),
    dict(id="T10Y3M", source="FRED, 10Y minus 3M Treasury spread (St. Louis Fed calculation)",
         url=FRED.format(id="T10Y3M"), columns=["T10Y3M"], frequency="daily",
         release="Computed from H.15; available with the H.15 release.", pit_lag="Value dated t usable from t+1 session.",
         revisions="Essentially unrevised.", license="FRED public release.",
         role="Yield-curve slope variant with the stronger recession literature (Estrella-Mishkin)."),
    dict(id="DFII10", source="FRED, H.15 10-year Treasury inflation-indexed constant maturity yield",
         url=FRED.format(id="DFII10"), columns=["DFII10"], frequency="daily",
         release="H.15 each business day for that day's value.", pit_lag="Value dated t usable from t+1 session.",
         revisions="Essentially unrevised.", license="FRED / H.15 public release.",
         role="Real 10-year yield: monetary-tightening pressure and C-vs-I conditioning. Coverage begins 2003 (TIPS CMT start)."),
    dict(id="DTWEXBGS", source="FRED, Federal Reserve H.10 nominal broad U.S. dollar index (goods and services)",
         url=FRED.format(id="DTWEXBGS"), columns=["DTWEXBGS"], frequency="daily",
         release="H.10 published each business day around noon ET with values through the prior business day.",
         pit_lag="Value dated t usable from t+1 session (published t+1).",
         revisions="Index weights update annually; history is recomputed with current weights — mild look-ahead in weights, disclosed.",
         license="FRED / Federal Reserve H.10 public release.",
         role="Broad dollar: C-vs-I conditioning. Coverage begins January 2006."),
]

EXCLUDED = [
    dict(id="DTWEXAFEGS (H.10 advanced-economies dollar index)",
         reason="Checked and dropped as redundant: its FRED downloadable history also begins 2006-01-02 (verified 2026-12-15), so it extends coverage by zero years over DTWEXBGS while using a narrower basket. No downloadable H.10 dollar index reaches the pre-2006 development years; dollar conditioning is therefore a 2006+ input only."),
    dict(id="BAMLH0A0HYM2 / BAMLC0A0CM (ICE BofA OAS via FRED)",
         reason="FRED's downloadable file for these ICE indices now begins 2023-12-15 (verified live 2026-12-15: first downloadable observation 2023-12-15) — ICE licensing restricts the redistributable history, so development-period (pre-2022) overlap is zero, exactly as the existing catalog found. The chart history visible on the FRED website is not a legally downloadable dataset. Do not scrape it. Credit coverage for the development period is instead provided by EBP/GZ (1973+) and the Moody's Baa-Aaa quality spread (daily H.15)."),
]


def fetch(spec, refresh):
    CACHE.mkdir(parents=True, exist_ok=True)
    raw_path = CACHE / (spec["id"] + ".csv")
    if refresh or not raw_path.exists():
        req = urllib.request.Request(spec["url"], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            raw_path.write_bytes(r.read())
    return raw_path.read_bytes()


def load_dev(spec, raw):
    df = pd.read_csv(io.BytesIO(raw), index_col=0, parse_dates=True)
    df = df.apply(pd.to_numeric, errors="coerce")
    df = df[df.index < CUTOFF].sort_index()
    return df


def qc(df, frequency):
    if frequency == "daily":
        expected = pd.bdate_range(df.index.min(), df.index.max())
        missing_dates = len(expected.difference(df.index))
    elif frequency == "weekly":
        gaps = df.index.to_series().diff().dt.days
        missing_dates = int(((gaps > 10).sum()))
    else:
        gaps = df.index.to_series().diff().dt.days
        missing_dates = int(((gaps > 62).sum()))
    return {
        "first": str(df.index.min().date()),
        "last": str(df.index.max().date()),
        "observations": int(len(df)),
        "missing_values": int(df.isna().sum().sum()),
        "calendar_gaps_beyond_cadence": missing_dates,
        "sha256": None,  # filled after write
    }


def main():
    refresh = "--refresh" in sys.argv
    DATA.mkdir(parents=True, exist_ok=True)
    manifest = {"cutoff": "2022-01-01 (exclusive)", "generated_by": "acquire_external.py",
                "series": [], "excluded": EXCLUDED}
    frames = {}
    for spec in SERIES:
        df = load_dev(spec, fetch(spec, refresh))
        frames[spec["id"]] = df
        out = DATA / (spec["id"] + ".csv")
        df.to_csv(out)
        entry = {k: spec[k] for k in ("id", "source", "url", "frequency", "release",
                                      "pit_lag", "revisions", "license", "role")}
        entry["qc_development_period"] = qc(df, spec["frequency"])
        entry["qc_development_period"]["sha256"] = hashlib.sha256(out.read_bytes()).hexdigest()
        manifest["series"].append(entry)
        print(spec["id"], entry["qc_development_period"]["first"], "->",
              entry["qc_development_period"]["last"], entry["qc_development_period"]["observations"])
    # Derived Baa-Aaa quality spread (development slice only).
    baa = frames["BAA10Y"]["BAA10Y"] - frames["AAA10Y"]["AAA10Y"]
    baa = baa.dropna().rename("BAA_AAA_SPREAD")
    baa.to_csv(DATA / "BAA_AAA.csv")
    manifest["series"].append({
        "id": "BAA_AAA (derived)", "source": "Computed: BAA10Y - AAA10Y (both H.15 via FRED)",
        "frequency": "daily", "role": "Credit quality spread — the long-history ICE-OAS substitute for the development period.",
        "qc_development_period": qc(baa.to_frame(), "daily")})
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print("manifest.json written with", len(manifest["series"]), "series")


if __name__ == "__main__":
    main()
