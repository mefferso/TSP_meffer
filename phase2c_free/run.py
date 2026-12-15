"""Retrospective Federal Reserve Board commercial paper experiment."""

import re
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

import artifact
from phase2b.forecast import PENALTIES, YEARS, base, design, fit, loss, origins, panel
from phase2c.coverage import A2, AA, END, FIRST
from phase2c.run import verify
from validation import holm

ROOT = Path(__file__).parent
OUT = ROOT / "results"
BLOCK = pd.to_datetime((ROOT / "clock.txt").read_text().split())
CAL = pd.bdate_range(FIRST, "2021-12-31").difference(
    USFederalHolidayCalendar().holidays(FIRST, "2021-12-31")
)


def extract(path):
    legs = {A2: {}, AA: {}}
    key = None
    with ZipFile(path) as z, z.open("CP_data.xml") as src:
        for line in src:
            if b"<kf:Series " in line:
                name = re.search(rb'SERIES_NAME="([^"]+)"', line)
                key = name[1].decode() if name else None
            if key in legs and b"<frb:Obs " in line:
                day = re.search(rb'TIME_PERIOD="([^"]+)"', line)[1].decode()
                if FIRST <= day < END and b'OBS_STATUS="A"' in line:
                    v = float(re.search(rb'OBS_VALUE="([^"]+)"', line)[1])
                    if day in legs[key] or not np.isfinite(v):
                        raise ValueError(day)
                    legs[key][day] = v
    data = pd.DataFrame(legs).sort_index()
    data.index = pd.to_datetime(data.index)
    return data


def align(idx, t, spread, lag):
    receipts = []
    levels = []
    for offset in (0, 63):
        assert min(t) >= offset
        d = idx[t - offset]
        pos = CAL.searchsorted(d) - lag
        assert min(pos) >= 0
        obs = CAL[pos]
        release = CAL[pos + 1]
        assert (release < d).all()
        age = t - offset - idx.searchsorted(obs, side="right") + 1
        v = spread.reindex(obs).to_numpy()
        reason = np.select(
            [
                obs.isin(BLOCK)
                | release.isin(BLOCK)
                | ((obs >= "2016-02-05") & (obs <= "2016-02-22")),
                age > 5,
                ~np.isfinite(v),
            ],
            ["notice", "stale", "missing"],
            default="ok",
        )
        levels.append(np.where(reason == "ok", v, np.nan))
        receipts.append(
            pd.DataFrame(
                {
                    "origin": idx[t],
                    "offset": offset,
                    "cutoff": d,
                    "observation": obs,
                    "assumed_release": release,
                    "age": age,
                    "reason": reason,
                }
            )
        )
    return pd.DataFrame(
        {"cp": levels[0], "change": levels[0] - levels[1]}, index=idx[t]
    ), pd.concat(receipts)


# Phase 2C matched walk, specialized only in its model columns.
def matched(a, x):
    """Use identical row masks for every model, anchored to the NAV clock."""
    nav = ["vol", "prior"]
    models = {"vol": ["vol"], "nav": nav, "external": nav + ["cp", "change"]}
    full = a.join(x, on="origin", validate="one_to_one")
    full["reason"] = np.select(
        [
            full.prior.isna(),
            full[["cp", "change"]].isna().any(axis=1),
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


def run(path):
    data = extract(path)
    if (
        sha256(data.to_csv().encode()).hexdigest()
        != "47421b14ab82a7831b16640fe6c0f67c104ea63b7021661727919c0734fad0e1"
    ):
        raise ValueError("Development vintage changed")
    spread = data[A2] - data[AA]
    p = artifact.load()
    ref = pd.read_csv("phase2b/results/forecasts.csv", parse_dates=["origin"])
    panels = {d: panel(p, delay=d) for d in (1, 2)}
    rows = []
    tables = {}
    for setting, lag, d in [("primary", 2, 1), ("source", 3, 1), ("delay", 2, 2)]:
        a = panels[d]
        x, r = align(p.index, a.t.to_numpy(), spread, lag)
        f, fits, c, ok = matched(a, x)
        weekly = origins(p)
        terminal = p.index[weekly[weekly + d + 20 >= len(p)]]
        c = pd.concat(
            [
                c,
                pd.DataFrame(
                    {
                        "origin": terminal,
                        "year": terminal.year,
                        "reason": "incomplete_terminal",
                    }
                ),
            ]
        )
        s, scores, bins, deletions = verify(
            f, "CP", ref[ref.panel == ("primary" if d == 1 else "delay")], ok
        )
        rows.append(dict(setting=setting, **s))
        for name, table in {
            "forecasts": f,
            "fits": fits,
            "coverage": c,
            "endpoints": r,
            "scores": scores,
            "bins": bins,
            "deletions": deletions,
        }.items():
            tables.setdefault(name, []).append(table.assign(setting=setting))
    rows[0]["holm"] = holm([rows[0]["p"], 1])[0]
    tables["summary"] = [pd.DataFrame(rows)]
    OUT.mkdir(exist_ok=True)
    for name, parts in tables.items():
        pd.concat(parts).to_csv(OUT / (name + ".csv"), index=False)


if __name__ == "__main__":
    run(sys.argv[1])
