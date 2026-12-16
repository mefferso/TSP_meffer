# Phase 3B — Credit and Liquidity Research: Predictors of Large- vs Small-Cap Relative Performance

**Author:** Captain Tornado (independent lane) · **Date:** December 16, 2026
**Scope:** Source verification and hypothesis design only. **No forecasting experiment, backtest, or threshold optimization was conducted.** Budget $0. January 2022 onward quarantined; all coverage statements are development-era. Licensing and integrity sign-off remains Dom's lane — every source below is **provisional** until he clears it, per the Phase 2D rule.
**Motivation:** Phase 3A's most promising descriptive finding — large-minus-small 20-session returns of +0.57 pp after nonpositive 63-session momentum in *both* modern partitions, reversing sign after positive momentum — has an obvious candidate mechanism it could not test, because Phase 3A's models were price-only: **financing stress**. Small firms are bank- and credit-market-dependent; when credit tightens, their cost of capital rises first and most. This phase identifies the smallest set of free, long-history credit/liquidity indicators capable of testing that mechanism, and the simple TSP allocation rules the tests would eventually serve.

## 1. Verified indicator inventory

Coverage below was **verified live on 2026-12-16** against the FRED downloadable files (first observation shown); timing/revision facts are the publishers' conventions. "PIT class" follows the Phase 2C taxonomy.

| Indicator | Source / series | Verified coverage | Publication timing | Revisions / PIT class |
|---|---|---|---|---|
| **Baa−Aaa quality spread** (monthly) | Moody's seasoned corporate yields, H.15 via FRED (`BAA` − `AAA`, monthly) | **1919-01 →** (1,295 monthly obs through 2021) | H.15 monthly release, early in the following month | Essentially unrevised. **Genuine PIT** at a one-month availability lag. The century-scale credit series |
| Baa−Aaa spread (daily) | Same, daily (`BAA10Y` − `AAA10Y`) | 1986-01 → (Phase 2C: 9,003 obs) | H.15 daily, after the noon ET cutoff on the date | Unrevised; usable t+1. Genuine PIT |
| **CP−bill funding spread** | Fed commercial paper statistics via FRED: nonfinancial CP 3M (`DCPN3M`) or financial CP 3M (`DCPF3M`), minus 3M T-bill (`DTB3`/`DGS3MO`) | **1997-01-02 →** (daily) | H.15 daily CP release, next business day | Essentially unrevised; genuine PIT at t+1. **Pre-1997 gap:** H.15 published prime CP rates in earlier decades, but the continuous FRED daily CP files start 1997 — any pre-1997 extension must come from Dom-validated archival H.15 series, never from splicing the modern file backward |
| **SLOOS net tightening** | Federal Reserve Senior Loan Officer Opinion Survey via FRED: C&I loans to large/medium firms (`DRTSCILM`) and to **small firms** (`DRTSCIS`) | **1990-04 →** (quarterly, 127 obs through 2021) | Survey published ~2 weeks after quarter's survey window (early Feb/May/Aug/Nov for the preceding quarter's standards) | Responses are not revised (survey microdata fixed at publication); question wording/coverage changed over decades — a *definition-drift* caveat, not a revision problem. Genuine PIT at the publication lag. The small-firm series is the single most on-mechanism series in this inventory |
| TED spread | FRED `TEDRATE` (3M LIBOR − 3M bill) | 1986-01-02 → | Daily | Unrevised as published, but **demoted to sensitivity-only**: LIBOR was manipulated in the pre-2012 era and ceased in 2023, so the series is a dead benchmark whose development-era values embed a known integrity scandal. The CP−bill spread measures nearly the same funding stress with a cleaner provenance |
| Excess Bond Premium | Fed FEDS Notes | 1973-01 → monthly | 1–2 month lag | **Retrospective proxy only** (no vintages; Phase 2C Tier C). Usable in L1-grade mechanism discussion, never as a PIT input |

Deliberately excluded: ICE OAS (licensing truncation, Phase 2C), NFCI/ANFCI as *levels* for this question (they are composites that already contain equity prices — using them to "explain" an equity relative-performance pattern invites circularity; ANFCI-vintage remains available for the downside program under Phase 2C Tier B rules), bank credit aggregates (heavily revised, slow), and any paid credit index.

## 2. The smallest defensible predictor set

Three predictors. Each measures a *different* leg of the financing mechanism, each was observable contemporaneously, and together they span 1919 / 1990 / 1997 starts so the hypothesis can be tested on the longest partition each leg supports:

1. **`CREDIT_SPREAD`** — Baa−Aaa, monthly level and 3-month change. *Leg: price of credit risk.* Longest history; the Fama–French (1989) default-spread state variable.
2. **`SLOOS_SMALL`** — SLOOS net % tightening standards on C&I loans to small firms (with `DRTSCILM` as the control that makes the test *differential*: the hypothesis is about the small-minus-large tightening gap, `DRTSCIS − DRTSCILM`, as much as the level). *Leg: quantity/supply of bank credit, reported by lenders.* Quarterly from 1990.
3. **`FUNDING_SPREAD`** — CP−bill spread (nonfinancial CP 3M − bill 3M), monthly mean of daily values. *Leg: money-market funding stress.* From 1997 in the modern file; the acute-stress leg (2008 is its defining episode).

That is the set. Adding a fourth price-of-credit series (EBP, TED, HY proxies) adds correlation, not information; the protocol should say so to forestall predictor shopping.

## 3. Hypotheses (economically motivated, falsifiable, untested)

Endpoint convention for all: forward 20-session (and secondarily 60-session) **large-minus-small** total-return difference — in L1, French size portfolios; in any later L2 transfer, C-minus-S on actual TSP NAVs. Conditioning variable: sign of trailing 63-session market momentum, exactly as in Phase 3A's descriptive cut.

- **H1 (credit amplifies the momentum-size pattern).** The Phase 3A pattern — large outperforms small after nonpositive momentum — is *stronger* when `CREDIT_SPREAD` is high or widening, and attenuates or vanishes when credit is calm. Mechanism: nonpositive momentum coincides with tightening financial conditions; small firms' financing dependence converts market stress into relative earnings/cash-flow stress. *Falsification:* in a preregistered test, the interaction (nonpositive momentum × high/widening spread) is ≤ 0 or the pattern is equally strong in calm-credit states.
- **H2 (bank supply is the differential channel).** The SLOOS tightening *gap* (small minus large/medium) predicts large-minus-small outperformance over the following quarter, controlling for the market's own momentum sign. Mechanism: loan officers tighten on small firms disproportionately in downturns; that is a supply shock to exactly the firms the S Fund holds. *Falsification:* the gap's coefficient is ≤ 0, or the level of large-firm tightening predicts as well as the gap (which would make it a generic cycle variable, not the size channel).
- **H3 (funding stress is the acute form).** Extreme `FUNDING_SPREAD` widenings mark short windows in which small-cap relative performance is sharply negative and in which the Phase 3A momentum conditioning is redundant (funding stress subsumes it). Mechanism: CP-market freezes (2008 archetype) cut small firms' working capital immediately. *Falsification:* in funding-stress windows, small-minus-large is not worse than in matched nonpositive-momentum windows without funding stress. (Episode count warning: genuine CP freezes are rare — this hypothesis may remain descriptive for years, and the protocol must pre-commit to that possibility rather than lowering the "extreme" bar after the fact.)
- **H4 (null-discipline hypothesis).** Once credit state (H1) is conditioned on, raw momentum sign adds *nothing further* to large/small relative performance. This is the Occam test that protects the program from keeping two correlated conditioners when one mechanism explains both. *Falsification:* the momentum interaction survives with economically meaningful magnitude after credit conditioning.

## 4. Simple allocation rules these hypotheses would eventually serve

Rule *forms* only — every bracketed quantity is a preregistration blank, not a fitted value. All rules operate on the tactical sleeve of the Phase 2C architecture, are whole-percent, monthly-decision, and respect the standing IFT budget policy (minimum change band, no drift trades, reserve IFT).

- **R1 — Credit-conditioned C/S tilt (the primary candidate).** At each monthly decision: if momentum is nonpositive **and** the credit state is stressed (per the frozen H1 definition), shift the sleeve's equity allocation from S toward C by [tilt %]; if either condition is absent, hold the strategic C/S mix. One condition pair, one tilt size, symmetric entry/exit. This rule *never leaves equities* — its worst case is a bounded relative-return cost, per the Phase 3A rotate-don't-exit conclusion.
- **R2 — Funding-stress override.** If `FUNDING_SPREAD` crosses its frozen extreme threshold, apply the maximum C-tilt regardless of momentum, until the spread normalizes for [k] consecutive monthly readings. (Exists to express H3; expected to fire rarely — if it fires often, the threshold definition, not the market, is wrong, and that is a reportable result.)
- **R3 — Do-nothing control.** Strategic C/S mix, rebalanced only on the standing schedule. Every evaluation of R1/R2 is against R3 *and* against an exposure-matched static mix, per program convention. A tilt rule that cannot beat doing nothing after IFT costs is retired, not tuned.

Explicitly not proposed: any rule that exits equities to G on credit signals alone (credit spreads are slow, persistent state variables — as exit triggers they reproduce Phase 2A's persistent-exposure failure with a new input), and any daily-frequency variant (the predictors are monthly/quarterly state variables; pretending otherwise manufactures trades).

## 5. Evaluation path (for the lead's preregistration, in order)

1. **L1 mechanism test** of H1/H4 on French partitions not yet used for these predictors, with the Phase 2D inference rules (block bootstrap ≥ label horizon, effective N, episode clustering where relevant). H2 joins when the quarterly SLOOS clock is aligned (survey publication dates, not quarter labels). H3 descriptive until episode counts say otherwise.
2. **One L2 transfer test** of whichever of H1/H2 survives, on actual C/S NAVs (2003–2021, development-era transfer validation, labelled as such), feeding rule form R1 only.
3. **Prospective accrual** under the Phase 3A P1 registry design — credit predictors are slow-moving, so their prospective evidence accrues on the same monthly ledger at zero marginal cost.

Stop rules mirror the program's: two partition failures retire a hypothesis; a hypothesis whose mechanism test (H2's gap-vs-level contrast, H4) fails is retired even if its headline pattern "works," because a pattern without its mechanism is a pattern that will die without warning.
