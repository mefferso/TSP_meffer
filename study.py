"""Daily close simulation in C,S,I,G order."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from acquire import CACHE, catalog, fetch, validate

LOCK = pd.Timestamp("2022-01-01")
G = np.eye(4)[3]


def require_development(index):
    """Reject undated or quarantined research inputs before inspecting values."""
    if (
        not isinstance(index, pd.DatetimeIndex)
        or index.tz is not None
        or index.empty
        or index.hasnans
        or not index.is_monotonic_increasing
        or not index.is_unique
        or index.max() >= LOCK
    ):
        raise ValueError("expected ordered development dates before 2022-01-01")


def development(p, cutoff=LOCK):
    if pd.isna(pd.Timestamp(cutoff)) or pd.Timestamp(cutoff) > LOCK:
        raise ValueError("holdout locked")
    result = p.loc[p.index < pd.Timestamp(cutoff)].copy()
    require_development(result.index)
    return result


def _proportions(w):
    w = np.asarray(w, float)
    if (
        w.shape != (4,)
        or (w < 0).any()
        or not np.isclose(w.sum(), 1, rtol=0, atol=1e-10)
    ):
        raise ValueError("allocation")
    return w


def weights(w):
    w = _proportions(w)
    if not np.allclose(w * 100, np.rint(w * 100), rtol=0, atol=1e-9):
        raise ValueError("whole percentages required")
    return w


def rounded_percentages(w):
    """Strategy utility returning integer percentages. Ties favor C, S, I, G."""
    raw = _proportions(w) * 100
    base = np.floor(raw).astype(int)
    order = np.argsort(-np.round(raw - base, 10), kind="stable")
    base[order[: 100 - base.sum()]] += 1
    return base


def allowed(day, count, current, target):
    if day < pd.Timestamp("2008-05-01") or count < 2:
        return True
    return target[3] > current[3] and (target[:3] <= current[:3] + 1e-12).all()


def simulate(prices, initial, orders, delay=1, capital=10000, monthly=0, election=G):
    require_development(prices.index)
    validate(prices)
    if list(prices) != list("CSIG") or len(prices) < 2:
        raise ValueError("development CSIG only")
    if (
        type(delay) != int
        or delay < 1
        or capital <= 0
        or monthly < 0
        or not np.isfinite([monthly, capital]).all()
    ):
        raise ValueError("execution parameters")
    if (
        not orders.index.is_unique
        or len(orders.index.difference(prices.index))
        or list(orders) != list("CSIG")
    ):
        raise ValueError("unaligned targets")
    queue = {prices.index.get_loc(d) + delay: weights(w) for d, w in orders.iterrows()}
    balance = capital * weights(initial)
    election = weights(election)
    rows = [(capital, 0.0, 1 - balance[3] / capital, 0, 0, 0)]
    ratios = prices.to_numpy()[1:] / prices.to_numpy()[:-1]
    count = 0
    for i, day in enumerate(prices.index[1:], 1):
        prev = balance.sum()
        balance *= ratios[i - 1]
        ret = balance.sum() / prev - 1
        flow = 0
        if day.to_period("M") != prices.index[i - 1].to_period("M"):
            count = 0
            flow = monthly
            balance += flow * election
        current = balance / balance.sum()
        traded = blocked = 0
        if i in queue and not np.allclose(queue[i], current, atol=1e-10, rtol=0):
            if allowed(day, count, current, queue[i]):
                balance = balance.sum() * queue[i]
                count += 1
                traded = 1
            else:
                blocked = 1
        rows.append(
            (balance.sum(), ret, 1 - balance[3] / balance.sum(), traded, blocked, flow)
        )
    return pd.DataFrame(
        rows,
        index=prices.index,
        columns=["wealth", "return", "risk", "trades", "blocked", "flow"],
    )


def metrics(log):
    require_development(log.index)
    r = log["return"].iloc[1:]
    years = (log.index[-1] - log.index[0]).days / 365.2425
    nav = (1 + log["return"]).cumprod()
    dd = (nav / nav.cummax() - 1).min()
    growth = nav.iloc[-1] ** (1 / years) - 1

    def ratio(a, b):
        return a / b if b > 0 else np.nan

    return {
        "CAGR": growth,
        "drawdown": dd,
        "Sharpe": ratio(r.mean(), r.std()) * np.sqrt(252),
        "Sortino": ratio(r.mean(), np.sqrt(np.minimum(r, 0).pow(2).mean()))
        * np.sqrt(252),
        "Calmar": ratio(growth, -dd),
        "terminal": log.wealth.iloc[-1],
        "invested": (log.risk.iloc[:-1] > 1e-10).mean(),
        "mean_equity": log.risk.iloc[:-1].mean(),
        "trades_year": log.trades.sum() / years,
        "blocked": log.blocked.sum(),
    }


def positive(value):
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or value < 1:
        raise ValueError("positive integer required")
    return int(value)


def features(p, average, momentum):
    average, momentum = positive(average), positive(momentum)
    require_development(p.index)
    return pd.DataFrame(
        {
            "trend": p.C / p.C.rolling(average).mean() - 1,
            "momentum": p.C.pct_change(momentum, fill_method=None),
        }
    )


def run(p, c):
    positive(c["average"])
    positive(c["momentum"])
    if "election" not in c:
        raise ValueError("explicit contribution election required")
    election = weights(c["election"])
    p = development(p, c["holdout"])
    f = features(p, c["average"], c["momentum"])
    sample = p.loc[c["start"] :]
    if f.loc[sample.index].isna().any().any():
        raise ValueError("insufficient warmup")
    empty = sample.iloc[:0]
    plans = {name: (np.eye(4)[i], empty) for i, name in enumerate("CSI")}
    months = sample.index.to_period("M")
    first = sample.index[~months.duplicated()][1:]
    plans["mixed"] = (
        c["mixed"],
        pd.DataFrame([c["mixed"]] * len(first), index=first, columns=list("CSIG")),
    )
    for name in f:
        signal = f.loc[sample.index, name] > 0
        if name == "momentum":
            signal = signal.loc[first.union(sample.index[:1])]
        targets = np.eye(4)[np.where(signal, 0, 3)]
        plans[name] = (
            G,
            pd.DataFrame(targets, index=signal.index, columns=list("CSIG")),
        )
    results = {}
    for name, (initial, orders) in plans.items():
        log = simulate(
            sample,
            initial,
            orders,
            c["delay"],
            c["capital"],
            c["monthly"],
            election=election,
        )
        log.to_csv(CACHE / f"log-{name}.csv")
        results[name] = metrics(log)
    return pd.DataFrame(results).T


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    p = fetch(next(catalog()))
    manifest = json.loads(Path("snapshot.json").read_text())
    if sha256((CACHE / "TSP.csv").read_bytes()).hexdigest() != manifest["sha256"]:
        raise ValueError("unrecognized cache")
    report = run(p, json.loads(Path("experiment.json").read_text()))
    report.to_csv("results.csv", float_format="%.8f")
    print(report.round(4).to_string())
