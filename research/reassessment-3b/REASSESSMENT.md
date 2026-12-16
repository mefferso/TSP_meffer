# Strategic Research Reassessment Following Phase 3B

**Author:** Captain Tornado (independent lane) · **Date:** December 16, 2026
**Basis:** Phase 3B locked results (`fe86195`, phase3b/RESULTS.md), Phase 3A (PR #10), Phase 2A/2B accepted findings. No new experiment, backtest, or quarantined access. Budget $0.
**Posture:** This is a reassessment, not a salvage operation. Phase 3B did not produce a marginal failure that better tuning might rescue; it produced a *sign reversal* on transfer. The recommendations below therefore prioritize directions that are structurally different from what failed, and they begin with what the failure teaches.

## 1. What Phase 3B actually established

- The Phase 3A descriptive pattern (French large-minus-small +0.57 pp after nonpositive momentum, both modern partitions) **did not transfer to actual C/S NAVs — it inverted.** The primary interaction estimate is **−20.42 bp** (95% interval −89.97 to +57.55), negative at the extra-delay clock (−15.35), negative in both disjoint constructions (−39.73, −13.61), and **negative under every leave-one-year-out and every leave-one-run-out deletion**. This is not "imprecisely estimated zero"; the point estimate is consistently on the wrong side of the hypothesis.
- The implementable version was worthless: the monthly tilt earned **+0.53 bp/yr** over 50/50 C/S against a +25 bp/yr floor, and **−6.62 bp/yr** at the extra-delay clock. Turnover was 690% of account value over the period to earn that nothing.
- Per the falsification criteria I published in the Phase 3A assessment ("if the conditional spread on real funds is ≤ 0, retire the direction"), **the momentum-conditioned C/S rotation family is retired, and the tilt strategy with it.** No re-specification of lookback, horizon, or momentum definition may resurrect it — that would be exactly the transform-shopping the program's ledger exists to prevent.

**The meta-lesson, stated once and applied everywhere below:** this program has now seen its two most promising *proxy-descriptive* patterns fail on contact with real funds or real confirmation (Phase 3A return forecasts; Phase 3B rotation). French size portfolios are not the S Fund (completion-index composition, no Russell reconstitution effects, different small-cap universe), and a conditional mean on a proxy is evidence about the *proxy*. Going forward: **no L2 transfer test is spent on a proxy effect unless the proxy effect is large relative to plausible proxy–fund basis differences** — as a working rule, a conditional effect under ~50 bp per 20 sessions on the proxy should be presumed untransferable until proven otherwise. The +0.57 pp (57 bp) pattern sat exactly at that margin, and the basis difference ate it and reversed it.

## 2. Ranked new directions

### D1 — SLOOS tightening gap as a *standalone* relative-performance hypothesis (highest priority)

**What died in 3B was the momentum interaction, not credit.** My Phase 3B design's H2 never required momentum: the mechanism is that loan officers tighten disproportionately on small firms, a supply shock to precisely the firms the S Fund holds. Momentum was Phase 3A's conditioner, imported from a descriptive cut — and it is now a falsified conditioner. Test the gap on its own.

- **Rationale:** differential bank-credit supply (small minus large/medium net tightening, `DRTSCIS − DRTSCILM`) → forward large-minus-small performance over the following 1–2 quarters. Published support for the channel: SLOOS tightening predicts real activity and credit spreads; the small-firm series exists precisely because the Fed expects differential effects.
- **Feasibility:** excellent, and improved since my design doc — the `research/phase3c-sloos-release-vintages` branch has already **reconstructed official SLOOS release vintages and the TSP posting clock through 2021**, solving the point-in-time problem properly (survey values joined by *release date*, not quarter label). Quarterly from 1990-04 (127 obs). $0.
- **Limitations:** quarterly frequency = slow evidence; ~31 years but only ~8–10 credit cycles; the TSP-era leg is development evidence (labelled, per program rules); question-wording drift across decades. Independent legs: French large/small from 1990 (hypothesis-grade partitions only — 1990–2002 confirmation is spent) and prospective accrual on the P1 registry.
- **Falsification:** gap coefficient ≤ 0 in the L1 test, *or* large-firm tightening level predicts as well as the gap (mechanism is then generic-cycle, not size-channel), *or* the sign flips between the two halves of the sample. Any one retires it.

### D2 — Replace the 20-session fixation: quarter- and half-year distributional endpoints

**Yes, the 20-session focus is unnecessarily limiting — it is a Phase 2B comparability artifact that outlived its purpose.** TSP decisions are monthly, quota-bound, and compounding is quarterly-to-annual; 20-session conditional means are the noisiest possible target (Phase 3B's headline interval spans 148 bp). The program keeps asking its weakest-powered question.

- **Proposal:** primary Class R endpoints at **63 and 126 sessions** — forward excess return distributions and favorable-exposure probabilities — with 20-session retained only as a secondary comparability endpoint. Add a wealth-shaped endpoint: probability that a tactical action leaves terminal wealth *ahead* over rolling 3-year windows (the quantity the architecture actually cares about), evaluated distributionally, not as a single backtest path.
- **Feasibility:** same data, new targets. **Limitation, stated before anyone runs anything:** disjoint-window counts collapse at 126 sessions (a 19-year TSP window holds ~38 independent half-years). Power must be computed on disjoint windows *first*; endpoints that cannot reach the preregistered power floor on 1926–2002 partitions are prospective-only by construction. That is a feature: it stops the program from spending samples on unanswerable questions.
- **Falsification:** an endpoint family whose achievable power is below floor on every available partition is *closed as unanswerable*, not repeatedly re-estimated.

### D3 — Panel data for power: industries and international markets, with honest dependence accounting

Single-series U.S. time series is the program's binding constraint (episodes, disjoint windows). Two free panel geometries exist, and both are legitimate **only** with dependence handled correctly:

- **Industry cross-section (French 49 industries, 1926+):** cross-sectional tests (Fama–MacBeth) of whether credit/funding state predicts *which* industries lag — financing-dependent industries (external-finance dependence, Rajan–Zingales style rankings from Compustat-era literature, approximated from French industry definitions) should underperform in tightening states. Power comes from 49 cross-sectional units per period; inference clustered by time (Driscoll–Kraay or two-way), never treating industry-months as independent.
- **International developed markets (French international portfolios; MSCI-country histories via French/AQR free sets):** different countries supply genuinely different regime draws (Japan post-1990, euro crisis) that U.S. history lacks. But global factors correlate them: **calendar time is the cluster**, and the effective sample grows by regime diversity, not by country count. Any proposal that reports "N = countries × months" as its sample size is rejected on sight.
- **Limitations:** industry/international results are mechanism evidence (claim type 2 at best) — neither maps to a TSP fund. Their job is to test whether the *credit mechanism* is real with power the U.S. size portfolios cannot provide, before any fund-level claim is entertained. **Falsification:** the financing-dependence gradient is absent or wrong-signed in both panels → the credit-channel mechanism itself is in doubt, which also weakens D1's prior and must be reported as such.

### D4 — Two published signals this program has not adequately considered

1. **Investor sentiment (Baker–Wurgler index, free from NYU Stern, 1965+).** The published finding is *specifically about the size spread*: when sentiment is high, small, speculative, hard-to-arbitrage stocks are overpriced and subsequently underperform — i.e., sentiment predicts large-minus-small with the opposite conditioning logic to everything tried so far (valuation/overpricing rather than financing stress). It is monthly, free, economically motivated, and aimed at exactly this program's C/S question. Caveats: the index is a revised composite (retrospective-grade), its post-2000s performance is debated in the literature, and it is one more single U.S. series — D2/D3 power discipline applies. *Falsification:* no incremental relation to forward size spreads over the momentum and credit conditioners in L1 partitions, or sign instability across halves.
2. **Strategic value conditioning (earnings yield / CAPE) — at the strategic horizon, not as a timer.** The strongest result in all of return forecasting is that valuation ratios predict *multi-year* average returns in-sample and weakly out-of-sample (Cochrane; Goyal–Welch's own nuance). This program has only ever asked timing questions. A different *decision* exists: strategic C/S/I weights reviewed annually against a valuation-conditioned expected-return ranking, changed rarely and slowly. It cannot be backtest-validated on the TSP era with any power (a handful of independent 5-year windows) — so its honest evaluation path is L1 long-history + prospective, and its claim type is *strategic prior*, not tactical signal. *Falsification:* valuation-conditioned rankings fail to order subsequent 5-year relative returns across L1 partitions (rank correlation ≤ 0).

Explicitly *not* recommended as new: volatility management (tested, Phase 2A — vol21 was the best of a losing family), cross-asset trend (tested, Phase 2A), dealer positioning/sentiment extremes (Phase 1 Tier 4, unchanged), machine-learning composites (episode counts forbid it — Phase 1 conclusion stands and Phase 3B reinforces it).

### D5 — Prospective registry, unchanged and now more important

Every historical partition this program owns is spent, semi-spent, or development-grade. The Phase 3A P1 proposal (frozen models, timestamped monthly ledger, 24-month first review, alpha spending) is no longer one option among several; it is the only source of genuinely independent evidence that will ever exist for the downside family and for D1/D4 as they mature. Starting it costs $0 and starting it late costs a year per year.

## 3. Retirements and demotions (consolidated)

- **Retired:** momentum-conditioned C/S rotation (all forms); the monthly C/S tilt strategy; H.15 slope augmentation (3A); 5-session endpoints (3A); return-level point forecasting (3A); recovery modelling on TSP-era counts (parked, 3A).
- **Demoted:** 20-session endpoints → secondary/comparability only. Proxy-descriptive patterns → inadmissible for L2 transfer unless large vs basis risk (§1 rule).
- **Retained:** downside E1 probability family (hypothesis; prospective path only); credit-spread inputs to the downside program (Phase 3A P4, discovery-grade); the core+sleeve architecture and IFT budget policy (untouched by these results — 3B's tilt failed on signal, not on execution: 168/168 orders filled, zero denied, at both clocks).

## 4. What I would do next, in order

1. **D1 preregistration** (SLOOS gap, standalone) using the phase3c-sloos vintage infrastructure — the only direction with mechanism, PIT-clean data, and an untested hypothesis.
2. **D5 registry activation** in parallel (it is infrastructure, not a study).
3. **D2 endpoint redesign** folded into both preregistrations (63/126-session primaries, power floors computed first).
4. **D3/D4 as L1 mechanism studies** — industry financing-dependence panel first (it cross-checks D1's mechanism with real power), Baker–Wurgler second, strategic value as a standing design note rather than a study.

The program's pattern across Phases 2A–3B is consistent and worth saying plainly in closing: *execution is solved, signals are not.* The simulator, the quota discipline, the vintage reconstruction, and the scoring machinery have all passed independent audit. What has not survived contact with untouched data is any specific predictive pattern. The correct response is not more patterns from the same wells — it is the few mechanism-first hypotheses above, tested at horizons and in panels where the data can actually convict or acquit them, plus a prospective record that starts accumulating now.
