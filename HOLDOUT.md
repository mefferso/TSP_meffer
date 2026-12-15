# Holdout quarantine and Phase 1 access record

**January 1, 2022 onward is quarantined indefinitely.** Keep these dates out of strategy scoring, fitting, predictor selection, threshold tuning and exploratory performance comparisons. No Phase 2 experiments or merge of PR #1 pending independent review. Review completion does not itself unlock the holdout.

Acquisition and structural QC may run on the full archive. Limit reporting to provenance, schemas, dates, calendar coverage, integrity checks and missingness. Do not display prices, returns, return extrema, rankings, charts or performance from quarantined observations. Do not construct forward labels on the combined archive and then slice it.

## Retrospective record through commit 2a9ec43

This record covers this implementation session and its saved artifacts. It cannot attest to other researchers' work, unlogged access or outside knowledge.

| Period | Access and purpose |
|---|---|
| 2003-06-02 through 2026-12-09 | Downloaded, hashed, parsed and validated the full mirrored TSP file. Inspected initial and final rows (June 2–3, 2003 and December 8–9, 2026), gaps including May 26–June 1, 2022, and **full-sample daily percentage-change minima and maxima for C, S, I and G** for anomaly detection. No dates were returned with those extrema. This was return-derived exposure. |
| 2003-06-02 through the last observation before 2005-01-03 | Pre-sample daily C history for trailing 200-session average and 252-session momentum warmup. No portfolio scoring in this interval. |
| 2005-01-03 through 2021-12-31 inclusive | Six prespecified baseline simulations, metrics and reproducibility checks. All six saved ledgers have 4,248 rows each and these endpoints. No empirical model fitting, predictor search or threshold optimization. |
| 2022-01-01 onward | No strategy scores, fitted models, threshold searches, predictor selection or exploratory strategy comparisons in this work. Raw and aggregate exposure described here means the period cannot be called fully unseen. |
| 1990-01-01 through 2026-12-15, differing by series | Downloaded or parsed auxiliary data for source feasibility, schemas, coverage and quality only. The [frozen per-series ledger](https://github.com/mefferso/TSP_meffer/blob/2a9ec432bd433e5d011c7345a28becdc792722a8/quality.json) records exact first and last nonempty dates and hashes for 89 successes including 70 reaching 2022 or later. Six failures have no usable observations. Includes annual UNRATE vintages as of December 31 in 2004–2021 and Cboe totals for 2006-11-01 through 2019-10-04. No auxiliary input entered a strategy. |
| Source probes outside or alongside the ledger | Some upstream CSV responses precede the 1990 storage filter. An ALFRED 2019-12-31 vintage preview showed 1948 and early 1949 observations. Other previews included January 2008 Treasury quotes, September 13 and 20, 2022 gold positioning, and January 2, 1990 and December 11 and 14, 2026 S&P total-return index levels. Exploratory HTTP probes were not exhaustively logged. Exact bounds of every transient response are unavailable. |
| 2007, 2008, 2024, 2025 and 2026 records | Reviewed federal rules and FRTIB material for transaction restrictions and benchmark history. November 2024 minutes included incidental fund performance commentary. No performance comparison was based on it. |

The full-archive extrema cannot be attributed to a subperiod from the output. They and the incidental raw previews present potential human information exposure even though no evidence indicates strategy use. Do not recompute them to investigate. Independent reviewers should assess this record and obtain separate access disclosures from Dom and Muse before making claims about blinding.

## Enforcement and verification

The follow-up audit inspected ledger dates and counts, repository state, source code and metadata. It reran only the fixed development regression and synthetic tests. Synthetic dates crossing January 1, 2022 test rejection without real observations. The acquisition test uses fabricated fixtures only.

The runner filters before feature construction. A configuration can move the cutoff earlier only. Simulation, metrics, features, folds, nested validation, ablation and bootstrap require ordered unique development dates. Pass a dated Series or DataFrame to blocks. Holm operates on already computed p-values and cannot establish their provenance. Raw caches remain readable for QC. These checks cannot police arbitrary external scripts, relabeled data, precomputed labels, callback state or prior human exposure. Retain this record and append any new exposures before review.

## Phase 1.6 append-only disclosure

Classification remains **previously unscored, not completely unseen**. January 1, 2022 onward remains indefinitely quarantined. The audit reports were read for remediation. Muse’s prior-literature disclosure included published aggregate outcomes overlapping the quarantine. See [Muse §6](https://github.com/mefferso/TSP_meffer/blob/fb893624e76780b64d1cd4690677810d92ad1215/research/captain-tornado-phase15/PHASE_1_5_AUDIT_REPORT.md) and [Dom §3](https://github.com/mefferso/TSP_meffer/blob/9d6a9f662217ec8f2190e553b6de74eaaacce416/research/phase-1.5/audit.md). Neither disclosure establishes full blinding.

The frozen archive through December 9, 2026 was processed for hashing, date filtering, counts and calendar comparison only beyond the cutoff. Reruns covered the original 2005–2021 baselines with development warmup from June 2003, and historical reconciliation through 2021 only. All supervised outcomes, fits, scores and boundary mutations in Phase 1.6 used synthetic fixtures exclusively. No historical Phase 2 work. The full archive is excluded from the isolated research directory. The older callback interface is disabled.

## Phase 2A authorization and access

Following independent acceptance and the merge of PR #1, the owner authorized a limited historical NAV study. The preceding no-Phase-2 instructions record earlier gates. The indefinite January 1, 2022 quarantine continues unchanged. Phase 2A read the verified development file only for historical calculations, with June 2003 warmup, 2005–07 initial training and 2008–21 walk-forward reporting. The full 2005–21 period is also reported descriptively. The prior reports and Phase 1 results were known. No historical holdout observations, external feeds or supervised forecasts entered the experiments. The approved data end was checked before calculation. No Phase 2B experiment is authorized by this entry.

## Phase 2B forecast verification

The owner authorized a limited forecast study after the Phase 2A merge. Protocol f67cc6d and scoring code 33d28d7 preceded historical evaluation. Only the accepted development file was supplied to the isolated historical run. C and G from June 2003 through December 2021 supplied warmup, trailing features and outcomes. Fits used weekly origins from 2005, inner scoring from 2008 and outer evaluation in 2012–2021. The period was previously studied. No historical data from January 2022 onward were accessed for this study, no outside predictors entered, and no forecasts were translated into transactions. Prior disclosures and indefinite quarantine remain in force.

## Phase 2C source investigation

Registered external inputs were not downloaded, fitted or scored. Calendar feasibility used development dates and published Phase 2B counts. Separate source discovery reviewed legal notices, product documentation and public release metadata, including current release pages that incidentally contained later rate information. The Board CP archive, academic equity uncertainty files and OFR aggregate file can include post-cutoff records. QC filtered dates before availability statistics and counted only pre-2022 observations. No alternate features, returns or forecast comparisons were computed. No source files entered the research workspace or Git. The quarantine remains indefinite.
