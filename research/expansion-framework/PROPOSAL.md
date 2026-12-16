# Expanded Quantitative Research Framework — Proposal

**Author:** Captain Tornado (independent lane) · **Date:** December 16, 2026
**Basis:** Strategic Reassessment following Phase 3B (`research/reassessment-3b/`). Design and source verification only — no predictive experiment, portfolio optimization, or quarantined access. All historical TSP evidence through 2021 remains development evidence; the 2022+ quarantine is untouched. Budget $0.
**Structure:** §1 dataset catalog (verified free sources, with point-in-time status) · §2 dependence doctrine · §3 the strategic/tactical separation · §4–6 exactly three prioritized experiments · §7 governance.

## 1. Dataset catalog (all free; eligibility and PIT status stated per source)

| Source | Contents used | Coverage | PIT / revision status |
|---|---|---|---|
| French Data Library — 49 industry portfolios | Monthly industry returns | Jul 1926+ | Retrospective reconstruction (library rebuilds history at updates); research-grade, archive each download |
| French — country portfolios (B/M, E/P, C/P, D/P sorts) + Major Markets index | Country index returns and country-level valuation sorts; raw data MSCI 1975–2006, Bloomberg 2007+ | 1975+ (country portfolios); Developed factors Jul 1990+; regional factors (Europe, Japan, APAC ex JP, North America) 1990+ | Retrospective; EAFE-weighted; USD and local-currency variants exist — currency basis must be frozen in preregistration |
| Rajan–Zingales (1998) external-finance dependence | Published industry dependence ranks (Compustat, 1980s US listed firms) | Static ranking | Not a time series — no revision issue; mapping to French 49 industries is approximate (~36 of 49 mappable) and must be published with the preregistration |
| Moody's Baa−Aaa (FRED, monthly) | Credit state for pre-1990 and long-history legs | Jan 1919+ | Small revisions possible; monthly means of daily yields |
| SLOOS vintages (program's own reconstruction, `research/phase3c-sloos`) | Small-minus-large tightening gap, release-date joined | 1990+ | **Genuinely point-in-time** — the program's cleanest predictor artifact |
| Baker–Wurgler sentiment index (Wurgler, NYU Stern) | Monthly sentiment level, raw and orthogonalized | Jul 1965+ | **Retrospective-grade, with a structural caveat:** the index is released roughly annually as a single vintage file, and *each vintage re-estimates the whole history* (principal-component loadings, standardization, macro orthogonalization are re-run), so past values change between vintages. No official per-month release dates exist. Treatment mandated in §5. |
| Shiller online data | US CAPE, earnings, dividends, long rates | 1871+ (CAPE usable 1881+) | Retrospective (earnings revised); standard for strategic work |
| StarCapital country valuation research | Country CAPE / P/B / dividend yield, ~40 countries | Varies by country, mostly 1979–2001 starts | Free research publication, methodology public; **provisional** pending Dom's licensing/integrity validation; secondary source only |
| AQR data library (registration, free) | QMJ (1957+), BAB (1930s+), country factor returns (~1990+) | As stated | Retrospective; cross-check source for X1/X3 robustness, not a primary input |

Excluded on $0 budget: CRSP/Compustat direct, MSCI licensed history, ICE index data (licensing truncation verified in Phase 2C), BIS credit statistics beyond headline series.

## 2. Dependence doctrine (applies to every experiment below)

1. **Calendar time is the primary cluster.** Industry-months and country-months are never counted as independent observations. Cross-sectional breadth buys *identification of a gradient*, not thousands of samples.
2. Inference: Fama–MacBeth with Newey–West on the coefficient series, or Driscoll–Kraay standard errors for panels; block bootstrap with block ≥ label horizon; effective-N (disjoint windows and an estimated cross-correlation adjustment) reported beside every nominal N.
3. Overlapping horizons are handled by construction (non-overlapping origins as primary; overlapping as sensitivity with HAC at ≥ horizon lags).
4. **Independent economic regimes are the real currency.** The usable record contains roughly: pre-war/Depression, postwar regulated era, 1970s inflation, Volcker disinflation, Great Moderation, dot-com, GFC, euro crisis, COVID-era (development only). Any claim that effectively rests on one regime is labelled as such.
5. Revision discipline: every download archived with date and hash (the French library and the BW file both rewrite history); SLOOS uses the program's vintage reconstruction; any predictor that cannot be made point-in-time is capped at retrospective claim grade regardless of statistical strength.

## 3. Strategic allocation research ≠ tactical timing (kept separate throughout)

| | Tactical timing | Strategic allocation |
|---|---|---|
| Decision | Temporary exposure shifts (weeks–quarters) | Baseline C/S/I weights, reviewed annually |
| Evidence needed | Point-in-time, executable, survives IFT quota and posting delay | Long-horizon rank-ordering; retrospective data acceptable with disclosure |
| Failure cost | Missed rallies, quota stranding (Phase 2A's lesson) | Slow drift from an appropriate baseline |
| This framework | **Nothing new proposed.** The tactical well is dry and the surviving downside hypothesis lives on the prospective registry. | Experiment X3 only. Its outputs, if any, are *priors for an annual human decision*, never rules that trade. |

Conflating these two evidence standards is how weak long-horizon relations get sold as timing signals. This framework forbids promoting an X3 result into a tactical rule without a separate, point-in-time, quota-aware evaluation — which X3's data cannot support and does not claim.

## 4. Experiment X1 (Priority 1) — Financing dependence × credit state: an industry and international mechanism panel

- **Question.** When credit tightens, do external-finance-dependent industries (and countries) underperform self-financing ones — the cross-sectional fingerprint of the credit-supply channel that D1/SLOOS hypothesizes at fund level?
- **Mechanism.** Rajan–Zingales: industries technologically dependent on external finance suffer disproportionately when intermediation contracts. This is a *cross-sectional* prediction (a gradient across industries at a point in time), which is precisely what gives it power a single size-spread series lacks.
- **Design skeleton.** Monthly Fama–MacBeth: industry return (excess of market) on dependence rank × credit state (Baa−Aaa level/change primary, 1919+; SLOOS gap as the post-1990 secondary state, release-joined). International leg: French country portfolios (1975+) with dependence proxied at country level (bank-dependence of the market — cruder; labelled exploratory) and the same global credit state. Benchmarks: (a) unconditional dependence premium, (b) credit-state *level* effect common to all industries (the falsifier — a common effect is a cycle factor, not the channel), (c) size and value factor controls.
- **Partitions.** Discovery 1926–72; evaluation 1973–2002 labelled **semi-spent** (seen in Phase 3A stress/confirmation work — stricter gates, full disclosure); prospective accrual thereafter. No TSP data involved at any point.
- **Falsification.** Gradient ≤ 0 in evaluation; or the common level effect absorbs the interaction; or the gradient is concentrated in a single regime (report which). Any of these damages the credit-channel prior *including D1's* — a cross-experiment consequence the preregistration must state in advance.
- **Why materially different.** Every prior failure was a *univariate time-series timing* claim on one spread. X1 is a cross-sectional mechanism test with ~49 units per period, a theory-signed gradient, and no fund, timing, or trading claim whatsoever. It can be *wrong informatively* — its failure would retire a mechanism, not just a parameter set.

## 5. Experiment X2 (Priority 2) — Baker–Wurgler sentiment and the speculative spread, at quarterly horizons

- **Question.** Does high sentiment predict subsequent underperformance of small/speculative segments relative to large/defensive ones over the following 3–12 months — the overpricing channel, which is a *different mechanism* from X1's financing channel and from everything in Phases 2–3?
- **Data & PIT treatment (the hard part, faced directly).** BW index, Jul 1965+. Because each annual vintage re-estimates history and no release dates are published, the experiment (a) imposes a conservative availability lag — a month's value is usable no earlier than **June 30 of the following year** (later than every observed release pattern, which cluster in the spring of the following year); (b) archives every vintage downloaded from now on, so future evaluations can use true vintages; (c) labels all historical results **retrospective-grade** regardless of outcome. A sensitivity leg rebuilds a crude sentiment proxy from point-in-time-clean components (e.g., closed-end fund discount is *not* clean; turnover and IPO volume are closer) — if the effect exists only in the revised composite, it is reported as such.
- **Design skeleton.** Non-overlapping quarterly origins; endpoints = forward 3/6/12-month large-minus-small (French size portfolios) and speculative-minus-defensive industry spreads (industry groupings per Baker–Wurgler 2006 characteristics, frozen in preregistration). Benchmarks: climatology; the (retired) momentum conditioner — included as a *control* to prove X2 is not the retired family in disguise; credit state (horse race against X1's channel). Monotonicity across sentiment terciles required, not just a top-minus-bottom contrast.
- **Falsification.** No monotone tercile relation at any primary horizon; or the effect is entirely contained in nonpositive-momentum states (→ it was the retired interaction; retire X2); or the PIT-clean component proxy shows nothing while the revised composite does (→ revision artifact; retire).
- **Why materially different.** Behavioral overpricing vs. credit supply; a published predictor aimed *specifically* at the size/speculation spread; quarterly-to-annual horizons instead of 20 sessions; and its principal risk (revision) is of a kind this program has not yet had to engineer around — the vintage-archiving protocol is itself a deliverable.

## 6. Experiment X3 (Priority 3) — Strategic valuation ranking across developed countries (multi-year endpoints)

- **Question.** Do country valuation ratios rank-order subsequent **3- and 5-year** returns across developed markets well enough to inform *strategic* C-vs-I baseline weights? (US leg: Shiller CAPE/earnings yield; cross-country legs: E/P and D/P from French country portfolio sorts, 1975+; StarCapital country CAPE as secondary, pending validation.)
- **Design skeleton.** Annual origins; cross-country Spearman rank correlation between valuation rank and subsequent multi-year USD excess return vs. the developed basket; top/bottom-tercile spread as the economic-magnitude companion. Benchmarks: equal-weight developed basket; US-only baseline; valuation-naïve regional weights. Inference clustered by year (all countries share the global cycle — §2 doctrine), effective independent bets reported.
- **Honest power statement (computed before any run, part of the design).** ~20–24 developed countries × ~45 annual origins, but 5-year overlap and cross-country correlation reduce the effective independent evidence to roughly **8–12 regime-bets**. The experiment can therefore only detect *large* rank effects (ρ ≳ 0.35). A smaller true effect yields "inconclusive" — which is an acceptable, pre-committed outcome, not a failure to be rescued by specification search. Continuation is prospective (annual additions to the registry).
- **Falsification.** Rank correlation ≤ 0 on the evaluation partition, or tercile spread of the wrong sign in both 3- and 5-year endpoints. A positive result licenses exactly one thing: a documented strategic prior for Michael's annual allocation review. It licenses no rule, no timing, no quota interaction (§3).
- **Why materially different.** Different *decision class* (strategic weights, annual human review), different horizon (years), different geometry (cross-country ranking vs. single-series timing), and a pre-committed inconclusive zone. Nothing in Phases 1–3B asked a question of this type.

## 7. Governance

- One trial ledger per experiment, ≤ 8 specifications each, frozen before data contact beyond the catalog checks already done; Holm within experiment; the program-level alpha ledger records all three as one family of *new* hypotheses (none inherits credibility from retired families).
- All three designs route their prospective legs through the P1 registry (frozen definitions, timestamped annual/quarterly entries) — X1's SLOOS leg quarterly, X2 annually on vintage arrival, X3 annually.
- Dom's lane: licensing/integrity validation of StarCapital and the French country-portfolio construction; independent replication of X1's Fama–MacBeth inference. Codex's lane: panel data assembly under the program's existing availability discipline. Captain Tornado's lane: this design, the BW vintage protocol, and adversarial acceptance of each result.
- Sequencing: X1 first (cheapest, most informative — its verdict moves D1's prior either way), X2 second (vintage protocol should start archiving immediately even before preregistration, since vintages are annual and unrecoverable once superseded), X3 third (design now, evaluation when the panel assembly exists).

**Closing note.** The three experiments share one property the failed program lacked: each can return a verdict — positive, negative, or honestly inconclusive — that the team will *believe*, because the identification (cross-sectional gradient, revision-controlled behavioral index, cross-country rank at regime scale) does not depend on squeezing one U.S. time series harder. That, and not any particular predictor, is the expansion.
