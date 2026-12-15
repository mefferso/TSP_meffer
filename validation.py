"""Chronological research primitives. Inputs indexed by information date."""

import numpy as np

from study import require_development


def folds(index, train, valid, test, horizon, embargo=0, rolling=False):
    require_development(index)
    if min(train, valid, test, horizon) < 1 or embargo < 0:
        raise ValueError("invalid windows")
    gap = horizon + embargo
    first = train + gap + valid + gap
    # Positional scheduling only. Never used for supervised evaluation.
    for start in range(first, len(index) - test - horizon + 1, test):
        v = start - gap - valid
        end = v - gap
        yield (
            index[end - train if rolling else 0 : end],
            index[v : v + valid],
            index[start : start + test],
        )


def nested(*args, **kwargs):
    """Retired. An origin index alone cannot authenticate outcomes."""
    raise ValueError("use supervised.evaluate with the development artifact")


def blocks(values, size, draws=1000, seed=42):
    require_development(getattr(values, "index", None))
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
    require_development(features.index)
    yield "all", features.copy()
    for column in features:
        yield column, features.drop(columns=column)
