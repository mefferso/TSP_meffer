"""Execute the one approved JST R6 historical trial."""

import argparse
import json
import platform
import shlex
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np

from . import qc


ACCEPTED = "108db5a0309ac9295045e33dc439acccb704a60d"
ACCEPTANCE = "https://github.com/mefferso/TSP_meffer/pull/15#issuecomment-7765834881"
FLOOR = 0.05
DRAW_COUNT = 19999
SEED = 42006
MIN_WINDOWS = 12
MIN_BLOCKS = 6


def ranked_inputs(panel, horizon, strict=False):
    years = range(qc.FIRST_YEAR, qc.CUTOFF + 1)
    yields = panel.eq_dp
    local_returns = panel.eq_tr
    if strict:
        yield_flag, return_flag = qc.closure_masks(panel)
        yields = yields.mask(yield_flag)
        local_returns = local_returns.mask(return_flag)
    yields = qc.grid(yields, years)
    prior_yield_mean = yields.expanding(min_periods=qc.WARMUP).mean().shift(2)
    valuation = yields.shift(1) - prior_yield_mean

    fx = qc.grid(panel.xrusd, years)
    gross = qc.annual_usd_gross(qc.grid(local_returns, years), fx, fx.shift(1))
    cumulative = gross.rolling(horizon, min_periods=horizon).apply(np.prod, raw=True) - 1
    benchmark = cumulative.expanding(min_periods=1).mean().shift(1)
    outcome = cumulative.shift(-horizon)
    matched = np.isfinite(valuation) & np.isfinite(benchmark) & np.isfinite(outcome)
    return valuation, benchmark, outcome, matched


def concordance(forecast, outcome):
    a, b = np.triu_indices(len(outcome), k=1)
    direction = np.sign(forecast[a] - forecast[b]) * np.sign(outcome[a] - outcome[b])
    return float(((1 + direction) / 2).mean())


def evaluate_windows(inputs, horizon, intersection=None):
    valuation, benchmark, outcome, available = inputs
    if intersection is not None:
        if (intersection & ~available).any().any():
            raise ValueError("diagnostic requires a subset of the common panel")
        available = intersection
    windows = []
    for origin in qc.origin_years(qc.CUTOFF, horizon):
        eligible = available.loc[origin]
        n = int(eligible.sum())
        row = {"origin": origin, "last_outcome_year": origin + horizon, "matched": n}
        if n < qc.MIN_COUNTRIES:
            windows.append(row | {"scored": False, "omission_reason": "fewer than six countries"})
            continue

        realized = outcome.loc[origin, eligible].to_numpy()
        value = concordance(valuation.loc[origin, eligible].to_numpy(), realized)
        history = concordance(benchmark.loc[origin, eligible].to_numpy(), realized)
        windows.append(
            row
            | {
                "scored": True,
                "unordered_pairs": n * (n - 1) // 2,
                "valuation_concordance": value,
                "own_history_concordance": history,
                "no_ranking_concordance": 0.5,
                "paired_difference": value - history,
            }
        )

    scored = [row for row in windows if row["scored"]]
    means = {
        key: float(np.mean([row[key] for row in scored])) if scored else None
        for key in (
            "valuation_concordance", "own_history_concordance",
            "no_ranking_concordance", "paired_difference",
        )
    }
    return {
        "scheduled_calendar_windows": len(windows),
        "scored_calendar_windows": len(scored),
        "omitted_origins": [row["origin"] for row in windows if not row["scored"]],
        "nominal_matched_country_windows": sum(row["matched"] for row in scored),
        "unordered_pairs": sum(row["unordered_pairs"] for row in scored),
        "equal_window_means": means,
        "windows": windows,
    }


def calendar_interval(windows, draws=DRAW_COUNT):
    blocks = {}
    for row in windows:
        if row["scored"]:
            start = qc.ORIGIN_START + 10 * ((row["origin"] - qc.ORIGIN_START) // 10)
            blocks.setdefault(start, []).append(row["paired_difference"])
    sizes = np.array([len(values) for values in blocks.values()])
    sums = np.array([sum(values) for values in blocks.values()])
    bounds = [None, None]
    if blocks:
        samples = np.random.default_rng(SEED).integers(len(blocks), size=(draws, len(blocks)))
        means = sums[samples].sum(axis=1) / sizes[samples].sum(axis=1)
        bounds = np.quantile(means, [0.025, 0.975]).tolist()
    return {
        "interval_95": bounds,
        "draws": draws if blocks else 0,
        "seed": SEED,
        "scored_blocks": len(blocks),
        "block_window_counts": {start: len(values) for start, values in blocks.items()},
    }


def decision(panel, interval):
    lower, upper = interval["interval_95"]
    support = panel["scored_calendar_windows"] >= MIN_WINDOWS and interval["scored_blocks"] >= MIN_BLOCKS
    if not support:
        status = "inconclusive"
    elif lower >= FLOOR:
        status = "supported"
    elif upper < FLOOR:
        status = "unsupported"
    else:
        status = "inconclusive"
    return {
        "disposition": status,
        "advances": status == "supported",
        "minimum_windows": MIN_WINDOWS,
        "minimum_blocks": MIN_BLOCKS,
        "support_met": support,
        "meaningful_floor": FLOOR,
        "lower_bound_meets_floor": lower is not None and lower >= FLOOR,
        "upper_bound_below_floor": upper is not None and upper < FLOOR,
    }


def influence(primary):
    windows = [row for row in primary["windows"] if row["scored"]]
    full = primary["equal_window_means"]["paired_difference"]
    if len(windows) < 2:
        return {"deletions": [], "range": [None, None], "direction_changes": []}
    deletions = [
        {
            "omitted_origin": omit["origin"],
            "paired_difference": float(np.mean([
                row["paired_difference"] for row in windows if row is not omit
            ])),
        }
        for omit in windows
    ]
    estimates = [row["paired_difference"] for row in deletions]
    return {
        "deletions": deletions,
        "range": [min(estimates), max(estimates)],
        "direction_changes": [
            row["omitted_origin"] for row in deletions
            if np.sign(row["paired_difference"]) != np.sign(full)
        ],
    }


PANEL_SETTINGS = {
    "r6_primary": (5, False),
    "r6_exclude_closure": (5, True),
    "r6_descriptive_10y": (10, False),
}


def prescore(panel, audit):
    for name, (horizon, strict) in PANEL_SETTINGS.items():
        if qc.support(panel, qc.CUTOFF, horizon, strict) != audit[name]:
            raise ValueError(f"prescore support drift: {name}")
    inputs = {}
    for name, (horizon, strict) in PANEL_SETTINGS.items():
        fields = ranked_inputs(panel, horizon, strict)
        if not fields[-1].equals(qc.masks(panel, horizon, strict)["matched"]):
            raise ValueError(f"numeric eligibility differs from the registered masks: {name}")
        inputs[name] = fields
    return inputs


def evaluate(inputs, audit):
    primary = evaluate_windows(inputs["r6_primary"], 5)
    interval = calendar_interval(primary["windows"])
    closure = inputs["r6_exclude_closure"]
    return {
        "primary": primary,
        "uncertainty": interval,
        "decision": decision(primary, interval),
        "leave_one_window_out": influence(primary),
        "closure_and_reconstruction": {
            "primary_inputs_by_window": [
                {"origin": row["origin"], **{
                    key: row[f"closure_{key}"] if row["scoreable"] else 0
                    for key in ("valuation", "benchmark", "outcome")
                }}
                for row in audit["r6_primary"]["windows"]
            ],
            "original_on_strict_intersection": evaluate_windows(
                inputs["r6_primary"], 5, intersection=closure[-1]
            ),
            "rebuilt_strict": evaluate_windows(closure, 5),
        },
        "ten_year_descriptive": evaluate_windows(inputs["r6_descriptive_10y"], 10),
        "r5_outcome_sensitivity": {
            "status": "unavailable",
            "reason": "Dom declined the third-party R5 archive's provenance before scoring.",
            "acceptance": ACCEPTANCE,
        },
    }


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("output_dir", type=Path, help="new directory for the locked execution")
    args = parser.parse_args()
    if git("status", "--porcelain"):
        raise ValueError("commit the implementation and use a clean checkout")
    git("merge-base", "--is-ancestor", ACCEPTED, "HEAD")
    fixed = ("PROTOCOL.md", "DATA.md", "sources.json", "manifest.json", "support.json", "qc.py")
    if git("diff", "--name-only", ACCEPTED, "HEAD", "--", *(f"phase4b/{name}" for name in fixed)):
        raise ValueError("accepted protocol, sources, or prescore implementation changed")

    source_dir = args.source_dir.resolve()
    if source_dir.is_relative_to(qc.HERE.parent):
        raise ValueError("use a private source directory outside the repository")
    if args.output_dir.exists():
        raise ValueError("choose a new directory for the locked execution receipt")
    spec = json.loads(qc.PINS.read_text())["archives"]["R6"]
    panel = qc.read_edition(source_dir, spec)
    audit_path = qc.HERE / "support.json"
    manifest_path = qc.HERE / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    if {"rows": len(panel), "countries": qc.coverage(panel)} != manifest["editions"]["R6"]:
        raise ValueError("R6 manifest or nonmissing coverage changed")
    audit = json.loads(audit_path.read_text())
    provenance = {
        "experiment": "JST R6 retrospective five-year valuation concordance",
        "trials_reserved": 1,
        "protocol_commit": ACCEPTED,
        "independent_protocol_acceptance": ACCEPTANCE,
        "implementation_commit": git("rev-parse", "HEAD"),
        "source_url": spec["url"],
        "r6_sha256": spec["sha256"],
        "manifest_sha256": qc.file_sha(manifest_path),
        "support_sha256": qc.file_sha(audit_path),
        "source_years": [spec["first_year"], spec["last_year"]],
        "command": shlex.join(["python", "-m", "phase4b.run", *sys.argv[1:]]),
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            **{name: version(name) for name in ("numpy", "pandas")},
        },
        "licence": "CC BY-NC-SA 4.0 for JST-derived aggregate material where applicable",
        "attribution": manifest["sources"]["attribution"],
    }
    args.output_dir.mkdir()
    qc.write_json(args.output_dir / "started.json", provenance)
    inputs = prescore(panel, audit)
    result = evaluate(inputs, audit)
    qc.write_json(args.output_dir / "results.json", {
        "provenance": provenance | {"trials_executed": 1}, **result,
    })
    print("Locked R6 results written to", args.output_dir)


if __name__ == "__main__":
    main()
