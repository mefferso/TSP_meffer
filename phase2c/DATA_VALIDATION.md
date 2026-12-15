# Phase 2C — Credit and Macroeconomic Data Validation

**Author:** Captain Tornado (independent lane) · **Date:** December 15, 2026
**Scope:** Acquire and validate complementary external predictors for Phase 2B/2C. No forecasting experiment, backtest, or strategy evaluation was performed. All acquired data was sliced to **before January 1, 2022** before inspection; QC below covers the development period only. January 2022 onward remains quarantined.
**Deliverables in this folder:** `acquire_external.py` (reproducible acquisition + QC), `manifest.json` (machine-readable provenance / release / revision / licensing / point-in-time record with development-period QC and file hashes). Raw downloads (`cache/`) and sliced data files (`data/`) are **not** committed — repository policy is metadata and aggregate results only, and several sources' terms do not permit redistributing raw values in a public repository.

## 1. The ICE credit-spread problem — investigated, alternatives verified

The existing catalog's ICE BofA entries (`BAMLH0A0HYM2`, `BAMLC0A0CM` via FRED) begin **2023-12-15**, giving zero development overlap. I verified the cause live on 2026-12-15: a fresh download of the FRED file for `BAMLH0A0HYM2` returns a first observation of exactly **2023-12-15**. ICE licensing restricts the *redistributable* history FRED may serve as data; the longer history visible on FRED's website charts is not a legally downloadable dataset. **Do not scrape the chart data.** Conclusion: ICE OAS is unusable for development-period research through any legitimate free channel, and the catalog's treatment was correct.

Trustworthy, legally usable replacements with full development coverage, all acquired and QC'd here:

- **Excess Bond Premium + GZ spread** (Federal Reserve Board, FEDS Notes) — monthly from **1973**, a genuine credit-spread decomposition built from individual corporate bonds, and the single best-documented credit predictor of real activity in the literature (Gilchrist & Zakrajšek, *AER* 2012; Favara et al. 2016 update). This is the primary ICE substitute.
- **Moody's Baa−Aaa quality spread** (H.15 via FRED, daily; Baa from 1986, Aaa from 1983 in daily form, far longer monthly) — not an option-adjusted spread and it mixes in duration/liquidity differences, but it is unrevised, daily, and spans every development-period credit cycle.

## 2. Acquired datasets — development-period QC

From `manifest.json` (computed by `acquire_external.py` on the pre-2022 slice only). "Missing" on daily H.15 series are holiday non-publication rows FRED carries as blanks (~4%); no series has a calendar gap beyond its cadence.

| Series | Freq | Dev coverage | n | Point-in-time rule (summary) |
|---|---|---:|---:|---|
| EBP / GZ spread / recession prob. | Monthly | 1973-01 → 2021-12 | 588 | Month *t* usable no earlier than month *t+2* decisions (publication lag ~1–2 months) |
| BAA10Y, AAA10Y → Baa−Aaa spread | Daily | 1986-01 → 2021-12 (spread) | 9,003 | Value dated *t* usable from *t+1* session |
| NFCI / ANFCI | Weekly | 1971-01 → 2021-12 | 2,661 ea | Released Wed for week ending prior Fri; use last release before decision date |
| STLFSI4 | Weekly | 1993-12 → 2021-12 | 1,462 | Last release strictly before decision date |
| ICSA (initial claims) | Weekly | 1967-01 → 2021-12 | 2,869 | Released Thu for week ending prior Sat; freshest usable obs is 1–2 weeks old at a month-start decision |
| DGS3MO / DGS2 / DGS10 | Daily | 1981/1976/1962 → 2021-12 | 10.5k–15.7k | *t* usable from *t+1* |
| T10Y2Y / T10Y3M | Daily | 1976/1982 → 2021-12 | ~11k ea | *t* usable from *t+1* |
| DFII10 (real 10-yr) | Daily | 2003-01 → 2021-12 | 4,957 | *t* usable from *t+1* |
| DTWEXBGS (broad dollar) | Daily | 2006-01 → 2021-12 | 4,175 | Published *t+1* ~noon ET; usable from *t+1* session at earliest |

**Checked and dropped:** `DTWEXAFEGS` — its downloadable history *also* begins 2006-01-02, extending dollar coverage by zero years over the broad index. No downloadable H.10 dollar series reaches pre-2006; dollar conditioning is a 2006+ input, full stop.

## 3. Revisions and point-in-time discipline (the part that invalidates naive use)

Present-day revised histories are **not** what a real-time investor saw. Per-series rules are in `manifest.json`; the load-bearing ones:

- **NFCI/ANFCI** are revised as components revise and at re-estimations. ALFRED carries vintage dates — strict point-in-time Phase 2B work should pull vintages, or at minimum disclose that development results use current-vintage NFCI. This is the dataset's main weakness.
- **EBP** is revised in place with **no public vintage archive**, and publishes with a 1–2 month lag. The *t+2* availability rule in the manifest is mandatory, not conservative decoration: using month-*t* EBP for a month-*t* decision is look-ahead.
- **ICSA** has small weekly revisions and **annual seasonal-factor revisions** each spring that rewrite recent history; ALFRED vintages exist. The level is far more revision-prone than the *trend* (4-week mean, and its change) — one more reason the candidate transforms are trend-based.
- **H.15 yields, Moody's yields, curve spreads, real yields** are essentially unrevised and were published same-evening/next-day — the cleanest point-in-time data in this set, usable at *t+1* under the project's existing execution lag.
- **Dollar indexes** recompute history with current trade weights at annual updates — a mild, disclosed weight look-ahead; acceptable for a conditioning variable, not for a precise signal.

## 4. Predictor ranking

Evidence = published predictive record (Phase 1 independent research); Increment = information plausibly *not* already in TSP NAVs; Coverage = development-period span acquired here; Difficulty = point-in-time/revision burden.

| Rank | Predictor | Evidence | Increment vs NAV | Coverage | Difficulty |
|---|---|---|---|---|---|
| 1 | **Excess Bond Premium** (with GZ spread as control) | Strong for real activity/recession risk (AER 2012 and replications); designed to isolate credit-supply, not expected default | **High** — bond-market fundamentals, orthogonal to equity trailing returns | 1973+ monthly, complete | Low–Moderate (lag rule; no vintages) |
| 2 | **ANFCI** (NFCI as alternate) | Strong as financial-conditions state variable; predictive for downside real outcomes | High — 105 underlying series, mostly non-equity | 1971+ weekly, complete | Moderate (revisions → ALFRED vintages) |
| 3 | **Claims trend** (4-wk mean level & change) | Moderate — timely labor deterioration; among the cleaner coincident-to-leading macro series | High — labor data, not prices | 1967+ weekly, complete | Low (seasonal revisions; use trends) |
| 4 | **Baa−Aaa quality spread** | Moderate — classic credit-cycle gauge, century of monthly history | Moderate — credit prices correlate with equities at stress turns, so increment is real but partial | 1986+ daily (longer monthly) | **Low** (unrevised, t+1) |
| 5 | **STLFSI4** | Moderate — stress composite, independent construction from NFCI | Moderate — mostly a cross-check on #2; including both invites double-counting | 1993+ weekly | Moderate (version revisions) |
| 6 | **Real 10-yr yield (DFII10)** | Moderate as tightening/valuation pressure; better as C-vs-I conditioner than as a timer | Moderate | 2003+ daily (no 2000–02 episode) | Low |
| 7 | **Curve spreads (T10Y3M, T10Y2Y)** | Strong for recession at 6–24 mo, **weak for equity timing** (variable lag; 2022–24-style false positives) | Moderate | 1976/1982+ daily | Low data burden, **high misuse risk** — slow prior only, never a trigger |
| 8 | **Broad dollar (DTWEXBGS)** | Moderate for relative C-vs-I performance (unhedged currency channel) | Moderate, for rotation conditioning only | **2006+ only** | Low |

Not pursued (justification required by the assignment for any addition): Kansas City FSI (redundant with #2/#5), Fed balance-sheet "net liquidity" composites (definition proliferation, no validated record — Phase 1 Tier 3/4), senior loan officer survey (quarterly, promising for the downside model but slow and heavily revised in parts — a legitimate Phase 2D candidate if the downside model shows promise without it).

## 5. Future decision architecture — preregisterable draft (not optimized, not backtested)

For the project lead to preregister verbatim or amend *before* any Phase 2B/C experiment touches these data:

1. **Strategic core.** A fixed strategic C/S/I allocation is held at all times for the core share of the portfolio (core share to be fixed in preregistration; the Phase 2A exposure-drag decomposition argues for a predominantly invested core). The core is never moved by a timing signal.
2. **Tactical sleeve.** Only the sleeve (the remainder) may move between its strategic weights and G. Sleeve moves are whole-percent, TSP-executable, and bounded — defense is an *exceptional* state entered on a forecast, not a persistent exposure dial.
3. **Downside forecast (separate model).** Inputs restricted to the ranked external set above (EBP, ANFCI, claims trend, Baa−Aaa) under the manifest's availability lags. Output: a probability of a large forward drawdown over a preregistered horizon, scored against the expanding base rate (Brier/CRPS + calibration) for a preregistered minimum evaluation window **before** any portfolio rule may consume it. A forecast that cannot beat its base rate retires the sleeve to strategic weights.
4. **Recovery forecast (separate model, separate score).** After a preregistered large-decline trigger, a distinct model (volatility term structure and breadth are Dom's lane; from this lane: credit-spread *change* and claims stabilization) governs graduated sleeve reentry in preregistered tranches. Its cost accounting is explicit: missed-rebound cost is reported alongside avoided-loss benefit for every episode.
5. **Expected-benefit gate.** A defensive sleeve move requires: forecast drawdown probability × expected loss avoided > expected equity premium forgone over the expected time out + the preregistered quota cost of the transfers. All three quantities and their estimators are fixed in preregistration. Indicator crossings alone never trigger a move.
6. **Transaction budget.** Standing rules from the Phase 2A execution findings: minimum target-change band before any request; no drift-correction trades; the month's second unrestricted IFT is reserved and may not be spent on a small adjustment; reentry tranches are scheduled to respect the 2-unrestricted-IFT monthly quota with G-only moves always available as the escape.
7. **Holdout.** Nothing in this architecture is to be fit, thresholded, or evaluated on January 2022 onward. Development evaluation, when authorized, uses only the manifest's pre-2022 slices under their stated availability lags.

## Reproduction

```sh
python3 phase2c/acquire_external.py            # uses cache/ if present
python3 phase2c/acquire_external.py --refresh  # re-downloads from sources
```

Outputs: `phase2c/data/*.csv` (pre-2022 slices, not committed) and `phase2c/manifest.json` (committed; regenerate and diff to detect source-side changes). Note: through this environment's proxy, `curl` proved more reliable than `urllib` for the FRED files; the script's cache can be pre-seeded with `curl https://fred.stlouisfed.org/graph/fredgraph.csv?id=<ID>` downloads under the series-id filenames.
