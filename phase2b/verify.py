"""Verification of paired, chronologically issued probabilities."""

import numpy as np
import pandas as pd
from scipy.special import expit, logit

from phase2b.forecast import loss

MODELS = ["A", "B", "V", "C", "D", "blend"]


def episodes(f, h):
    overlapping = []
    for row in f.loc[f.y == 1].itertuples():
        if overlapping and row.e + 1 <= overlapping[-1][1]:
            group = overlapping[-1]
            group[1] = row.m
            group[2] = min(group[2], row.hit)
            group[3] = max(group[3], row.hit)
        else:
            overlapping.append([row.e + 1, row.m, row.hit, row.hit])
    groups = []
    for start, stop, first, last in overlapping:
        if groups and first - groups[-1][2] < h:
            groups[-1][1:] = [stop, last]
        else:
            groups.append([start, stop, last])
    masks = [(f.m >= start) & (f.e < stop) for start, stop, _ in groups]
    quiet = 0
    end = -1
    for row in f.loc[f.y == 0].itertuples():
        if row.e >= end and all(row.m < a or row.e >= b for a, b, _ in groups):
            quiet += 1
            end = row.m
    return masks, quiet


def nonoverlap(f):
    end = -1
    ids = []
    for row in f.itertuples():
        if row.e >= end:
            ids.append(row.Index)
            end = row.m
    return f.loc[ids]


def indices(n, size):
    rng = np.random.default_rng(202615)
    starts = rng.integers(0, n - size + 1, (5000, (n + size - 1) // size))
    return (starts[:, :, None] + np.arange(size)).reshape(5000, -1)[:, :n]


def discrimination(y, q):
    if len(np.unique(y)) != 2:
        return np.nan, np.nan
    ix = np.unique(-q, return_inverse=True)[1]
    pos = np.bincount(ix, weights=y).cumsum()
    total = np.bincount(ix).cumsum()
    ap = (np.diff(np.r_[0, pos]) * pos / total).sum() / pos[-1]
    roc = np.trapezoid(
        np.r_[0, pos] / pos[-1], np.r_[0, total - pos] / (total[-1] - pos[-1])
    )
    return ap, roc


def calibration(y, q, draws=None):
    """Joint logistic recalibration diagnostic. Use exact resample multiplicities."""
    x = logit(q)
    ix = (
        np.arange(len(x))[None, :]
        if draws is None
        else np.vstack([np.arange(len(x)), draws])
    )
    mu = x.mean()
    sd = x.std()
    coef = np.full((len(ix), 2), np.nan)
    if sd < 1e-12:
        return coef
    x = (x - mu) / sd
    # Collapse ties, then solve independent 2x2 Newton steps in batches.
    z, inv = np.unique(x, return_inverse=True)
    counts = np.zeros((len(ix), len(z)))
    np.add.at(counts, (np.arange(len(ix))[:, None], inv[ix]), 1.0)
    target = np.column_stack([y[ix].sum(1), (x * y)[ix].sum(1)])
    a = np.zeros(len(ix))
    b = np.zeros(len(ix))
    # A finite two-parameter MLE needs overlapping class ranges.
    positive = y[ix] == 1
    values = x[ix]
    live = np.flatnonzero(
        (
            np.where(positive, values, -np.inf).max(1)
            > np.where(~positive, values, np.inf).min(1)
        )
        & (
            np.where(~positive, values, -np.inf).max(1)
            > np.where(positive, values, np.inf).min(1)
        )
    )
    for _ in range(45):
        if not len(live):
            break
        p = expit(a[live, None] + b[live, None] * z)
        expected = counts[live] * p
        w = expected * (1 - p)
        ga = target[live, 0] - expected.sum(1)
        gb = target[live, 1] - expected @ z
        aa = w.sum(1)
        ab = w @ z
        bb = w @ (z * z)
        det = aa * bb - ab**2
        ok = (det > 1e-9) & np.isfinite(det)
        done = ok & (np.maximum(abs(ga), abs(gb)) < 1e-8)
        ids = live[done]
        coef[ids, 0] = a[ids] - mu * b[ids] / sd
        coef[ids, 1] = b[ids] / sd
        more = ok & ~done
        live = live[more]
        a[live] += ((bb * ga - ab * gb)[more] / det[more]).clip(-3, 3)
        b[live] += ((aa * gb - ab * ga)[more] / det[more]).clip(-3, 3)
    return coef


def reliability(y, q):
    if len(y) < 20:
        return []
    bins = []
    start = 0
    order = np.argsort(q)
    for j in range(1, 11):
        stop = int(np.sum(q < j / 10))
        if stop - start >= 20:
            bins.append([start, stop])
            start = stop
    bins[-1][1] = len(q)
    return [
        [len(ids), q[ids].mean(), y[ids].mean()]
        for a, b in bins
        if len(ids := order[a:b])
    ]


def ci(x):
    return np.quantile(x, [0.025, 0.975])


def score(f, tag, stats, bins, pairs):
    y = f.y.to_numpy()
    q = f[MODELS].to_numpy().clip(0.01, 0.99)
    ll = loss(y[:, None], q)
    bs = (q - y[:, None]) ** 2
    for size in [13, 26] if tag == "primary" else [13]:
        if len(f) < size:
            continue
        idx = indices(len(f), size)
        for j, model in enumerate(MODELS):
            if model == "D":
                continue
            for label, metric in (("log", ll), ("brier", bs)):
                diff = metric[:, j] - metric[:, 4]
                pairs.append(
                    [tag, size, model, label, diff.mean(), *ci(diff[idx].mean(1))]
                )
    for j, model in enumerate(MODELS):
        prob = q[:, j]
        cal = calibration(y, prob, indices(len(f), 13) if tag == "primary" else None)
        valid = cal[1:][np.isfinite(cal[1:]).all(1)]
        bounds = (
            np.quantile(valid, [0.025, 0.975], axis=0).T.ravel()
            if len(valid)
            else [np.nan] * 4
        )
        stats.append(
            [
                tag,
                model,
                len(y),
                y.sum(),
                y.mean(),
                prob.mean(),
                ll[:, j].mean(),
                bs[:, j].mean(),
                1 - bs[:, j].mean() / bs[:, 0].mean(),
                1 - bs[:, j].mean() / bs[:, 3].mean(),
                *discrimination(y, prob),
                *cal[0],
                *bounds,
                len(valid),
            ]
        )
        bins.extend([[tag, model, *row] for row in reliability(y, prob)])
    return ll[:, 3] - ll[:, 4]


def recovery_scores(a):
    f = a.loc[a.included]
    labels = np.arange(-1, 2)
    y = f.outcome.to_numpy()[:, None] == labels
    p = f[["loss", "neither", "rebound"]].to_numpy()
    n = len(f)
    counts = y.sum(0)
    if not n:
        return pd.DataFrame(), pd.DataFrame()
    rates = counts / n
    z = 1.95996398454
    center = (rates + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(rates * (1 - rates) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    table = pd.DataFrame(
        {
            "class": ["loss", "neither", "rebound"],
            "n": counts,
            "rate": rates,
            "low": center - half,
            "high": center + half,
        }
    )
    rows = []
    draws = indices(n, 1)
    for name, score0, score1 in [
        ("log", np.log(3), -np.log(p[y])),
        ("brier", 2 / 3, ((p - y) ** 2).sum(1)),
    ]:
        rows.append(
            [name, score0, score1.mean(), *ci((score0 - score1)[draws].mean(1))]
        )
    return table, pd.DataFrame(
        rows, columns=["metric", "uniform", "empirical", "gain_low", "gain_high"]
    )


def decision(stats, pairs, count, episode, ok):
    s = stats[stats.panel == "primary"].set_index("model")
    ref = s.loc["C", "logloss"]
    d = s.loc["D"]
    gains = pairs.query("reference=='C' and metric=='log'")
    g = gains[gains.panel == "primary"].set_index("weeks")
    delayed = gains.loc[gains.panel == "delay", "gain"].iloc[0]
    n = count[count.panel == "primary"].iloc[0]
    support = n.episodes >= 20 and n.quiet >= 30 and ok
    gates = {
        "support": support,
        "relative": 1 - d.logloss / ref >= 0.02,
        "interval": g.loc[13, "low"] > 0,
        "A": d.logloss < s.loc["A", "logloss"],
        "B": d.logloss < s.loc["B", "logloss"],
        "brier": d.brier <= s.loc["C", "brier"],
        "delay": delayed > 0,
        "deletion": episode.loc[episode.panel == "primary", "remaining_gain"].min() > 0,
        "calibration": abs(d.mean_p - d.prevalence) <= 0.05,
    }
    verdict = "inconclusive"
    if all(gates.values()):
        verdict = "strong" if g.loc[26, "low"] > 0 else "dependence sensitive"
    elif support and g.loc[13, "high"] < 0.02 * ref:
        verdict = "no incremental skill demonstrated"
    return pd.DataFrame([{**gates, "verdict": verdict}])
