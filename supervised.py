"""Closed, development-only supervised contract. No callbacks or imported labels."""

from dataclasses import dataclass

import numpy as np
import pandas as pd

import artifact
from acquire import validate
from study import features, positive, require_development


@dataclass(frozen=True)
class Window:
    train: int
    valid: int
    test: int
    embargo: int = 0
    rolling: bool = False

    def __post_init__(self):
        for n in (self.train, self.valid, self.test):
            positive(n)
        if (
            type(self.embargo) is not int
            or self.embargo < 0
            or type(self.rolling) is not bool
        ):
            raise ValueError("invalid window")


def _verify(rows, sessions, delay, holding):
    """Require exact posting-session receipts, not just plausible ordering."""
    require_development(sessions)
    require_development(rows.index)
    offsets = {"origin": 0, "available": 1, "entry": delay, "maturity": delay + holding}
    pos = sessions.get_indexer(rows.index)
    if (pos < 0).any() or pos[-1] + delay + holding >= len(sessions):
        raise ValueError("outcome beyond authorized calendar")
    for column, offset in offsets.items():
        if column not in rows or not rows[column].equals(
            pd.Series(sessions[pos + offset], index=rows.index)
        ):
            raise ValueError(f"unverified {column}")
    if not np.isfinite(rows[["trend", "momentum", "y"]].to_numpy()).all():
        raise ValueError("missing observations")


def _build(prices, average, momentum, delay, holding):
    """Input must already be isolated. Only synthetic tests bypass artifact.load."""
    require_development(prices.index)
    validate(prices)
    if list(prices) != list("CSIG"):
        raise ValueError("raw CSIG only")
    delay, holding = positive(delay), positive(holding)
    sessions = prices.index
    f = features(prices, average, momentum)
    start = max(average - 1, momentum)
    stop = len(sessions) - delay - holding
    if stop <= start:
        raise ValueError("no mature outcomes")
    pos = np.arange(start, stop)
    rows = f.iloc[pos].copy()
    rows["origin"] = sessions[pos]
    # Conservative session contract: yesterday's close available before today's noon.
    rows["available"] = sessions[pos + 1]
    rows["entry"] = sessions[pos + delay]
    rows["maturity"] = sessions[pos + delay + holding]
    close = prices.C.to_numpy()
    rows["y"] = close[pos + delay + holding] / close[pos + delay] - 1
    _verify(rows, sessions, delay, holding)
    return rows


def _folds(rows, sessions, window, delay, holding):
    """Back up from each right boundary to the last strictly mature left row."""
    _verify(rows, sessions, delay, holding)
    ends = sessions.get_indexer(rows.maturity)
    origins = sessions.get_indexer(rows.index)
    if (
        (ends < 0).any()
        or (origins < 0).any()
        or not rows.maturity.is_monotonic_increasing
    ):
        raise ValueError("unverified calendar")

    def before(i):
        return int(np.searchsorted(ends, origins[i] - window.embargo, side="left"))

    next_start = 0
    for i in range(window.train + window.valid, len(rows) - window.test + 1):
        if i < next_start:
            continue
        valid_end = before(i)
        valid_start = valid_end - window.valid
        if valid_start < window.train:
            continue
        train_end = before(valid_start)
        if train_end < window.train:
            continue
        start = train_end - window.train if window.rolling else 0
        yield (
            rows.iloc[start:train_end],
            rows.iloc[valid_start:valid_end],
            rows.iloc[i : i + window.test],
        )
        next_start = i + window.test


def _fit(train, penalty):
    """Two fixed features. Every fitted statistic is local to this training slice."""
    x = train[["trend", "momentum"]].to_numpy()
    y = train.y.to_numpy()
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    z = (x - center) / scale
    beta = np.linalg.solve(z.T @ z + penalty * np.eye(2), z.T @ (y - y.mean()))
    return center, scale, beta, y.mean()


def _loss(train, evaluation, penalty):
    center, scale, beta, intercept = _fit(train, penalty)
    x = evaluation[["trend", "momentum"]].to_numpy()
    prediction = (x - center) / scale @ beta + intercept
    return float(np.mean((prediction - evaluation.y.to_numpy()) ** 2))


def evaluate(*, average, momentum, delay, holding, inner, outer, penalties):
    """Only public scoring path. Accept scalar configuration, never code or data."""
    if type(inner) is not Window or type(outer) is not Window:
        raise ValueError("use Window objects without horizon overrides")
    if (
        type(penalties) not in (list, tuple)
        or not penalties
        or any(
            type(p) not in (float, int) or not np.isfinite(p) or p <= 0
            for p in penalties
        )
    ):
        raise ValueError("positive penalties required")
    prices = artifact.load()
    sessions = prices.index
    rows = _build(prices, average, momentum, delay, holding)
    results = []
    for train, valid, test in _folds(rows, sessions, outer, delay, holding):
        # Even inner test labels must mature within the outer training calendar.
        pool = train.loc[train.maturity <= train.index[-1]]
        splits = list(_folds(pool, sessions, inner, delay, holding))
        if not splits:
            raise ValueError("no inner folds")
        losses = [np.mean([_loss(a, b, k) for a, b, _ in splits]) for k in penalties]
        best = penalties[int(np.argmin(losses))]
        results.append(
            {
                "first_test": test.index[0],
                "last_maturity": test.maturity.iloc[-1],
                "penalty": best,
                "validation_mse": _loss(train, valid, best),
                "test_mse": _loss(pd.concat([train, valid]), test, best),
            }
        )
    if not results:
        raise ValueError("no outer folds")
    return results
