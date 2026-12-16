"""Single simultaneous round. Individual forecasts remain private."""

import numpy as np
import pandas as pd

from phase2b.forecast import design, fit, loss
from phase2b.verify import calibration, discrimination, episodes, nonoverlap
from validation import holm

from .data import FEATURES, OUT, PRIVATE, TRIALS, Q, panels, support

ALPHA = 0.05 / len(TRIALS)
BINARY = {"positive", "event", "curve"}


def target(a, k):
    if k == "event":
        return a.y.to_numpy()
    if k in BINARY:
        return (a.excess > 0).to_numpy(dtype=float)
    return a.excess.to_numpy()


def predict(a, b, k, cols):
    y = target(a, k)
    if not cols:
        if k == "dist":
            return np.tile(np.quantile(y, Q), (len(b), 1))
        return np.full(
            len(b), (y.sum() + 0.5) / (len(y) + 1) if k in BINARY else y.mean()
        )
    x, z = design(a, b, cols)
    if k in BINARY:
        p, status = fit(x, y, z, 0.1)
        if status != "ok":
            raise ValueError(status)
        return p.clip(0.01, 0.99)
    penalty = np.diag([0] + [0.1 * len(a)] * len(cols))
    beta = np.linalg.solve(x.T @ x + penalty, x.T @ y)
    if k == "dist":
        u = (y - x @ beta) / np.exp(a.vol.to_numpy())
        return (z @ beta)[:, None] + np.exp(b.vol.to_numpy())[:, None] * np.quantile(
            u, Q
        )
    return z @ beta


def score(y, p):
    if p.ndim == 1:
        return (y - p) ** 2
    err = y[:, None] - p
    return np.maximum(Q * err, (Q - 1) * err).mean(1)


def groups(masks, n):
    active = np.zeros(n, bool)
    spans = []
    for mask in masks:
        ix = np.flatnonzero(mask)
        lo, hi = ix[0], ix[-1] + 1
        if spans and lo < spans[-1][1]:
            spans[-1] = (spans[-1][0], hi)
        else:
            spans.append((lo, hi))
        active[lo:hi] = True
    quiet = []
    for i in np.flatnonzero(~active):
        if quiet and quiet[-1][1] == i and i - quiet[-1][0] < 5:
            quiet[-1] = (quiet[-1][0], i + 1)
        else:
            quiet.append((i, i + 1))
    return spans, quiet


def draws(g, masks=None):
    rng = np.random.default_rng(3103)
    n = len(g)
    size = 19999
    if masks is not None:
        total = np.zeros(size)
        count = np.zeros(size)
        for blocks in groups(masks, n):
            if not blocks:
                continue
            sums = np.array([g[i:j].sum() for i, j in blocks])
            lengths = np.array([j - i for i, j in blocks])
            ix = rng.integers(len(blocks), size=(size, len(blocks)))
            total += sums[ix].sum(1)
            count += lengths[ix].sum(1)
        return total / count
    a = np.r_[0, np.cumsum(np.tile(g, 2))]
    b, r = divmod(n, 26)
    ix = rng.integers(n, size=(size, b + 1))
    return (
        (a[ix[:, :b] + 26] - a[ix[:, :b]]).sum(1) + a[ix[:, b] + r] - a[ix[:, b]]
    ) / n


def evaluate(meta, splits):
    k = meta["kind"]
    z = pd.concat([b for _, b in splits])
    y = target(z, k)
    models = {
        "base": [],
        "single": ["vol" if k in ("event", "dist") else "r63"],
        "full": FEATURES + (["prior"] if k == "event" else []),
    }
    if k == "curve":
        models["curve"] = FEATURES + ["curve"]
    scores = {}
    metrics = []
    forecasts = z[["origin", "e", "m"]].copy()
    forecasts["target"] = y
    for name, cols in models.items():
        p = np.concatenate([predict(a, b, k, cols) for a, b in splits])
        assert np.isfinite(p).all()
        scores[name] = score(y, p)
        row = {
            **meta,
            "model": name,
            "n": len(z),
            "effective": len(nonoverlap(z)),
            "loss": scores[name].mean(),
        }
        if k in BINARY:
            intercept, slope = calibration(y, p)[0]
            row.update(
                intercept=intercept,
                slope=slope,
                gap=(p - y).mean(),
                AP=discrimination(y, p)[0],
                prevalence=y.mean(),
                logloss=loss(y, p).mean(),
            )
        metrics.append(row)
        if p.ndim == 1:
            forecasts[name] = p
        else:
            forecasts[[name + str(i) for i in range(3)]] = p
    ref, cand = list(models)[-2:]
    g = scores[ref] - scores[cand]
    s = {
        **meta,
        **support(z, k),
        "gain": g.mean(),
        "relative": g.mean() / scores[ref].mean(),
        "worst_relative": min(
            1 - scores[cand].mean() / v.mean()
            for key, v in scores.items()
            if key != cand
        ),
    }
    for label, mask in [("up", z.r63 > 0), ("other", z.r63 <= 0)]:
        s[label] = g[mask].mean()
        s[label + "_n"] = mask.sum()
        s[label + "_effective"] = len(nonoverlap(z[mask]))
    if k in BINARY:
        s["calibrated"] = 0.5 <= slope <= 1.5 and abs(row["gap"]) <= 0.05
    if meta["setting"] == "core":
        masks = episodes(z, 20)[0] if k == "event" else None
        if masks:
            s["min_delete"] = min(g[~mask].mean() for mask in masks)
        boot = draws(g, masks)
        lo, hi = np.quantile(boot, [ALPHA / 2, 1 - ALPHA / 2])
        s.update(
            lower=lo,
            upper=hi,
            stat=g.mean() / boot.std(ddof=1),
            p=(1 + (np.abs(boot - g.mean()) >= abs(g.mean())).sum()) / 20000,
        )
    return s, metrics, forecasts.assign(**meta)


def ledger(results):
    rows = []
    for k, h in TRIALS:
        a = results[(results.kind == k) & (results.h == h)]
        core = a[a.setting == "core"].set_index("era")
        c = core.loc["confirmation"]
        checks = {
            "primary": h == 20,
            "support": core.supported.all(),
            "margin": core.worst_relative.min() >= 0.02,
            "inference": c.lower > 0 and c.p <= ALPHA,
            "calibration": k not in BINARY or core.calibrated.all(),
            "magnitude": k != "mean" or c.stat >= 3,
            "deletion": k != "event" or core.min_delete.min() > 0,
            "stress": a[~a.setting.isin(["core", "early"])].gain.min() > 0,
        }
        rows.append(
            {
                "kind": k,
                "h": h,
                "alpha": ALPHA,
                "p": c.p,
                **checks,
                "advance": all(checks.values()),
            }
        )
    table = pd.DataFrame(rows)
    table["holm"] = holm(table.p)
    return table


def run():
    summaries = []
    metrics = []
    private = []
    for meta, splits in panels():
        s, m, f = evaluate(meta, splits)
        summaries.append(s)
        metrics.extend(m)
        private.append(f)
    results = pd.DataFrame(summaries)
    audit = pd.read_csv(OUT / "support.csv")
    pd.testing.assert_frame_equal(
        results[audit.columns.drop("min_train")], audit.drop(columns="min_train")
    )
    pd.concat(private).to_pickle(PRIVATE / "predictions.pkl")
    results.to_csv(OUT / "contrasts.csv", index=False)
    pd.DataFrame(metrics).to_csv(OUT / "scores.csv", index=False)
    ledger(results).to_csv(OUT / "ledger.csv", index=False)


if __name__ == "__main__":
    run()
