# TSP_meffer

**Review hold.** Read [the quarantine and access record](HOLDOUT.md) before using data. January 1, 2022 onward is restricted to acquisition and structural QC. No Phase 2 work or merge pending independent review.
Phase 1 runs six descriptive baselines on published C, S, I and G share prices from a secondary archive. There is no strategy selection or evidence of a persistent timing advantage here.

## Reproduce

Use Python 3.12 on Linux or macOS in the repository root.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python study.py
python -m unittest -v
git diff -- results.csv
```

The first run needs access to raw.githubusercontent.com. The pinned source SHA-256 and normalized CSV digest in snapshot.json protect the reference run. Daily ledgers stay in cache/. Without that snapshot the reference test skips. Review provider terms in [the data report](DATA.md) before optional broader collection.

```sh
python acquire.py
python acquire.py --refresh
```

The first command reuses local files and retries missing series. The second requests Yahoo updates with 30 calendar days of overlap and downloads complete snapshots for revision-prone or static sources. A failed overlap check retains existing data. Archive the cache and rebuild separately to investigate changes. Changes outside the overlap require periodic full rebuilds. The pinned TSP series never advances automatically. TSP_live is an independent probe. Review any replacement, update the pin and both hashes and rerun tests before adopting it.

Each acquisition rewrites catalog.json and quality.json. Join by id. Inspect error rows even on a successful process exit. The request and raw hash describe the last response, which may be incremental. The normalized hash covers the full saved series. Only metadata and aggregate results belong in Git.

## Experiment

Edit experiment.json in a separate working copy to keep the reference comparison meaningful. The default development sample runs from January 3, 2005 through December 31, 2021 with earlier observations for warmup. Starting balances are already in place at the first close. Signals use that close or earlier. Orders execute after the old portfolio earns the following session's return. Increase delay for slower publication or processing. See [execution evidence and limitations](DATA.md).

| Strategy | CAGR | Worst drawdown | Final value from $10,000 |
|---|---:|---:|---:|
| C | 10.69% | −55.22% | $56,165 |
| S | 10.85% | −57.43% | $57,546 |
| I | 5.69% | −60.89% | $25,595 |
| 60/20/20 | 9.81% | −56.59% | $49,063 |
| 200-session average | 9.13% | −19.31% | $44,108 |
| 12-month momentum | 8.74% | −33.83% | $41,548 |

The mixed strategy targets 60/20/20/0 in C/S/I/G order on the first observed session of each subsequent month. Both timing strategies start in G. Trend requests C whenever C exceeds its trailing 200-session mean, otherwise G, evaluated daily. Momentum checks positive trailing 252-session C return at inception and on each month's first observation, otherwise holding G. Unchanged targets incur no trade. Rejected orders expire. Trend generated 29 blocked attempts including retries.

[results.csv](results.csv) includes time-weighted CAGR using elapsed calendar years, peak-to-trough drawdown on compounded flow-free returns, daily Sharpe and Sortino annualized by √252 with zero hurdle, downside RMS across all days, CAGR divided by absolute drawdown, terminal wealth, fraction of intervals with equity exposure, mean equity weight, executed trades per year and blocked count. Undefined ratios are blank. Monthly contributions default to zero and enter after returns on the first observed close of each new month using the initial election, before any scheduled trade. No separate tax or transaction drag is modeled.

## Validation contract

Reserve January 2022 onward. Acquisition and integrity checks include those dates. The experiment slices them away before features, and simulation and fold construction reject them. This is a code guard, not access control. Never fit on the raw archive or inspect holdout performance during development.

Use validation.folds(index, train=756, valid=126, test=63, horizon=21, embargo=5, rolling=False) on ordered development sessions. Windows expand unless rolling is enabled. Each boundary skips the label horizon plus an extra embargo in sessions. Tail labels must mature within development. Use the maximum forward horizon including execution. For nested search pass matching horizon conventions to nested(frame, grid, score, inner, outer). The callback fits transformations and models from its training argument alone and returns a higher-is-better score. Inner validation selects parameters within outer training. Outer validation is diagnostic and the final outer fit combines training and validation before scoring the outer test. Do not tune on outer scores.

Use ablations on predictors alone, blocks on synchronized rows for paired moving-block bootstrap draws, and holm on the full predeclared family of p-values. Fix the seed, universe, block length, score and trial family before running. These helpers cannot detect precomputed leaky labels or external state inside a callback.
