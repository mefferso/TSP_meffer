"""Run the frozen Phase 2B manifest. No external inputs."""

from pathlib import Path

import pandas as pd

import artifact
from phase2b.forecast import YEARS, origins, panel, quantiles, recovery, walk
from phase2b.verify import decision, episodes, nonoverlap, recovery_scores, score

OUT = Path("phase2b/results")


def table(rows, names):
    return pd.DataFrame(rows, columns=names.split())


def run():
    p = artifact.load()
    all_dates = p.index[origins(p)]
    forecasts = []
    ledger = []
    drops = []
    stats = []
    bins = []
    pairs = []
    counts = []
    influence = []
    tables = {}
    for name, h, d in [
        ("primary", 20, 1),
        ("delay", 20, 2),
        ("severe", 60, 1),
        ("favorable", 20, 1),
    ]:
        a = panel(p, h, d, name == "favorable")
        f = walk(a, name, ledger)
        forecasts.append(f.assign(panel=name))
        for year in YEARS:
            total = (all_dates.year == year).sum()
            complete = (a.year == year).sum()
            kept = (f.year == year).sum()
            drops.append([name, year, total, kept, complete - kept, total - complete])
        gains = score(f, name, stats, bins, pairs)
        groups, quiet = episodes(f, h)
        counts.append(
            [
                name,
                len(f),
                f.y.sum(),
                len(groups),
                quiet,
                max((f.y[mask].sum() for mask in groups), default=0),
            ]
        )
        for i, mask in enumerate(groups):
            adverse = f.loc[mask & f.y.eq(1)]
            influence.append(
                [
                    name,
                    i + 1,
                    p.index[adverse.e.min() + 1],
                    adverse.maturity.max(),
                    len(adverse),
                    mask.sum(),
                    gains[~mask].mean(),
                ]
            )
        if name == "severe":
            score(nonoverlap(f), "severe_disjoint", stats, bins, pairs)
        if name == "favorable":
            score(f[f.spread > 0], "continuation", stats, bins, pairs)
        if name == "primary":
            tables["quantiles"], tables["pinball"] = quantiles(a)
    tables["recovery"] = recovery(p)
    tables["rates"], tables["multiclass"] = recovery_scores(tables["recovery"])
    tables["forecasts"] = pd.concat(forecasts, ignore_index=True)
    tables["splits"] = table(drops, "panel year weekly kept crosses_year incomplete")
    tables["fits"] = table(
        ledger,
        "panel year model stage penalty n_train events last_maturity first_origin n_scored n_selection selection_loss status",
    )
    tables["scores"] = table(
        stats,
        "panel model n events prevalence mean_p logloss brier skill_A skill_C AP ROC intercept slope intercept_low intercept_high slope_low slope_high valid_draws",
    )
    tables["bins"] = table(bins, "panel model n mean_p rate")
    tables["paired"] = table(pairs, "panel weeks reference metric gain low high")
    tables["counts"] = table(counts, "panel n events episodes quiet largest")
    tables["episodes"] = table(
        influence, "panel id start end positives removed remaining_gain"
    )
    fits = tables["fits"]
    ok = fits.loc[fits.panel.isin(["primary", "delay"]), "status"].eq("ok").all()
    tables["decision"] = decision(
        tables["scores"], tables["paired"], tables["counts"], tables["episodes"], ok
    )
    OUT.mkdir(exist_ok=True, parents=True)
    for name, data in tables.items():
        data.to_csv(OUT / f"{name}.csv", index=False, float_format="%.12g")


if __name__ == "__main__":
    run()
