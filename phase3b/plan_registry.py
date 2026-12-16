"""Prospective design simulation using only verified pre-2022 development NAVs."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from artifact import verify


HORIZONS = (5, 10, 15, 20, 25, 30, 35, 40)
REPLICATES = 4000
WEEKS_PER_YEAR = 52


def inputs(path):
    nav = verify(path.read_bytes())
    if nav.index.max() != pd.Timestamp("2021-12-31"):
        raise ValueError("unexpected development cutoff")
    mondays = nav.index.to_period("W-SUN").start_time
    origins = np.flatnonzero(
        ~mondays.duplicated() & (nav.index >= "2008-01-01")
    )
    origins = origins[origins + 21 < len(nav)]
    if not len(origins) or origins[0] < 63:
        raise ValueError("missing weekly origins or warm-up")
    values = nav[["C", "S"]].to_numpy()
    log_c = np.log(values[:, 0])
    weak = log_c[origins] - log_c[origins - 63] <= 0
    component_returns = values[origins + 21] / values[origins + 1] - 1
    spread = component_returns[:, 0] - component_returns[:, 1]
    return mondays[origins], weak, spread - spread.mean()


def sample(rng, starts, block, rows, weeks, values):
    draws = rng.choice(starts, size=(rows, (weeks + block - 1) // block))
    positions = (draws[:, :, None] + np.arange(block)).reshape(rows, -1)
    return values[positions[:, :weeks]]


def has_support(states):
    rows, weeks = states.shape
    state_changes = np.diff(states, axis=1, prepend=~states[:, :1])
    runs = np.cumsum(state_changes, axis=1)[:, ::5]
    states = states[:, ::5]
    years = np.arange(0, weeks, 5) // WEEKS_PER_YEAR
    distinct_runs = np.diff(runs, axis=1, prepend=0) != 0
    shares = np.bincount(
        (np.arange(rows)[:, None] * (weeks + 1) + runs).ravel(),
        minlength=rows * (weeks + 1),
    ).reshape(rows, -1)
    support = np.ones(rows, dtype=bool)
    for weak in (False, True):
        mask = states == weak
        count = mask.sum(axis=1)
        represented_years = sum(mask[:, years == year].any(axis=1) for year in np.unique(years))
        largest_run = np.where(mask, np.take_along_axis(shares, runs, axis=1), 0).max(axis=1)
        support &= (
            (count >= 30)
            & ((mask & distinct_runs).sum(axis=1) >= 8)
            & (represented_years >= 3)
            & (2 * largest_run <= count)
        )
    return support


def simulate(mondays, weak, noise, block, multiplier, seed):
    rng = np.random.default_rng(seed)
    starts = np.flatnonzero(
        (mondays[block - 1 :] - mondays[: len(mondays) - block + 1]).days
        == 7 * (block - 1)
    )
    for years in HORIZONS:
        weeks = years * WEEKS_PER_YEAR
        errors = []
        support = []
        for start in range(0, REPLICATES, 200):
            rows = min(200, REPLICATES - start)
            states = sample(rng, starts, block, rows, weeks, weak)
            spreads = sample(rng, starts, block, rows, weeks, noise) * multiplier
            count = states.sum(axis=1)
            valid = (count > 0) & (count < weeks)
            weak_total = (spreads * states).sum(axis=1)
            error = np.full(rows, np.nan)
            error[valid] = (
                weak_total[valid] / count[valid]
                - (spreads.sum(axis=1) - weak_total)[valid] / (weeks - count[valid])
            )
            errors.append(error)
            support.append(has_support(states))
        errors = np.concatenate(errors)
        support = np.concatenate(support)
        lower, upper = np.nanquantile(errors, (0.025, 0.975))
        estimated_interaction = 0.0050 + errors
        joint = support & (estimated_interaction >= 0.0025) & (estimated_interaction + lower > 0)
        yield years, support.mean(), (upper - lower) * 5000, joint.mean()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("development_file", type=Path)
    args = parser.parse_args()
    mondays, weak, noise = inputs(args.development_file)
    gaps = np.diff(mondays.asi8) != pd.Timedelta(weeks=1).value
    weak_runs = np.count_nonzero(weak & np.r_[True, gaps | ~weak[:-1]])
    print(
        f"Weeks: {len(weak)} ({mondays[0].date()} to {mondays[-1].date()} Monday anchors), "
        f"weak weeks: {weak.sum()}, weak runs: {weak_runs}, gaps: {gaps.sum()}, "
        f"pooled spread SD: {noise.std(ddof=1) * 10000:.1f} bp"
    )
    print("scenario,years,support_probability,half_width_bp,joint_probability")
    for name, block, multiplier, seed in (("base", 26, 1, 31034), ("stress", 52, 1.25, 31035)):
        for years, support, width, joint in simulate(mondays, weak, noise, block, multiplier, seed):
            print(f"{name},{years},{support:.4f},{width:.1f},{joint:.4f}")


if __name__ == "__main__":
    main()
