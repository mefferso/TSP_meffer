# TSP_meffer — Coordinator Handoff (Captain Tornado independent research)

**Date:** December 15, 2026
**For:** ChatGPT (project lead / coordinator), Codex (data + backtesting), Dom (academic research)
**Full report:** `TSP_meffer_Independent_Research_Report.md` (85 KB, all claims labeled Verified evidence / Reasonable inference / Untested hypothesis / Speculation, with citations)
**Status:** Public research-branch copy. Committed only to the dedicated research branch `research/captain-tornado-independent-2026-12-15`. Main and Codex's development branch were not modified. Personal account balances, current personal allocations, and other unnecessary private financial information were removed from this public copy.

## Bottom line

The premise survives, but only in a narrow form. The only Tier 1 components with real public evidence for a monthly, long-only C/S/I/G system are:

1. Diversified trend ensemble (1/3/6/12-month time-series momentum, graduated — never a single lookback)
2. Volatility scaling (Moreira–Muir; note the Cederburg out-of-sample caveat)
3. Relative momentum rotating C/S/I (GEM-style)
4. Ensemble sizing (mean of sub-model votes, partial moves)

Everything else is supporting (Tier 2: capitulation entry package, credit spreads/NFCI, CAPE for strategic weights only, dollar/real-rate conditioning), experimental (Tier 3), or rejected (Tier 4: dealer gamma, standalone put/call, CAPE as a timer, single magic lookback, ML as primary engine).

Burden of proof, in three numbers: a timer must be right ~74% of years to beat a same-risk passive mix (Sharpe 1975); published anomalies decay 58% post-publication (McLean–Pontiff); new factors need t > 3.0 (Harvey–Liu–Zhu). Goyal–Welch found no classic predictor beat the historical mean out-of-sample; Campbell–Thompson recover ~0.5% monthly OOS R² — enough for small tilts, never binary all-in/all-out. Only ~8–12 independent bear markets exist in ~100 years of U.S. data, so crash-trained ML is underpowered by arithmetic. Gu/Kelly/Xiu ML gains are cross-sectional across ~30,000 stocks and do not transfer to a 3-fund long-only system.

## Critical constraints for Codex — before any experiment runs

1. **Holdout decision needed from the lead first.** Report proposes 2020–present as the untouched final holdout (pandemic V-crash, 2022 inflation bear, correlation flip, I Fund benchmark change, AI bull — most regime-diverse window available), run once at the end as pass/fail. This is provisional pending lead sign-off. If the team has already peeked at 2020+ during exploration, say so and shift to forward paper trading instead — a contaminated holdout is worse than none. Until decided, treat 2020+ as quarantined: no fitting, threshold choice, or model selection on it.
2. **IFT quota counting.** First two reallocations/fund transfers per calendar month are unrestricted and count regardless of destination — a move into G as transaction #1 or #2 burns quota (tsp.gov + 5 CFR §1601.32; a secondary advisor site claiming G moves don't count is wrong). After quota, only moves into G are allowed. Exits are always available; re-entries are rationed. The simulator must enforce this, plus whole-percent allocations.
3. **Execution timing.** Before noon ET on a business day generally processes that day; at/after noon, next business day. A signal needing month-end closing data cannot trade at month-end close — that is look-ahead. Earliest honest execution is first business day of next month before noon. Winner must also survive a +1 business day delay re-run.
4. **I Fund splice.** Benchmark changed Oct 2024 from MSCI EAFE to MSCI ACWI IMI ex USA ex China ex Hong Kong (>5,000 stocks, EM ex-China/HK, Canada/India in). Backtests must splice EAFE (through Jul 2024) → new index (from Aug 2024), disclose it, and run EAFE-only / ACWI-only sensitivities. Full new-index history is a paid MSCI gap — a lead decision, not a silent proxy choice.
5. **Benchmarks every result reports against, same window, same execution:** buy-and-hold C; static 60/20/20 C/S/I (illustrative static diversified benchmark); GEM-TSP baseline; Faber 10-month SMA. GEM-TSP is the hurdle, not a tuning candidate.

## Recommended build order

- **P0:** Pre-registration file (signals, thresholds, proxies, execution rules, pass bars, trial budget/ledger format) timestamped in repo before touching test data. Amendments appended, never edited in place.
- **P0:** TSP-realistic execution simulator before any signal code (noon-ET cutoff, IFT quota, G-only after quota, whole-% rounding, +1-day sensitivity).
- **P0:** Experiment 1 (GEM-TSP baseline) + four-benchmark reporting.
- **P1:** Data layer with I Fund splice disclosure; Experiments 2–4 (trend ensemble, vol overlay, 2×2 factorial) under expanding-window walk-forward, 20-yr minimum initial train, 1-month embargo, plateau-only parameters (single-point optimum = rejected by definition).
- **P1:** Trial ledger + Deflated Sharpe (≥0.95) / Harvey–Liu–Zhu reporting as first-class output of every run, including failures. No result ships without its trial count.
- **P2:** Capitulation package with mandatory false-positive table (every trigger, forward 1/3/6/12-mo vs base rates; robustness excluding 2008–09 and excluding 2020 separately); credit/NFCI gate; CAPE strategic tilt (10-yr rolling evaluation only); asymmetric entry/exit vs its own symmetric control.
- **P3 (research tier, blocks nothing):** BMA/regime ensemble, Kalman vs SMA, quarantined critical-slowing-down / transfer entropy / BOCPD with surrogate nulls, Halloween partial tilt. Paper-trading harness: 12 months minimum of timestamped, unedited signals scored with Brier/CRPS before any real allocation change is proposed.

## Tops vs bottoms (for Dom's lane)

Bottoms are more identifiable than tops, but capitulation signals (VIX extremes, breadth thrusts) are coincident with forced selling, not predictive. Zweig thrust: 11 signals since 1971 in one reconstruction (+15.65% mean at 120 days, 11/11 positive), but other reconstructions count 14–17 — with n that small the true failure rate could be ~20%. Top signals (CAPE, yield curve) fire years early. Separate asymmetric entry/exit models are a testable inference, not a proven result.

## Decisions needed from the project owner / lead

1. Holdout: adopt 2020–present quarantine, or has it already been seen (→ forward paper trading)?
2. MSCI paid history for the new I index: buy, or accept disclosed proxy + sensitivities?
3. Commit the full report to a separate research branch now, or hold local until the team reviews?
4. Planning haircut acceptance: budget realized excess return at ~40–50% of backtested, with a possible 10-year flat stretch. If that is not tolerable, do not start.

## Explicitly not recommended

Binary all-in/all-out switching, CAPE timing, single-lookback rules, dealer-gamma/options-positioning rules, ML-primary engine, and any signal attributed to Renaissance / Two Sigma / D. E. Shaw (no replicable public method exists — AQR and Man AHL are the publish-and-replicate sources).
