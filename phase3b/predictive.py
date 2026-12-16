"""Frozen weekly C/S transfer experiment."""

import numpy as np
import pandas as pd

from study import require_development


def weak_momentum(nav):
    log_c = np.log(nav["C"])
    return log_c.diff(63).le(0)


def weekly_windows(nav, delay):
    require_development(nav.index)
    dates = nav.index
    weeks = dates.to_period("W-SUN").asi8
    origins = np.flatnonzero(
        ~pd.Index(weeks).duplicated() & (dates >= "2008-01-01")
    )
    origins = origins[(origins >= 63) & (origins + delay + 20 < len(nav))]
    entry = origins + delay
    maturity = entry + 20
    values = nav[["C", "S"]].to_numpy()
    returns = values[maturity] / values[entry] - 1
    windows = pd.DataFrame(
        {
            "origin": dates[origins],
            "entry": dates[entry],
            "maturity": dates[maturity],
            "week": weeks[origins],
            "weak": weak_momentum(nav).to_numpy()[origins],
            "c": returns[:, 0],
            "s": returns[:, 1],
        }
    )
    windows["spread"] = windows.c - windows.s
    windows["run"] = (
        windows.weak.ne(windows.weak.shift()) | windows.week.diff().ne(1)
    ).cumsum()
    return windows


def disjoint(windows):
    kept = []
    previous_maturity = pd.Timestamp.min
    for row in windows.sort_values(["maturity", "origin"]).itertuples():
        if row.entry >= previous_maturity:
            kept.append(row.Index)
            previous_maturity = row.maturity
    return windows.loc[kept]


def finite(value):
    return float(value) if np.isfinite(value) else None


def summary(windows):
    regimes = {}
    for weak, label in [(True, "nonpositive"), (False, "positive")]:
        group = windows[windows.weak == weak]
        regimes[label] = {
            "n": len(group),
            "frequency": len(group) / len(windows) if len(windows) else None,
            "mean_c": finite(group.c.mean()),
            "mean_s": finite(group.s.mean()),
            "mean_spread": finite(group.spread.mean()),
        }
    return {
        "regimes": regimes,
        "interaction": interaction(windows),
    }


def interaction(windows):
    return finite(
        windows.loc[windows.weak, "spread"].mean()
        - windows.loc[~windows.weak, "spread"].mean()
    )


def weekly_interval(windows, length, seed, draws=19999):
    rng = np.random.default_rng(seed)
    boundaries = np.flatnonzero(windows.week.diff().ne(1).to_numpy())[1:]
    segments = np.split(np.arange(len(windows)), boundaries)
    weak = windows.weak.to_numpy()
    spread = windows.spread.to_numpy()
    values = np.full(draws, np.nan)
    for offset in range(0, draws, 256):
        batch = min(256, draws - offset)
        count = np.zeros(batch, dtype=int)
        weak_total = np.zeros(batch)
        strong_total = np.zeros(batch)
        for segment in segments:
            n = len(segment)
            block = min(n, length)
            if not n:
                continue
            blocks = (n + block - 1) // block
            starts = rng.integers(n - block + 1, size=(batch, blocks))
            index = segment[
                (starts[:, :, None] + np.arange(block)).reshape(batch, -1)[:, :n]
            ]
            state = weak[index]
            outcomes = spread[index]
            count += state.sum(axis=1)
            weak_total += np.where(state, outcomes, 0).sum(axis=1)
            strong_total += np.where(state, 0, outcomes).sum(axis=1)
        valid = (count > 0) & (count < len(windows))
        values[offset : offset + batch][valid] = (
            weak_total[valid] / count[valid]
            - strong_total[valid] / (len(windows) - count[valid])
        )
    defined = np.isfinite(values)
    bounds = np.quantile(values[defined], [0.025, 0.975]).tolist() if defined.any() else [None, None]
    return {
        "bounds": bounds,
        "valid_draws": int(defined.sum()),
        "valid_fraction": float(defined.mean()),
        "draws": draws,
    }


def support_summary(windows, greedy):
    result = {}
    for weak, label in [(True, "nonpositive"), (False, "positive")]:
        full = windows[windows.weak == weak]
        subset = greedy[greedy.weak == weak]
        full_runs = full.groupby("run").size()
        subset_runs = subset.groupby("run").size()
        result[label] = {
            "nominal": len(full),
            "disjoint": len(subset),
            "runs": len(full_runs),
            "run_durations_weeks": sorted(full_runs.tolist()),
            "longest_run_weeks": int(full_runs.max()) if len(full_runs) else 0,
            "disjoint_runs": len(subset_runs),
            "disjoint_origin_years": sorted(subset.origin.dt.year.unique().tolist()),
            "largest_nominal_run_share": float(full_runs.max() / len(full)) if len(full) else None,
            "largest_disjoint_run_share": (
                float(subset_runs.max() / len(subset)) if len(subset) else None
            ),
        }
    return result


def influence(windows, key):
    dropped = {int(value): interaction(windows[key != value]) for value in key.unique()}
    defined = {value: delta for value, delta in dropped.items() if delta is not None}
    return {
        "deletions": dropped,
        "range": [min(defined.values()), max(defined.values())] if defined else [None, None],
        "all_defined": len(defined) == len(dropped) and bool(dropped),
    }


def positive(value):
    return value is not None and value > 0


def evaluate(nav):
    core = weekly_windows(nav, 1)
    delayed = weekly_windows(nav, 2)
    greedy = disjoint(core)
    fixed = disjoint(core[(core.week - core.week.iloc[0]) % 5 == 0])
    support = support_summary(core, greedy)
    bootstraps = {
        "26_week": weekly_interval(core, 26, 31032),
        "52_week": weekly_interval(core, 52, 31033),
    }
    year = influence(core, core.origin.dt.year)
    if year["all_defined"]:
        year["most_influential"] = max(
            year["deletions"], key=lambda key: abs(year["deletions"][key] - interaction(core))
        )
    run = influence(core, core.run)
    # Ordered run-level estimates would disclose individual weekly states when
    # combined with run lengths. Publish the registered range and gate only.
    run.pop("deletions")
    clocks = {}
    for label, windows in [("primary", core), ("extra_session", delayed)]:
        clocks[label] = summary(windows) | {
            "dates": {
                col: [windows[col].min().date().isoformat(), windows[col].max().date().isoformat()]
                for col in ("origin", "entry", "maturity")
            }
        }
    fixed_summary = summary(fixed)
    delta = clocks["primary"]["interaction"]
    gates = {
        "disjoint_windows": all(s["disjoint"] >= 30 for s in support.values()),
        "distinct_runs": all(s["disjoint_runs"] >= 8 for s in support.values()),
        "distinct_years": all(len(s["disjoint_origin_years"]) >= 3 for s in support.values()),
        "run_concentration": all(
            s["largest_disjoint_run_share"] is not None and s["largest_disjoint_run_share"] <= 0.5
            for s in support.values()
        ),
        "bootstrap_defined": all(boot["valid_fraction"] >= 0.99 for boot in bootstraps.values()),
        "interaction_floor": delta is not None and delta >= 0.0025,
        "26_week_lower_positive": positive(bootstraps["26_week"]["bounds"][0]),
        "52_week_lower_positive": positive(bootstraps["52_week"]["bounds"][0]),
        "fixed_origin_positive": positive(fixed_summary["interaction"]),
        "all_year_deletions_positive": year["all_defined"] and positive(year["range"][0]),
        "all_run_deletions_positive": run["all_defined"] and positive(run["range"][0]),
        "extra_delay_positive": positive(clocks["extra_session"]["interaction"]),
    }
    defined = (
        all(gates[key] for key in list(gates)[:5])
        and all(clocks[clock]["interaction"] is not None for clock in clocks)
        and fixed_summary["interaction"] is not None
        and year["all_defined"]
        and run["all_defined"]
    )
    return {
        "clocks": clocks,
        "support": support,
        "greedy": summary(greedy),
        "fixed_origin": fixed_summary,
        "influence_year": year,
        "influence_run": run,
        "bootstrap": bootstraps,
        "gates": gates,
        "disposition": "inconclusive" if not defined else "pass" if all(gates.values()) else "fail",
    }
