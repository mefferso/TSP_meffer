"""Matched forecast evaluation. Real inputs and outputs remain private."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

import artifact
from phase2b.forecast import PENALTIES, YEARS, base, design, fit, loss, origins, panel
from phase2b.verify import (
    calibration,
    ci,
    discrimination,
    episodes,
    indices,
    reliability,
)
from phase2c.sources import (
    FEATURES,
    NEED,
    PRIVATE,
    V,
    align,
    calendars,
    clearance,
    read,
)
from validation import holm

SETTINGS = {"primary": (1, 1), "source": (2, 1), "delay": (1, 2)}
OUT = PRIVATE / "results"


def matched(a, x, family):
    """Use identical row masks for every model, anchored to the NAV clock."""
    nav = ["vol", "prior"]
    models = {"vol": ["vol"], "nav": nav, "external": nav + FEATURES[family]}
    if family == "D":
        models["level"] = nav + [V]
    full = a.join(x, on="origin", validate="one_to_one")
    full["reason"] = np.select(
        [
            full.prior.isna(),
            full[FEATURES[family]].isna().any(axis=1),
            full.year != full.maturity.dt.year,
        ],
        ["no_prior", "see_endpoints", "cross_year_training_only"],
        default="eligible",
    )
    data = full.dropna(subset=models["external"])
    results = []
    fits = []
    inner = {model: [] for model in models}
    unsupported = False
    for year in range(2008, 2022):
        first = full.loc[full.year == year, "t"].min()
        train = data[data.m + 5 < first]
        test = data[(data.year == year) & (data.maturity.dt.year == year)]
        meta = {
            "year": year,
            "boundary": first,
            "train_n": len(train),
            "eligible": len(test),
            "last_m": train.m.max(),
            "n_positive": train.y.sum(),
        }
        if test.empty or train.empty:
            fits.append(
                {**meta, "status": "empty_test" if test.empty else "empty_train"}
            )
            full.loc[(full.year == year) & (full.reason == "eligible"), "reason"] = (
                "empty_split"
            )
            continue
        assert train.m.max() + 5 < first <= test.t.min()
        y = train.y.to_numpy()
        out = test[
            [
                "origin",
                "available",
                "entry",
                "maturity",
                "prior_maturity",
                "e",
                "m",
                "hit",
                "y",
            ]
        ].copy()
        out["base"] = base(y)
        for name, cols in models.items():
            xtrain, xtest = design(train, test, cols)
            if year in YEARS:
                past = (
                    pd.concat(inner[name])
                    if inner[name]
                    else pd.DataFrame(columns=["m"])
                )
                valid = past[past.m + 5 < first]
                if len(valid):
                    means = valid[list(PENALTIES)].mean()
                    k = means.idxmin()
                    out[name], status = fit(xtrain, y, xtest, k)
                    fits.append(
                        {
                            **meta,
                            "stage": "outer",
                            "model": name,
                            "k": k,
                            "status": status,
                            "validation": len(valid),
                            "last_inner_m": valid.m.max(),
                            "loss": means[k],
                        }
                    )
                    unsupported |= status != "ok"
                else:
                    fits.append({**meta, "model": name, "status": "no_inner_history"})
            if year < 2021:
                block = test[["m"]].copy()
                for k in PENALTIES:
                    pred, status = fit(xtrain, y, xtest, k)
                    unsupported |= status != "ok"
                    block[k] = loss(test.y, pred)
                    fits.append(
                        {
                            **meta,
                            "stage": "inner",
                            "model": name,
                            "k": k,
                            "status": status,
                            "loss": block[k].mean(),
                        }
                    )
                inner[name].append(block)
        if year in YEARS:
            if set(models) <= set(out):
                results.append(out)
            else:
                full.loc[test.index, "reason"] = "no_inner_history"
    if not results:
        raise ValueError("no matched evaluation")
    f = pd.concat(results, ignore_index=True)
    if f.isna().any().any() or not (f.prior_maturity < f.origin).all():
        raise ValueError("unpaired or immature forecasts")
    return f, pd.DataFrame(fits), full[["origin", "year", "reason"]], not unsupported


def verify(f, family, complete, converged):
    ref = "level" if family == "D" else "nav"
    models = ["base", "vol", "nav", "external"] + (["level"] if family == "D" else [])
    y = f.y.to_numpy()
    q = f[models].clip(0.01, 0.99)
    ll = {k: loss(y, q[k]) for k in models}
    bs = (q.to_numpy() - y[:, None]) ** 2
    masks, quiet = episodes(f, 20)
    gain = ll[ref] - ll["external"]
    removals = pd.DataFrame(
        [
            {
                "episode": i + 1,
                "start": f.entry[mask & f.y.eq(1)].min(),
                "removed": mask.sum(),
                "positive": f.y[mask].sum(),
                "gain": gain[~mask].mean() if (~mask).any() else np.nan,
            }
            for i, mask in enumerate(masks)
        ]
    )
    rows = []
    bins = []
    for j, name in enumerate(models):
        prob = q[name].to_numpy()
        intercept, slope = calibration(y, prob)[0]
        rows.append(
            {
                "model": name,
                "reference": ref,
                "n": len(f),
                "observed": y.mean(),
                "mean": prob.mean(),
                "gap": prob.mean() - y.mean(),
                "intercept": intercept,
                "slope": slope,
                "brier": bs[:, j].mean(),
                "skill": 1 - bs[:, j].mean() / bs[:, models.index(ref)].mean(),
                "logloss": ll[name].mean(),
                "AP": discrimination(y, prob)[0],
            }
        )
        bins.extend([[name, *r] for r in reliability(y, prob)])
    score = pd.DataFrame(rows).set_index("model")
    subset = complete.set_index("origin").loc[f.origin]
    if not np.array_equal(subset.y, y):
        raise ValueError("reference target mismatch")
    summary = {
        "reference_loss": ll[ref].mean(),
        "reference": ref,
        "n": len(f),
        "events": sum(y),
        "episodes": len(masks),
        "quiet": quiet,
        "converged": converged,
        "min_delete": removals.gain.min()
        if len(removals) and removals.gain.notna().all()
        else np.nan,
        "gain": gain.mean(),
        "relative": gain.mean() / ll[ref].mean(),
        "skill": score.loc["external", "skill"],
        "gap": score.loc["external", "gap"],
        "gap_reduction": abs(score.loc[ref, "gap"]) - abs(score.loc["external", "gap"]),
        "whole_nav": loss(complete.y, complete.C).mean(),
        "whole_n": len(complete),
        "same_dates_nav": loss(subset.y, subset.C).mean(),
        "refit_nav": ll["nav"].mean(),
        "beat_controls": all(
            ll["external"].mean() < ll[n].mean() for n in ("base", "vol", "nav")
        ),
    }
    for size in (13, 26):
        if len(f) < size:
            summary.update({f"low{size}": np.nan, f"high{size}": np.nan, "p": 1.0})
            continue
        draws = indices(len(f), size)
        means = gain[draws].mean(1)
        summary[f"low{size}"], summary[f"high{size}"] = ci(means)
        bdiff = bs[:, models.index(ref)] - bs[:, models.index("external")]
        summary[f"bs_low{size}"], summary[f"bs_high{size}"] = ci(bdiff[draws].mean(1))
        if size == 13:
            summary["p"] = (1 + np.sum(means - gain.mean() >= gain.mean())) / 5001
    return (
        summary,
        score.reset_index(),
        pd.DataFrame(bins, columns=["model", "n", "mean", "rate"]),
        removals,
    )


def gates(summary):
    main = summary.query("setting=='primary'").set_index("family").copy()
    main["holm"] = holm(main.p.reindex(NEED, fill_value=1).values)[
        [list(NEED).index(n) for n in main.index]
    ]
    for name, row in main.iterrows():
        all_cases = summary[summary.family == name].set_index("setting")
        enough = row.episodes >= 20 and row.quiet >= 30 and all_cases.converged.all()
        passes = (
            row.relative >= 0.02
            and row.low13 > 0
            and row.holm <= 0.05
            and row.skill >= 0
            and abs(row.gap) <= 0.05
            and row.beat_controls
            and row.min_delete > 0
            and all_cases.loc[["source", "delay"], "gain"].min() > 0
        )
        if not enough:
            verdict = "inconclusive"
        elif passes and len(main) == 4:
            verdict = "strong" if row.low26 > 0 else "dependence sensitive"
        elif row.low13 <= 0 and row.high13 >= 0.02 * row.reference_loss:
            verdict = "inconclusive"
        else:
            verdict = "no advancement"
        main.loc[name, "decision"] = verdict
    return main.sort_values("relative", ascending=False).reset_index()


def run():
    families = []
    for family, names in NEED.items():
        try:
            for name in names:
                clearance(name)
        except PermissionError:
            continue
        families.append(family)
    if not families:
        raise PermissionError("no Phase 2C source rights cleared")
    for key in {s for family in families for s in NEED[family]}:
        clearance(key)
    cal = calendars()
    sources = {
        key: read(key, cal) for key in {n for family in families for n in NEED[family]}
    }
    source_meta = {n: json.loads((PRIVATE / f"{n}.json").read_text()) for n in sources}
    p = artifact.load()
    weekly = origins(p)
    phase2b = pd.read_csv(Path("phase2b/results/forecasts.csv"), parse_dates=["origin"])
    panels = {d: panel(p, delay=d) for d in (1, 2)}
    OUT.mkdir(parents=True, exist_ok=True)
    summaries = []
    outputs = {}
    for family in families:
        for setting, (lag, d) in SETTINGS.items():
            a = panels[d]
            x, receipts = align(p.index, a.t.to_numpy(), family, lag, cal, sources)
            f, fits, coverage, ok = matched(a, x, family)
            terminal = p.index[weekly[weekly + d + 20 >= len(p)]]
            coverage = pd.concat(
                [
                    coverage,
                    pd.DataFrame(
                        {
                            "origin": terminal,
                            "year": terminal.year,
                            "reason": "incomplete_terminal",
                        }
                    ),
                ],
                ignore_index=True,
            )
            for endpoint, names in [
                ("options", ["VIX", "VIX3M"] if family == "D" else ["VIX"]),
                ("credit", NEED["B"]),
                ("lag63", NEED["B"]),
            ]:
                if endpoint in receipts.endpoint.values:
                    receipts.loc[receipts.endpoint == endpoint, "source_ids"] = (
                        "|".join(names)
                    )
                    receipts.loc[receipts.endpoint == endpoint, "hashes"] = "|".join(
                        source_meta[name]["artifact"] for name in names
                    )
            ref = phase2b[phase2b.panel == ("delay" if d == 2 else "primary")]
            result, scores, bins, deletions = verify(f, family, ref, ok)
            summaries.append({"family": family, "setting": setting, **result})
            for title, frame in [
                ("endpoints", receipts),
                ("forecasts", f),
                ("fits", fits),
                ("coverage", coverage),
                ("scores", scores),
                ("bins", bins),
                ("deletions", deletions),
            ]:
                outputs.setdefault(title, []).append(
                    frame.assign(family=family, setting=setting)
                )
    for title, frames in outputs.items():
        pd.concat(frames).to_csv(OUT / f"{title}.csv", index=False)
    summary = pd.DataFrame(summaries)
    summary.to_csv(OUT / "contrasts.csv", index=False)
    gates(summary).to_csv(OUT / "ranked.csv", index=False)
    from phase2c.charts import render

    render(OUT)


if __name__ == "__main__":
    run()
