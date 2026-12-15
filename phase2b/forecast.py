"""Closed annual walk-forward fits using positional receipts on verified sessions."""

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import linprog
from scipy.special import expit

from study import require_development

RIDGE = {
    "V": ["vol"],
    "C": ["vol", "prior"],
    "D": ["vol", "prior", "spread", "distance"],
}
PENALTIES = (10.0, 1.0, 0.1)
LEVELS = (0.1, 0.5, 0.9)
YEARS = range(2012, 2022)


def origins(p):
    require_development(p.index)
    ix = p.index
    iso = ix.isocalendar()
    return np.flatnonzero(
        (~iso.duplicated(["year", "week"])).to_numpy() & (ix.year >= 2005)
    )


def receipts(p, t, delay, h):
    require_development(p.index)
    if (
        delay not in (1, 2)
        or h not in (20, 40, 60)
        or (t < 252).any()
        or (t + delay + h >= len(p)).any()
    ):
        raise ValueError("incomplete verification window")
    s = p.index
    e = t + delay
    return pd.DataFrame(
        {
            "origin": s[t],
            "available": s[t + 1],
            "entry": s[e],
            "maturity": s[e + h],
            "t": t,
            "e": e,
            "m": e + h,
            "year": s[t].year,
        }
    )


def panel(p, h=20, delay=1, favorable=False):
    t = origins(p)
    t = t[t + delay + h < len(p)]
    a = receipts(p, t, delay, h)
    e = a.e.to_numpy()
    m = a.m.to_numpy()
    c = p.C.to_numpy()
    g = p.G.to_numpy()
    a["vol"] = np.log(
        np.log(p.C).diff().rolling(20).std().iloc[t].clip(lower=1e-6).to_numpy()
    )
    a["spread"] = c[t] / c[t - 63] - g[t] / g[t - 63]
    a["distance"] = 1 - c[t] / p.C.rolling(252).max().to_numpy()[t]
    a["excess"] = c[m] / c[e] - g[m] / g[e]
    if favorable:
        a["y"] = (a.excess > 0.01).astype(int)
        a["hit"] = np.where(a.y, m, -1)
    else:
        path = c[e[:, None] + np.arange(1, h + 1)]
        crossed = path <= c[e, None] * (0.95 if h == 20 else 0.90)
        a["y"] = crossed.any(axis=1).astype(int)
        a["hit"] = np.where(a.y, e + 1 + crossed.argmax(axis=1), -1)
    a["hit_date"] = p.index[a.hit].where(a.hit >= 0)
    j = m.searchsorted(t, side="left") - 1
    a["prior"] = np.where(j >= 0, a.y.to_numpy()[j], np.nan)
    a["prior_maturity"] = p.index[m[j]].where(j >= 0)
    return a


def split(a, year):
    first = a.loc[a.year == year, "t"].min()
    train = a.loc[a.m + 5 < first]
    test = a.loc[(a.year == year) & (a.maturity.dt.year == year)]
    if train.empty or test.empty or train.m.max() + 5 >= test.t.min():
        raise ValueError("invalid partition")
    return train, test


def design(train, test, cols):
    x = train[cols].to_numpy()
    mu = x.mean(0)
    sd = x.std(0)
    sd[sd == 0] = 1

    def transform(z):
        return np.column_stack([np.ones(len(z)), (z - mu) / sd])

    return transform(x), transform(test[cols].to_numpy())


def base(y):
    return (np.sum(y) + 0.5) / (len(y) + 1)


def fit(x, y, z, k):
    """Newton solve of mean logistic loss with unpenalized intercept."""
    if len(np.unique(y)) < 2:
        return np.full(len(z), base(y)), "one_class"
    b = np.zeros(x.shape[1])
    pen = np.diag([0.0] + [k] * (len(b) - 1))
    for _ in range(50):
        prob = expit(x @ b)
        grad = x.T @ (prob - y) / len(y) + pen @ b
        if np.max(np.abs(grad)) < 1e-10:
            return expit(z @ b), "ok"
        hess = (x.T * (prob * (1 - prob))) @ x / len(y) + pen
        try:
            b -= np.linalg.solve(hess, grad)
        except np.linalg.LinAlgError:
            break
    return np.full(len(z), base(y)), "failed"


def loss(y, prob):
    q = np.clip(np.asarray(prob), 0.01, 0.99)
    return -np.where(np.asarray(y), np.log(q), np.log1p(-q))


def walk(a, tag, ledger):
    a = a.dropna(subset=["prior"])
    if not (a.prior_maturity < a.origin).all():
        raise ValueError("immature prior")
    saved = []
    inner = {}
    for year in range(2008, 2022):
        train, test = split(a, year)
        y = train.y.to_numpy()
        out = test.copy()
        out["A"] = base(y)
        out["B"] = out.A
        for state in (0, 1):
            cell = train.loc[train.prior == state, "y"]
            if len(cell) >= 20:
                out.loc[out.prior == state, "B"] = base(cell)
        for model, cols in RIDGE.items():
            x, z = design(train, test, cols)

            def record(
                k,
                status,
                stage,
                n,
                score,
                year=year,
                model=model,
                y=y,
                train=train,
                test=test,
            ):
                ledger.append(
                    [
                        tag,
                        year,
                        model,
                        stage,
                        k,
                        len(y),
                        y.sum(),
                        train.maturity.max(),
                        test.origin.min(),
                        len(test),
                        n,
                        score,
                        status,
                    ]
                )

            if year in YEARS:
                pooled = pd.concat([inner[j, model] for j in range(2008, year)])
                pooled = pooled.loc[pooled.m + 5 < test.t.min()]
                avg = pooled[list(PENALTIES)].mean()
                best = avg.idxmin()
                pred, status = fit(x, y, z, best)
                out[model] = pred
                record(best, status, "outer", len(pooled), avg[best])
            if year < 2021:
                block = test[["m"]].copy()
                for k in PENALTIES:
                    pred, status = fit(x, y, z, k)
                    block[k] = loss(test.y, pred)
                    record(k, status, "inner", len(test), block[k].mean())
                inner[year, model] = block
        if year in YEARS:
            out["blend"] = (out.A + out.D) / 2
            saved.append(out)
    return pd.concat(saved, ignore_index=True)


def pinball(y, p, q):
    r = y - p
    return np.maximum(q * r, (q - 1) * r)


def quantile_fit(x, y, z, q):
    eye = sparse.eye(len(y))
    obj = np.r_[np.zeros(x.shape[1]), np.full(len(y), q), np.full(len(y), 1 - q)]
    result = linprog(
        obj,
        A_eq=sparse.hstack([x, eye, -eye]),
        b_eq=y,
        bounds=[(None, None)] * x.shape[1] + [(0, None)] * (2 * len(y)),
        method="highs",
    )
    if not result.success:
        raise ValueError(result.message)
    return z @ result.x[: x.shape[1]]


def quantiles(a):
    frames = []
    for year in YEARS:
        train, test = split(a, year)
        y = train.excess.to_numpy()
        for name, cols in [
            ("empirical", []),
            ("vol", ["vol"]),
            ("extended", ["vol", "spread", "distance"]),
        ]:
            if cols:
                x, z = design(train, test, cols)
                raw = np.column_stack([quantile_fit(x, y, z, q) for q in LEVELS])
            else:
                raw = np.tile(np.quantile(y, LEVELS), (len(test), 1))
            out = test[["origin", "available", "entry", "maturity", "excess"]].copy()
            out["train_end"] = train.maturity.max()
            out["model"] = name
            out["crossed"] = (np.diff(raw, axis=1) < 0).any(axis=1)
            out[["q10", "q50", "q90"]] = np.sort(raw, axis=1)
            frames.append(out)
    forecasts = pd.concat(frames, ignore_index=True)
    scores = []
    for name, f in forecasts.groupby("model"):
        scores.append(
            [
                name,
                len(f),
                f.crossed.mean(),
                f.excess.between(f.q10, f.q90).mean(),
                (f.q90 - f.q10).mean(),
                *[
                    pinball(f.excess, f[col], q).mean()
                    for q, col in zip(LEVELS, ["q10", "q50", "q90"], strict=True)
                ],
            ]
        )
    return forecasts, pd.DataFrame(
        scores,
        columns=[
            "model",
            "n",
            "crossing",
            "coverage",
            "width",
            "loss10",
            "loss50",
            "loss90",
        ],
    )


def recovery(p):
    dates = origins(p)
    peaks = p.C.rolling(252).max().to_numpy()
    c = p.C.to_numpy()
    next_t = 0
    keep = []
    for t in dates:
        if t < next_t or c[t] > 0.9 * peaks[t]:
            continue
        if t + 41 >= len(p):
            break
        keep.append(t)
        reset = np.flatnonzero(c[t + 1 :] > 0.95 * peaks[t])
        if not len(reset):
            break
        next_t = max(t + 42, t + 1 + reset[0])
    t = np.asarray(keep, dtype=int)
    a = receipts(p, t, 1, 40)
    e = t + 1
    path = c[e[:, None] + np.arange(1, 41)]
    side = (path >= 1.05 * c[e, None]).astype(int) - (path <= 0.95 * c[e, None]).astype(
        int
    )
    first = (side != 0).argmax(1)
    a["outcome"] = side[np.arange(len(a)), first]
    a["first_hit"] = p.index[e + 1 + first].where(a.outcome != 0)
    a["included"] = (a.year >= 2012) & (a.year == a.maturity.dt.year)
    for year in YEARS:
        cut = dates[p.index[dates].year == year][0]
        train = a.loc[a.m + 5 < cut]
        mask = (a.year == year) & a.included
        a.loc[mask, "n_train"] = len(train)
        for k, col in enumerate(["loss", "neither", "rebound"], -1):
            a.loc[mask, col] = ((train.outcome == k).sum() + 0.5) / (len(train) + 1.5)
    return a
