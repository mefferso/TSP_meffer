# TSP_meffer

**[Phase 2C source review and research readiness](phase2c/REPORT.md)** · [Provider rights and alternatives](phase2c/RIGHTS.md)
**[Phase 2B probability study](phase2b/REPORT.md) · [Forecast protocol](phase2b/PROTOCOL.md)**

**[Phase 2A findings](phase2a/REPORT.md) · [Preregistered protocol](phase2a/PROTOCOL.md)**

Phase 1 passed acceptance and merged at 0bbc20d. Phase 2A passed acceptance at 1bc0a0f. Phase 2B is restricted to forecasts on the same development artifact. Read [the quarantine and access record](HOLDOUT.md) before using data. January 1, 2022 onward remains quarantined.

Phase 1 runs six descriptive baselines on published C, S, I and G share prices from a secondary archive. There is no strategy selection or evidence of a persistent timing advantage here.

## Reproduce

Use Python 3.12 on Linux or macOS in the repository root.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python artifact.py
python study.py
python -m unittest -v
git diff -- results.csv
```

Only artifact preparation needs raw.githubusercontent.com when the frozen cache is absent. Run it separately before research. For isolated execution copy development/CSIG.csv, experiment.json, results.csv, the Python files and the phase2a and phase2b directories into an empty working directory, preserving relative paths. The pinned source SHA-256 and normalized CSV digest in snapshot.json protect the reference run. Daily ledgers stay in cache/. Without the development file the reference and calendar tests skip. Acceptance requires zero skips. Review provider terms in [the data report](DATA.md) before optional broader collection.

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

[results.csv](results.csv) includes time-weighted CAGR using elapsed calendar years, peak-to-trough drawdown on compounded flow-free returns, daily Sharpe and Sortino annualized by √252 with zero hurdle, downside RMS across all days, CAGR divided by absolute drawdown, terminal wealth, fraction of intervals with equity exposure, mean equity weight, executed trades per year and blocked count. Undefined ratios are blank. Monthly contributions default to zero and enter after returns on the first observed close of each new month using the independent election field (default 100% G), before any scheduled trade. No separate tax or transaction drag is modeled.

Initial weights, election and all requested targets must sum to one in whole percentage increments. Holdings can drift. The simulator rejects fractional instructions. For intentional strategy rounding, rounded_percentages(w) returns integer percentages by largest remainder with CSIG tie priority. Divide by 100 before submission. All indicator lookbacks must be positive integers.

## Validation contract

[Phase 1.6 acceptance evidence](ACCEPTANCE.md) describes the restricted supervised interface and synthetic checks. Historical supervised experiments remain outside Phase 2A. The old validation.nested callback entry point rejects calls. validation.folds is a positional scheduling utility only and cannot establish label safety. Existing ablation, block bootstrap and Holm helpers remain separate statistical primitives.
