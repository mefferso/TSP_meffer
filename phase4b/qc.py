"""Acquire pinned JST editions and audit coverage without scoring outcomes."""

import argparse
import hashlib
import json
import platform
import subprocess
from importlib.metadata import version
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
PINS = HERE / "sources.json"
FIRST_YEAR = 1870
CUTOFF = 2020
HORIZONS = (5, 10)
ORIGIN_START = 1946
ORIGIN_STEP = 5
WARMUP = 20
MIN_COUNTRIES = 6
FIELDS = ("eq_dp", "eq_tr", "xrusd")
FLAGS = ("eq_tr_interp", "eq_dp_interp", "eq_capgain_interp")
COLUMNS = ("iso", "country", "year", *FIELDS, *FLAGS)
# Equity-market interruptions and reconstructed years documented in the JST
# returns appendix, tables 27, 28, 30, 31, and 33. Use inclusive bounds.
DOCUMENTED = {
    "CHE": (1914, 1916),
    "ESP": (1937, 1940),
    "JPN": (1941, 1948),
    "NLD": (1944, 1946),
    "PRT": (1975, 1977),
}


def file_sha(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def verify_file(path, spec):
    if path.stat().st_size != spec["bytes"] or file_sha(path) != spec["sha256"]:
        raise ValueError(f"pinned archive checksum or length mismatch: {path.name}")


def archive(directory, spec, fetch):
    path = directory / spec["filename"]
    if path.exists() or not fetch:
        verify_file(path, spec)
        return path
    with NamedTemporaryFile(dir=directory, prefix=path.name, suffix=".partial", delete=False) as file:
        temporary = Path(file.name)
    try:
        subprocess.run(
            [
                "curl", "--fail", "--silent", "--show-error", "--location",
                "--max-time", "30", "--output", str(temporary), spec["url"],
            ],
            check=True,
        )
        verify_file(temporary, spec)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


def validate(frame, last_year):
    if (
        frame.empty
        or frame[["iso", "year", "country"]].isna().any().any()
        or not frame.iso.str.fullmatch("[A-Z]{3}").all()
        or not frame.year.isin(range(FIRST_YEAR, min(last_year, CUTOFF) + 1)).all()
        or frame.duplicated(["iso", "year"]).any()
        or frame.groupby("iso").country.nunique().ne(1).any()
    ):
        raise ValueError("invalid JST country-year keys or cutoff")
    if frame.year.min() != FIRST_YEAR or frame.year.max() != last_year:
        raise ValueError("unexpected JST edition calendar")
    for col in (*FIELDS, *FLAGS):
        frame[col] = pd.to_numeric(frame[col], errors="raise").astype(float)
        if np.isinf(frame[col]).any():
            raise ValueError(f"infinite JST {col}")
    if (
        frame.eq_dp.lt(0).any()
        or frame.eq_tr.lt(-1).any()
        or frame.xrusd.le(0).any()
        or not frame.loc[frame.iso.eq("USA"), "xrusd"].dropna().eq(1).all()
        or frame.loc[frame.iso.eq("USA"), "xrusd"].count() == 0
        or any(not frame[flag].dropna().isin([0, 1]).all() for flag in FLAGS)
    ):
        raise ValueError("unexpected JST units, signs, or closure codes")
    frame["year"] = frame.year.astype(int)
    return frame.set_index(["iso", "year"]).sort_index()


def read_edition(directory, spec, fetch=False):
    path = archive(directory, spec, fetch)
    if spec["format"] == "stata":
        frame = pd.read_stata(path, columns=list(COLUMNS), convert_categoricals=False)
    elif spec["format"] == "excel":
        frame = pd.read_excel(path, sheet_name="Data", usecols=list(COLUMNS), engine="openpyxl")
    else:
        raise ValueError(f"unexpected archive format {spec['format']}")
    return validate(frame, spec["last_year"])


def closure_masks(panel):
    iso = panel.index.get_level_values("iso")
    years = panel.index.get_level_values("year")
    documented = pd.Series(False, index=panel.index)
    for country, (first, last) in DOCUMENTED.items():
        documented |= (iso == country) & (years >= first) & (years <= last)
    valuation = documented | panel.eq_dp_interp.eq(1)
    equity = documented | panel.eq_tr_interp.eq(1) | panel.eq_capgain_interp.eq(1)
    return valuation, equity


def annual_usd_gross(local_return, fx_now, fx_previous):
    """Use source local-currency units per USD at both adjacent observations."""
    valid = fx_now.gt(0) & fx_previous.gt(0)
    return ((1 + local_return) * fx_previous / fx_now).where(valid)


def grid(series, years):
    return series.unstack("iso").reindex(years)


def masks(panel, horizon, strict=False):
    all_years = range(FIRST_YEAR, CUTOFF + 1)
    yield_flag, return_flag = closure_masks(panel)
    yields = grid(panel.eq_dp.notna(), all_years).eq(True)
    returns = grid(panel.eq_tr.notna(), all_years).eq(True)
    fx = grid(panel.xrusd.notna(), all_years).eq(True)
    yield_flag = grid(yield_flag, all_years).eq(True)
    return_flag = grid(return_flag, all_years).eq(True)
    if strict:
        yields &= ~yield_flag
        returns &= ~return_flag
    annual = returns & fx & fx.shift(1, fill_value=False)
    ended = annual.rolling(horizon).sum().eq(horizon)
    flagged_ended = ended & return_flag.rolling(horizon).sum().gt(0)
    valuation = yields.shift(1, fill_value=False) & yields.cumsum().shift(2).ge(WARMUP)
    history_benchmark = ended.cummax().shift(1, fill_value=False)
    future = ended.shift(-horizon, fill_value=False)
    matched = valuation & history_benchmark & future
    closure_inputs = {
        "valuation": (yields & yield_flag).cummax().shift(1, fill_value=False),
        "benchmark": flagged_ended.cummax().shift(1, fill_value=False),
        "outcome": flagged_ended.shift(-horizon, fill_value=False),
    }
    return {
        "valuation_eligible": valuation,
        "benchmark_eligible": history_benchmark,
        "complete_outcome": future,
        "matched": matched,
        **{f"closure_{key}": tag & matched for key, tag in closure_inputs.items()},
    }


def origin_years(last_year, horizon):
    return range(ORIGIN_START, last_year - horizon + 1, ORIGIN_STEP)


def support(panel, last_year, horizon, strict):
    screens = masks(panel, horizon, strict)
    windows = []
    for origin in origin_years(last_year, horizon):
        counts = {name: int(values.loc[origin].sum()) for name, values in screens.items()}
        windows.append(
            {
                "origin": origin,
                "last_outcome_year": origin + horizon,
                **counts,
                "scoreable": counts["matched"] >= MIN_COUNTRIES,
            }
        )
    return support_totals(windows)


def support_totals(windows):
    scoreable = [row for row in windows if row["scoreable"]]
    return {
        "scheduled_calendar_windows": len(windows),
        "scoreable_calendar_windows": len(scoreable),
        "nominal_matched_country_windows": sum(row["matched"] for row in scoreable),
        "windows": windows,
    }


def edition_support(r6, r5, r5_last_year):
    common = masks(r6, 5)["matched"] & masks(r5, 5)["matched"]
    windows = []
    for origin in origin_years(r5_last_year, 5):
        countries = int(common.loc[origin].sum())
        windows.append(
            {
                "origin": origin,
                "last_outcome_year": origin + 5,
                "matched": countries,
                "scoreable": countries >= MIN_COUNTRIES,
            }
        )
    return support_totals(windows)


def availability(series):
    seen = series.dropna()
    first = int(seen.index.min()) if len(seen) else None
    last = int(seen.index.max()) if len(seen) else None
    return {
        "n": len(seen),
        "first": first,
        "last": last,
        "interior_missing_years": sorted(set(range(first, last + 1)) - set(seen.index)) if len(seen) else [],
    }


def coverage(panel):
    valuation, equity = closure_masks(panel)
    result = {}
    for iso, country in panel.groupby(level="iso"):
        values = country.droplevel("iso")
        result[iso] = {
            "country": values.country.iloc[0],
            **{name: availability(values[name]) for name in FIELDS},
            "published_zero_equity_total_returns": int(values.eq_tr.eq(0).sum()),
            "observed_valuation_closure_tags": int((valuation.loc[iso] & values.eq_dp.notna()).sum()),
            "observed_return_closure_tags": int((equity.loc[iso] & values.eq_tr.notna()).sum()),
        }
    return result


def revisions(r6, r5):
    result = {}
    common = r6.index.intersection(r5.index)
    for name in FIELDS:
        a, b = r6.loc[common, name], r5.loc[common, name]
        both = a.notna() & b.notna()
        left, right = a[both].to_numpy(), b[both].to_numpy()
        delta = np.abs(left - right)
        changed = delta > (1e-12 + 1e-10 * np.maximum(np.abs(left), np.abs(right)))
        result[name] = {
            "valid_both": int(both.sum()),
            "only_r6": int((a.notna() & b.isna()).sum()),
            "only_r5": int((a.isna() & b.notna()).sum()),
            "revised": int(changed.sum()),
            "revised_fraction": float(changed.mean()) if len(changed) else None,
        }
        if name == "eq_dp":
            result[name]["mean_abs_revision_percentage_points"] = (
                float(delta.mean() * 100) if len(delta) else None
            )
    return {"shared_country_year_keys": len(common), "fields": result}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("report_dir", type=Path)
    parser.add_argument("--fetch", action="store_true", help="Download missing pinned archives")
    args = parser.parse_args()
    source_dir = args.source_dir.resolve()
    if source_dir.is_relative_to(HERE.parent):
        parser.error("store JST source archives outside the repository")
    source_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    pins = json.loads(PINS.read_text())
    editions = {key: read_edition(source_dir, spec, args.fetch) for key, spec in pins["archives"].items()}
    manifest = {
        "sources": pins,
        "environment": {
            "python": platform.python_version(),
            **{name: version(name) for name in ("pandas", "numpy", "openpyxl")},
        },
        "scope": "source metadata, coverage and revisions only",
        "usd_fx_convention": "xrusd is local currency per USD",
        "documented_closure_or_reconstruction_years": DOCUMENTED,
        "editions": {
            key: {"rows": len(panel), "countries": coverage(panel)}
            for key, panel in editions.items()
        },
        "archived_r5_revision_qc": revisions(editions["R6"], editions["R5"]),
    }
    audit = {
        "score_status": "no forecasts or outcomes scored",
        "attribution_and_licence": "DATA.md",
        "minimum_countries_per_window": MIN_COUNTRIES,
        "valuation_warmup_observations": WARMUP,
        "r6_primary": support(editions["R6"], CUTOFF, 5, False),
        "r6_exclude_closure": support(editions["R6"], CUTOFF, 5, True),
        "r6_descriptive_10y": support(editions["R6"], CUTOFF, 10, False),
        "r5_r6_common_5y": edition_support(editions["R6"], editions["R5"], pins["archives"]["R5"]["last_year"]),
    }
    args.report_dir.mkdir(parents=True, exist_ok=True)
    write_json(args.report_dir / "manifest.json", manifest)
    write_json(args.report_dir / "support.json", audit)


if __name__ == "__main__":
    main()
