"""Compute Phase 5C support and simulate power without scoring a forecast."""

import argparse
import hashlib
import json
import platform
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
from scipy.stats import t as student_t

from artifact import CALENDAR, CONTENT


FIRST_ORIGIN = pd.Timestamp("2005-01-03")
EVALUATION_START = pd.Timestamp("2012-01-01")
CUTOFF = pd.Timestamp("2021-12-31")
STRIDE = 10
HAC_LAGS = 5
REPLICATES = 4000
EFFECTS = (0.0, 0.10, 0.25)
FLOOR = 0.10


def read_planning_inputs(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CONTENT:
        raise ValueError("development artifact digest differs")
    header, *rows = raw.splitlines()
    date_fields = [row[:10] for row in rows]
    if hashlib.sha256(b"\n".join(date_fields)).hexdigest() != CALENDAR:
        raise ValueError("development calendar digest differs")
    dates = pd.DatetimeIndex([day.decode("ascii") for day in date_fields])
    if not dates.is_unique or not dates.is_monotonic_increasing or dates[-1] != CUTOFF:
        raise ValueError("unexpected development posting dates")
    # Hash the whole approved artifact. Decode numeric values only before 2012.
    early_rows = [row for row, day in zip(rows, date_fields, strict=True) if day < b"2012-01-01"]
    early = pd.read_csv(
        BytesIO(b"\n".join([header, *early_rows])),
        usecols=["Date", "C", "S"],
        index_col="Date",
        parse_dates=["Date"],
    )
    if not early.gt(0).all().all() or not np.isfinite(early.to_numpy()).all():
        raise ValueError("missing or nonpositive pilot NAV")
    return dates, early


def scheduled_windows(dates):
    boundary = dates.searchsorted(EVALUATION_START)
    grid = np.arange(dates.get_loc(FIRST_ORIGIN), len(dates), STRIDE)
    maturity = grid + STRIDE
    pilot = grid[maturity < boundary]
    evaluation = grid[(grid >= boundary) & (maturity < len(dates))]
    omitted = len(grid) - len(pilot) - len(evaluation)
    return pilot, evaluation, omitted


def planning_samples(early, origins):
    common = early[["C", "S"]]
    returns = common / common.shift(5) - 1
    daily_vol = np.log(common).diff().rolling(20).std(ddof=0)
    log_relative = np.log(daily_vol.S / daily_vol.C).to_numpy()
    features = np.column_stack((returns.S.to_numpy(), log_relative, returns.C.to_numpy()))[origins]
    values = common.to_numpy()
    spreads = values[origins + STRIDE] / values[origins + 1]
    noise = spreads[:, 1] - spreads[:, 0]
    if not np.isfinite(features).all() or not np.isfinite(noise).all():
        raise ValueError("invalid planning support")
    return features, noise - noise.mean()


def sample_blocks(rng, values, block, batch, count):
    starts = rng.integers(len(values) - block + 1, size=(batch, (count + block - 1) // block))
    indices = (starts[:, :, None] + np.arange(block)).reshape(batch, -1)[:, :count]
    return values[indices]


def slope_and_se(features, noise):
    """Use partial regression to compute the registered slope and HAC error."""
    n = features.shape[1]
    controls = np.concatenate((np.ones((*features.shape[:2], 1)), features[:, :, :2]), axis=2)
    basis, triangular = np.linalg.qr(controls)
    if np.any(np.abs(np.diagonal(triangular, axis1=1, axis2=2)) < 1e-12):
        raise ValueError("synthetic control design is rank-deficient")
    c = features[:, :, 2]
    x = c - np.einsum("bni,bi->bn", basis, np.einsum("bni,bn->bi", basis, c))
    y = noise - np.einsum("bni,bi->bn", basis, np.einsum("bni,bn->bi", basis, noise))
    den = (x * x).sum(axis=1)
    if (den <= 0).any():
        raise ValueError("synthetic full model is rank-deficient")
    slopes = (x * y).sum(axis=1) / den
    score = x * (y - slopes[:, None] * x)
    omega = (score * score).sum(axis=1)
    for lag in range(1, HAC_LAGS + 1):
        weight = 1 - lag / (HAC_LAGS + 1)
        omega += 2 * weight * (score[:, lag:] * score[:, :-lag]).sum(axis=1)
    if (omega <= 0).any():
        raise ValueError("synthetic HAC variance is degenerate")
    return slopes, np.sqrt(omega * n / (n - 4)) / den


def wilson(successes, total):
    p = successes / total
    z = 1.959963984540054
    scale = 1 + z**2 / total
    center = (p + z**2 / (2 * total)) / scale
    half = z * np.sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / scale
    return [float(max(0.0, center - half)), float(min(1.0, center + half))]


def simulate(features, noise, n, block, noise_multiplier, seed):
    rng = np.random.default_rng(seed)
    slope_batches = []
    error_batches = []
    for start in range(0, REPLICATES, 200):
        batch = min(200, REPLICATES - start)
        design = sample_blocks(rng, features, block, batch, n)
        shocks = sample_blocks(rng, noise, block, batch, n) * noise_multiplier
        slopes, errors = slope_and_se(design, shocks)
        slope_batches.append(slopes)
        error_batches.append(errors)
    halfwidth = student_t.ppf(0.975, n - 4) * np.concatenate(error_batches)
    lower = np.concatenate(slope_batches) - halfwidth
    results = []
    for effect in EFFECTS:
        successes = int(np.count_nonzero(lower + effect >= FLOOR))
        results.append(
            {
                "injected_bp_per_percentage_point": effect * 100,
                "gate_passes": successes,
                "gate_probability": successes / REPLICATES,
                "wilson_95_monte_carlo_interval": wilson(successes, REPLICATES),
            }
        )
    return {
        "block_origins": block,
        "noise_multiplier": noise_multiplier,
        "seed": seed,
        "replicates": REPLICATES,
        "median_interval_halfwidth_bp_per_percentage_point": float(np.median(halfwidth) * 100),
        "power": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("development_file", type=Path)
    args = parser.parse_args()
    dates, early = read_planning_inputs(args.development_file)
    pilot, evaluation, omitted = scheduled_windows(dates)
    features, noise = planning_samples(early, pilot)
    result = {
        "status": "prescore feasibility only",
        "data_sha256": CONTENT,
        "calendar_sha256": CALENDAR,
        "calendar_rows": len(dates),
        "environment": {
            "python": platform.python_version(), "numpy": np.__version__,
            "pandas": pd.__version__, "scipy": scipy.__version__,
        },
        "pilot_origins": len(pilot),
        "pilot_span": [str(dates[pilot[0]].date()), str(dates[pilot[-1]].date())],
        "pilot_final_maturity": str(dates[pilot[-1] + STRIDE].date()),
        "evaluation_calendar_origins_at_most": len(evaluation),
        "evaluation_span": [str(dates[evaluation[0]].date()), str(dates[evaluation[-1]].date())],
        "evaluation_first_entry": str(dates[evaluation[0] + 1].date()),
        "evaluation_first_delayed_entry": str(dates[evaluation[0] + 2].date()),
        "evaluation_final_maturity": str(dates[evaluation[-1] + STRIDE].date()),
        "grid_origins_omitted_for_period_or_cutoff": omitted,
        "pilot_feature_correlations_order_s5_log_relative_vol_c5": np.corrcoef(features.T).tolist(),
        "pilot_unconditional_spread_sd_bp": float(noise.std(ddof=1) * 10000),
        "base": simulate(features, noise, len(evaluation), 6, 1.0, 50503),
        "stress": simulate(features, noise, len(evaluation), 12, 1.25, 50504),
    }
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
