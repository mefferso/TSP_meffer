"""Causal order schedules. Execution delegated to the accepted Phase 1 engine."""

import operator
from functools import lru_cache, reduce
from hashlib import sha256

import numpy as np
import pandas as pd

from study import (
    G,
    features,
    metrics,
    require_development,
    rounded_percentages,
    simulate,
)

C, S, I, _ = np.eye(4)
EQ = np.array([0.34, 0.33, 0.33, 0])
HORIZONS = {
    "base": (21, 63, 126, 252),
    "short": (19, 57, 114, 228),
    "long": (23, 69, 138, 276),
}
FAMILIES = {
    "A": [
        "edge1",
        "edge3",
        "edge6",
        "edge12",
        "grad",
        "binary",
        "gradDaily",
        "binaryDaily",
    ],
    "B": ["vol21", "scale21", "scale63"],
    "C": ["winner12", "tilt12", "winnerMix", "tiltMix"],
    "D": ["partial", "band", "budget"],
}
TRIALS = reduce(operator.iadd, FAMILIES.values(), [])
FROZEN = ["C", "S", "I", "mixed", "trend", "momentum"]
CONTROLS = FROZEN + ["equal", "fixed60", "fixed80", "GEM", "Faber", "vol63"]
MATCH = ["trend", "momentum", "GEM", "Faber", "vol63"] + [
    n for n in TRIALS if n not in FAMILIES["C"]
]
CHECKSUM = "fd5ee50bd57205b0dedfaf6b6dbbd9aa66ca2fb070577a0b5e94cd568d2b44b6"


@lru_cache(maxsize=1024)
def rounded(row):
    return rounded_percentages(row) / 100


def schedule(v, mode):
    last = 0
    month = None
    ready = False
    dates = []
    for d, x in v.items():
        if mode == "band":
            if abs(x - last) < 0.5:
                continue
            last = x
        elif d.to_period("M") != month:
            month = d.to_period("M")
            last = x
            ready = True
        elif ready and x <= last - 0.5:
            ready = False
        else:
            continue
        dates.append(d)
    return pd.DatetimeIndex(dates)


def plans(p, variant="base"):
    require_development(p.index)
    dates = p.loc["2005":].index
    months = dates.to_period("M")
    first = dates[~months.duplicated()]
    out = {}

    def put(name, w, when=first, initial=G):
        if isinstance(w, pd.DataFrame):
            array = w.loc[when].to_numpy()
        else:
            x = w.loc[when].astype(float).to_numpy()[:, None]
            array = x * C + (1 - x) * G
        out[name] = (
            initial,
            pd.DataFrame(
                [rounded(tuple(row)) for row in array], index=when, columns=p.columns
            ),
        )

    for name, w in zip(FROZEN[:3], [C, S, I], strict=True):
        out[name] = (w, p.iloc[:0])
    for name, w in {
        "mixed": [0.6, 0.2, 0.2, 0],
        "equal": EQ,
        "fixed60": 0.6 * C + 0.4 * G,
        "fixed80": 0.8 * C + 0.2 * G,
    }.items():
        out[name] = (
            w,
            pd.DataFrame([w] * len(first[1:]), columns=p.columns, index=first[1:]),
        )
    f = features(p, 200, 252)
    put("trend", f.trend > 0, dates)
    put("momentum", f.momentum > 0)
    end = p.C.groupby(p.index.to_period("M")).last()
    faber = (end > end.rolling(10).mean()).shift(1)
    put("Faber", pd.Series(faber.loc[first.to_period("M")].to_numpy(), index=first))
    horizons = HORIZONS[variant]
    r = [p.pct_change(n, fill_method=None).loc[dates] for n in horizons]
    if any(t.isna().any().any() for t in r):
        raise ValueError("incomplete warmup")
    votes = [t.C > t.G for t in r]
    gem = np.where((r[-1].I > r[-1].C).to_numpy()[:, None], I, C)
    put(
        "GEM",
        pd.DataFrame(
            np.where(votes[-1].to_numpy()[:, None], gem, G),
            index=dates,
            columns=p.columns,
        ),
    )
    for name, vote in zip(FAMILIES["A"][:4], votes, strict=True):
        put(name, vote)
    v = sum(votes) / 4
    for suffix, when in [("", first), ("Daily", dates)]:
        put("grad" + suffix, v, when)
        put("binary" + suffix, v >= 0.75, when)
    put("partial", 0.25 + 0.5 * v)
    for name in ("band", "budget"):
        put(name, v, schedule(v, name))
    for label, h in zip(("21", "63"), horizons[:2], strict=True):
        sigma = p.C.pct_change(fill_method=None).rolling(h).std() * np.sqrt(252)
        x = (0.15 / sigma).clip(upper=1)
        put("vol" + label, x)
        put("scale" + label, x * v)
    for label, scores in [("12", r[-1]), ("Mix", sum(r) / 4)]:
        ranks = (
            scores[["C", "S", "I"]]
            .rank(axis=1, ascending=False, method="first")
            .to_numpy()
            .astype(int)
            - 1
        )
        for name, allocation in [("winner", [1, 0, 0]), ("tilt", [0.6, 0.3, 0.1])]:
            w = pd.DataFrame(
                np.array(allocation)[ranks], index=dates, columns=list("CSI")
            )
            w["G"] = 0.0
            put(name + label, w, first, EQ)
            if label == "Mix" and name == "tilt":
                combo = w.mul(v, axis=0)
                combo["G"] = 1 - v
                put("combo", combo)
    return out


def execute(sample, plan, delay):
    initial, orders = plan
    log = simulate(sample, initial, orders, delay=delay)
    requested = 1 - orders.G.reindex(log.index).shift(delay)
    log["denied"] = (log.blocked.eq(1) & (requested > log.risk + 1e-10)).astype(int)
    return log


def matches(log):
    require_development(log.index)
    ix = log.index
    first = ix[~ix.to_period("M").duplicated()]
    result = {}
    targets = {}
    for year in range(2008, 2022):
        prior = log.loc[log.index.year < year]
        # Completed intervals ending through the sixth-to-last prior close.
        targets[year] = int(np.floor(prior.risk.iloc[:-6].mean() * 100 + 0.5))
    for d in first[first.year >= 2008]:
        x = targets[d.year] / 100
        result[d] = x * C + (1 - x) * G
    return (
        C,
        pd.DataFrame.from_dict(result, orient="index", columns=list("CSIG")),
    ), targets


def paths(p, combo=False):
    sample = p.loc["2005":]
    names = ["combo"] if combo else CONTROLS + TRIALS
    logs = {}
    history = {}
    for variant, delay in [("base", 1), ("delay", 2), ("short", 1), ("long", 1)]:
        signals = plans(p, "base" if variant == "delay" else variant)
        active = (
            names
            if combo or variant == "base"
            else TRIALS + (["C", "equal"] if variant == "delay" else [])
        )
        logs[variant] = {n: execute(sample, signals[n], delay) for n in active}
        if variant == "base":
            if not combo:
                ref = pd.DataFrame({n: metrics(logs["base"][n]) for n in FROZEN}).T
                if (
                    sha256(ref.to_csv(float_format="%.8f").encode()).hexdigest()
                    != CHECKSUM
                ):
                    raise ValueError("frozen reproduction failed")
            for name in ["combo"] if combo else MATCH:
                target, history[name] = matches(logs["base"][name])
                logs["base"]["match_" + name] = execute(sample, target, 1)
    return logs, history
