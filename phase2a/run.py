"""Walk-forward accounting and predeclared research gates."""

from pathlib import Path

import numpy as np
import pandas as pd

import artifact
from phase2a.paths import FAMILIES, TRIALS, paths
from study import metrics, require_development
from validation import holm

OUT = Path("phase2a/results")
ERAS = [(2008, 2009), (2010, 2019), (2020, 2021)]


def benchmark(n):
    return "equal" if n in FAMILIES["C"] else "C"


def summarize(log, p, start):
    require_development(log.index)
    i = log.index.searchsorted(pd.Timestamp(start, 1, 1))
    section = log.iloc[max(i - 1, 0) :].copy()
    section.iloc[
        0, section.columns.get_indexer(["return", "trades", "blocked", "denied"])
    ] = 0
    m = metrics(section)
    r = section["return"].iloc[1:]
    daily = p.pct_change(fill_method=None).loc[r.index]
    excess = r - daily.G

    def ratio(x):
        return np.sqrt(252) * excess.mean() / x if x > 1e-14 else np.nan

    below = p.C.shift(1) < p.C.cummax().shift(1)
    cost = (
        (daily.C - daily.G).clip(lower=0)
        * below.loc[r.index]
        * (1 - log.risk.shift().loc[r.index])
    )
    nav = (1 + section["return"]).cumprod()
    under = nav < nav.cummax()
    m.update(
        terminal=10000 * nav.iloc[-1],
        sharpe_G=ratio(excess.std()),
        sortino_G=ratio(np.sqrt(np.mean(excess.clip(upper=0) ** 2))),
        underwater=int(under.groupby((~under).cumsum()).sum().max()),
        transactions=int(section.trades.sum()),
        denied=int(section.denied.sum()),
        missed=cost.sum(),
        missed_after_denial=cost[log.denied.shift().loc[r.index].eq(1)].sum(),
    )
    return m


def bootstrap(logs, years, size=63, draws=5000):
    """Common paired draws. Sum contiguous blocks via prefix differences."""
    require_development(logs.index)
    n = len(logs)
    rng = np.random.default_rng(202615)
    starts = rng.integers(0, n - size + 1, (draws, int(np.ceil(n / size))))
    stops = starts + size
    stops[:, -1] -= (-n) % size
    out = {}
    for key in logs:
        cs = np.r_[0, logs[key].cumsum().to_numpy()]
        out[key] = np.expm1((cs[stops] - cs[starts]).sum(axis=1) / years)
    return pd.DataFrame(out)


def decide(row, name):
    checks = {
        "primary": row["edge"] >= 0.005,
        "alternative": row["secondary_edge"] >= 0.005,
        "rolling": row["rolling_median"] > 0,
        "regimes": row["eras_won"] >= 2,
    }
    for field in ("delay", "short", "long", "no_crisis", "no_best"):
        checks[field] = row[field] > 0
    if name.startswith("scale") or name == "combo":
        checks["ingredients"] = row["min_component_edge"] > 0
    failures = [k for k, v in checks.items() if not v]
    if not failures:
        return "advance", ""
    return ("risk_only" if row["dd_gain"] >= 0.1 else "reject"), "|".join(failures)


def evaluate(p, logs, include_combo=False):
    base = logs["base"]
    dates = p.index
    elapsed = dates.to_series().diff().dt.days / 365.2425
    returns = {
        k: pd.DataFrame({n: np.log1p(l["return"]) for n, l in group.items()}).loc[
            "2008":
        ]
        for k, group in logs.items()
    }
    r = returns["base"]
    years = elapsed.loc[r.index]

    def growth(frame, mask):
        return np.expm1(frame.loc[mask].sum() / years.loc[mask].sum())

    all_dates = r.index
    g = growth(r, all_dates)
    boot = bootstrap(r, years.sum())
    summaries = []
    for variant, group in logs.items():
        for name, l in group.items():
            for start in [2005, 2008] if variant == "base" else [2008]:
                m = summarize(l, p, start)
                b = benchmark(name)
                reference = group.get(b, base[b])
                m.update(
                    variant=variant,
                    name=name,
                    start=start,
                    primary=b,
                    edge=m["CAGR"] - summarize(reference, p, start)["CAGR"],
                )
                summaries.append(m)
    summary = pd.DataFrame(summaries)
    main = summary.query("start==2008 and variant=='base'").set_index("name")
    np.testing.assert_allclose(main.CAGR.loc[g.index], g, atol=1e-12)
    spans = []
    for kind, periods in [
        ("year", [(y, y) for y in range(2008, 2022)]),
        ("era", ERAS),
        ("rolling", [(y - 4, y) for y in range(2012, 2022)]),
    ]:
        for start, end in periods:
            span = growth(r, (r.index.year >= start) & (r.index.year <= end))
            for n, x in span.items():
                spans.append(
                    {
                        "kind": kind,
                        "start": start,
                        "end": end,
                        "name": n,
                        "CAGR": x,
                        "edge": x - span[benchmark(n)],
                    }
                )
    windows = pd.DataFrame(spans)
    rows = []
    pairs = []
    trials = TRIALS + (["combo"] if include_combo else [])
    for n in trials:
        primary = benchmark(n)
        secondary = "mixed" if primary == "equal" else "match_" + n
        components = {
            "scale21": ["grad", "vol21"],
            "scale63": ["grad", "vol63"],
            "combo": ["grad", "tiltMix"],
        }.get(n, [])
        for ref in dict.fromkeys(
            [
                primary,
                secondary,
                *components,
                "C",
                "mixed",
                "fixed60",
                "fixed80",
                "equal",
                "trend",
                "momentum",
                "GEM",
                "Faber",
                "vol63",
            ]
        ):
            gap = g[n] - g[ref]
            samples = boot[n] - boot[ref]
            low, high = np.quantile(samples, [0.025, 0.975])
            pairs.append(
                {"name": n, "reference": ref, "edge": gap, "low": low, "high": high}
            )
            if ref == primary:
                row = {
                    "name": n,
                    "family": next((k for k, v in FAMILIES.items() if n in v), "AC"),
                    "primary": ref,
                    "edge": gap,
                    "low": low,
                    "high": high,
                    "p": (1 + (samples - gap >= gap).sum()) / (len(samples) + 1),
                }
        best = (r[n] - r[primary]).groupby(r.index.year).sum().idxmax()
        w = windows[windows.name == n]
        row.update(
            secondary=secondary,
            secondary_edge=g[n] - g[secondary],
            best_year=best,
            min_component_edge=min([g[n] - g[c] for c in components], default=np.nan),
            dd_gain=main.loc[n, "drawdown"] - main.loc[primary, "drawdown"],
            rolling_median=w.loc[w.kind == "rolling", "edge"].median(),
            eras_won=int((w.loc[w.kind == "era", "edge"] > 0).sum()),
        )
        for label, mask in [
            ("no_crisis", r.index.year >= 2010),
            ("no_best", r.index.year != best),
        ]:
            sub = growth(r, mask)
            row[label] = sub[n] - sub[primary]
        for variant in ("delay", "short", "long"):
            sub = growth(returns[variant], all_dates)
            row[variant] = sub[n] - sub.get(primary, g[primary])
        row["decision"], row["failed"] = decide(row, n)
        rows.append(row)
    ledger = pd.DataFrame(rows)
    ledger["holm"] = holm([*ledger.p] + ([] if include_combo else [1]))[: len(rows)]
    return (
        ledger.sort_values("edge", ascending=False),
        summary,
        windows,
        pd.DataFrame(pairs),
    )


def finish(prices, logs, history):
    p = prices.loc["2005":]
    result = evaluate(p, logs)
    if {"grad", "tiltMix"} <= set(result[0].query("decision=='advance'").name):
        extra, matched = paths(prices, True)
        for key in extra:
            logs[key].update(extra[key])
        history.update(matched)
        result = evaluate(p, logs, True)
    else:
        ledger = result[0]
        ledger.loc[len(ledger)] = {
            "name": "combo",
            "decision": "skipped",
            "failed": "component_gate",
            "p": 1,
            "holm": 1,
        }
    OUT.mkdir(exist_ok=True, parents=True)
    for label, frame in zip(
        ("ledger", "performance", "windows", "pairs"), result, strict=True
    ):
        frame.to_csv(OUT / f"{label}.csv", index=False, float_format="%.10f")
    pd.DataFrame(history).to_csv(OUT / "training_targets.csv", index_label="year")
    from phase2a.charts import render

    render(*result[:3], OUT)


if __name__ == "__main__":
    prices = artifact.load()
    finish(prices, *paths(prices))
