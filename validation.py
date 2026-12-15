"""Chronological research primitives. Inputs indexed by information date."""

import numpy as np
import pandas as pd

from study import LOCK


def folds(index, train, valid, test, horizon, embargo=0, rolling=False):
    if (
        not isinstance(index, pd.DatetimeIndex)
        or index.hasnans
        or not index.is_monotonic_increasing
        or not index.is_unique
        or index.max() >= LOCK
    ):
        raise ValueError("unsafe index")
    if min(train, valid, test, horizon) < 1 or embargo < 0:
        raise ValueError("invalid windows")
    gap = horizon + embargo
    first = train + gap + valid + gap
    # Last label in each partition must mature before the next partition.
    for start in range(first, len(index) - test - horizon + 1, test):
        v = start - gap - valid
        end = v - gap
        yield (
            index[end - train if rolling else 0 : end],
            index[v : v + valid],
            index[start : start + test],
        )


def nested(frame, grid, score, inner, outer):
    """score(params, training_copy, evaluation_copy) -> higher is better."""
    candidates = list(grid)
    for train, valid, test in folds(frame.index, **outer):
        splits = list(folds(train, **inner))
        if not splits:
            raise ValueError("no inner folds")

        def objective(params, splits=splits):
            return np.mean(
                [
                    score(params, frame.loc[a].copy(), frame.loc[b].copy())
                    for a, b, _ in splits
                ]
            )

        best = max(candidates, key=objective)
        yield (
            best,
            score(best, frame.loc[train].copy(), frame.loc[valid].copy()),
            score(best, frame.loc[train.union(valid)].copy(), frame.loc[test].copy()),
        )


def blocks(values, size, draws=1000, seed=42):
    x = np.asarray(values)
    if not 1 <= size <= len(x) or draws < 1:
        raise ValueError("block size or draws")
    rng = np.random.default_rng(seed)
    for _ in range(draws):
        starts = rng.integers(len(x) - size + 1, size=int(np.ceil(len(x) / size)))
        yield x[(starts[:, None] + np.arange(size)).ravel()[: len(x)]]


def holm(p):
    p = np.asarray(p, float)
    if p.ndim != 1 or not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError("p values")
    order = p.argsort()
    adjusted = np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    return adjusted.clip(max=1)[order.argsort()]


def ablations(features):
    yield "all", features.copy()
    for column in features:
        yield column, features.drop(columns=column)
