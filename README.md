# TSP_meffer

**Phase 4B was inconclusive.** The five-year JST R6 dividend-yield ranking improved concordance by 0.0023 over the own-country return benchmark. The 95% calendar-block interval was −0.1014 to +0.1064 across 14 nonoverlapping windows, spanning zero and the +0.05 practical floor. The study does not advance. [Results](phase4b/RESULTS.md) · [Registered protocol](phase4b/PROTOCOL.md) · [Data attribution and licensing](phase4b/DATA.md) · [Sealed trial receipt](phase4b/results/results.json)

**January 1, 2022 onward remains quarantined.** Historical TSP results through 2021 are development evidence. [Quarantine and access record](HOLDOUT.md)

## Research record

| Phase | Disposition | Evidence |
| --- | --- | --- |
| 1 and 1.5–1.6 | Descriptive baselines and completed implementation audits | Six C/S/I/G baselines established the historical comparisons. Independent audit and remediation tightened timing and data boundaries. [Baselines](results.csv) · [Acceptance evidence](ACCEPTANCE.md) |
| 2A | Failed advancement gates | No NAV timing, sizing or rotation challenger cleared the registered comparisons. Some reduced drawdowns. [Report](phase2a/REPORT.md) |
| 2B | Inconclusive | The augmented downside model scored worse, and 16 adverse episodes fell short of the 20 required for provisional inference. [Report](phase2b/REPORT.md) |
| 2C | Deferred and inconclusive | The original external-predictor trials were deferred after the source-rights audit. The separate free-source funding study was inconclusive at 16 of 20 required episodes. [Rights and protocol PR #8](https://github.com/mefferso/TSP_meffer/pull/8) · [Free-source study PR #9](https://github.com/mefferso/TSP_meffer/pull/9) |
| 2D | Data feasibility completed | Assessed extended proxy coverage, rights and timing ahead of Phase 3A. [Source audit](https://github.com/mefferso/TSP_meffer/blob/08cebd6038e8e383a164ee4a81caee9e9fca769b/research/phase-2d/REPORT.md) |
| 3A | Failed advancement gates | None of the 11 historical proxy comparisons advanced. The downside signal remained unresolved and the confirmation budget was exhausted. [Report](phase3a/README.md) |
| 3B | Failed advancement gates | The weekly C/S interaction was negative. The monthly tilt missed the CAGR hurdle, and its small relative gain reversed with one extra posting session. [Corrected report](phase3b/RESULTS.md) |
| 3B prospective registry | Deferred | No tested horizon through 40 years met the joint planning requirements for precision and passing probability. [Planning receipt](phase3b/REGISTRY_PLANNING.md) |
| 3C | Data preparation completed, forecasting deferred | Reconstructed SLOOS releases and checked TSP posting dates. A forecasting test would require a separate preregistration. [Release-vintage audit](https://github.com/mefferso/TSP_meffer/blob/f6eb50658c0027ab689a30933f01c85ad6d0b4cd/research/phase3c-sloos/README.md) |
| 4A | Deferred at design stage | Financing-dependence research awaits source and design decisions. [Design](https://github.com/mefferso/TSP_meffer/blob/5a37bda6d6afc1927581c50fd7acbb3aa2dde1e1/research/phase4a/DESIGN.md) |
| 4B | Inconclusive | The five-year interval spans the practical floor. Ten-year comparisons are descriptive, and R5 outcome sensitivity was unavailable. [Report](phase4b/RESULTS.md) |

## Reproduce the Phase 1 baseline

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
