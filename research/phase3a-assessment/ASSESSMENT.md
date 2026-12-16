# Phase 3A — Independent Economic Assessment and Research Direction

**Reviewer:** Captain Tornado (independent lane) · **Date:** December 16, 2026
**Reviewed:** PR #10, commit `01e0232be371cbce5d08e57f42a12c8f332e8cf5`. Dom's statistical/implementation acceptance is a separate assignment and is not duplicated here.
**Evidence discipline:** Throughout, statements are labelled **[descriptive]** (observed in this study's data, untested or unreplicated), **[hypothesis]** (plausible, economically motivated, not established), or **[established]** (replicated under this program's gates or in the prior accepted phases). Phase 3A itself advanced nothing: the 11-comparison confirmation round is closed and **no confirmation alpha remains on 1990–2002 — for anyone, including new predictors.** Nothing below reinterprets that sample as fresh evidence.

## 1. Is the downside forecasting skill economically meaningful?

**Verdict: a genuine [hypothesis] worth exactly one thing — independent evidence. Not yet a basis for any allocation rule.**

What Phase 3A actually found **[descriptive]**: on the E1 target (≥5% decline within 20 sessions), the joint model's confirmation Brier score was 0.13546 vs 0.14864 climatology and 0.14102 for the volatility-only control — a +3.94% relative gain over the *strong* control — with average precision 0.351 against 0.178 prevalence (roughly 2× ranking lift). The gain survived entry-delay, input-lag, and legacy-edition stresses in both modern partitions, and was concentrated after flat/negative 63-session momentum (+0.01587 Brier gain) versus almost nothing after positive momentum (+0.00056).

Why it does not clear the bar **[established, from the study's own gates]**: discovery gain was only +1.05% (gate: ≥2% in both partitions); deleting the worst discovery episode *reversed* the gain; Holm p = .772; every paired interval includes zero. And the calibration is era-inconsistent in the dangerous direction: calibration slope 0.785 in discovery but **1.516 in confirmation**, with the highest forecast quintile substantially underestimating realized risk and a −2.78 pp mean gap. A model that under-forecasts risk precisely in its top bucket would, if used naively for sleeve sizing, under-hedge exactly when hedging matters.

The economically useful reading: the *ranking* signal (AP ≈ 2× prevalence) is the part with plausible value, and it fits the Phase 2C architecture — an **exceptional** defensive trigger that acts only in the extreme forecast tail does not need well-calibrated mid-range probabilities; it needs the tail ordering to be right and a conservative (risk-inflated) threshold to compensate for the known underestimation. But "fits the architecture" is a design observation, not evidence. **Falsification path:** the frozen joint E1 model, preregistered once, on independent evidence only (Proposal P1/P3 below). If its Brier gain over the volatility control is ≤ 0 or its top-quintile realized frequency again exceeds the forecast by more than the preregistered tolerance, the family retires.

## 2. Momentum and large- vs small-cap relative performance — a credible C/S rotation direction?

**Verdict: the most promising *new* direction in Phase 3A — as a [hypothesis], currently supported only by [descriptive] evidence.**

The finding: average large-minus-small 20-session returns after nonpositive 63-session momentum were **+0.57 pp in discovery and +0.57 pp in confirmation** (identical point estimates), versus −0.22 and −0.09 after positive momentum, with the early stress panel in the same direction. Three things make this more than noise-hunting: (i) the sign pattern is *symmetric and theory-shaped* — the spread flips with momentum sign rather than merely shrinking; (ii) it replicated across two independent partitions and a third descriptive panel without being a gated comparison (nobody optimized toward it; it was a preregistered secondary cut, Hi/Lo size portfolios, no claim made by Codex); (iii) there is a mechanism **[hypothesis]**: small caps carry financing and liquidity exposure — when the market's trend is flat-to-negative, credit tightening and risk aversion hit small firms first and hardest, while large caps behave defensively; after positive momentum, risk appetite and beta dominate and small caps lead. This is the well-documented tendency of the "size" effect to be substantially a quality/liquidity effect in disguise.

Limitations, plainly: no test was run and no interval reported; French size portfolios are **not** the S Fund (completion index: Russell 2000 / Wilshire 4500 lineage) and the C Fund is the S&P 500, not the French large portfolio; +0.57 pp per 20 sessions is a *conditional mean difference*, not a strategy return — its value depends on how often the condition holds (~a third of the time), on transfer costs in IFT budget, and on whether the effect survives on actual C/S NAVs. **Falsification:** a single preregistered transfer test on actual C/S NAVs in L2 (Proposal P2). If the conditional spread on real funds is ≤ 0 or less than half the proxy magnitude, retire the direction.

## 3. Stay invested and rotate, versus repeatedly exit?

**Verdict: [established] as the program's best-supported architectural conclusion — from Phase 2A, reinforced by Phase 3A.**

Phase 2A's decomposition is the strongest internal evidence this program owns: timing signals beat their exposure-matched controls (+0.5 to +1.9 pp/yr) but lost to buy-and-hold because *being out* cost more than the timing added, and denied reentries after quota exhaustion were a measured, concentrated cost. Phase 3A adds a supporting fact: the return-forecast family (the exit-friendly "expected return is low, step aside" logic) **failed to replicate at every horizon**, while the two things that showed any life — downside *ranking* and the size-rotation pattern — are both expressible **without leaving equities**.

The economic asymmetry: a wrong equity-to-equity rotation costs the *relative* return difference between two equity funds (bounded, historically a few pp/yr); a wrong exit costs the *full* equity premium over the recovery window and may be irreversible within the month under the G-only-after-quota rule. Rotation also spends the same IFT as an exit — the quota cost is not lower — but the *error* cost is an order of magnitude smaller, and there is no reentry problem because there is no exit. Recommended hierarchy for any future tactical expression: **(1) C/S/I relative tilts first; (2) sleeve-to-G only on extreme, tail-ranked downside signals; (3) full exits never as a routine instrument.**

## 4. Incremental predictors from free data — what is legitimate?

Ranked by (economic motivation × plausible increment over current inputs × free-data feasibility). All are **[hypothesis]** until tested on unspent samples; licensing status is Dom's lane and several remain provisional from Phase 2C.

| Priority | Predictor family | Rationale / increment | Free source & caveat |
|---|---|---|---|
| 1 | **Credit spreads, long history** (Moody's Baa−Aaa, monthly 1919+; EBP as labelled proxy) | Credit is the financing-constraint channel behind both the downside result and the size result; Phase 3A's models were price-only, so credit is the largest genuinely *new* information block | FRED/H.15 (public domain for Board series); Moody's redistribution limits — Dom to clear. EBP: no vintages, proxy label mandatory (Phase 2C) |
| 2 | **Industry leadership / dispersion** (French 49 industries: share of industries above own trend; leader-minus-laggard spread) | A breadth *proxy* with real construction discipline; leadership rotation is the sector expression of the same slow-adjustment mechanism as the size finding | French library, academic use, no redistribution; retrospective revised data — L1-grade evidence only |
| 3 | **Liquidity / funding spreads** (commercial-paper–bill spreads, bill-rate dislocations) | Funding stress precedes equity stress in the mechanism literature; Codex's Phase 2C free-data work already evaluated CP panels | FRED CP series (free); publication/revision conventions per Dom's validation |
| 4 | **Cross-asset state** (10Y−2Y and real yields, dollar) | Already partially in 3A (the slope comparison *worsened* both scores — see §7); yields/dollar are conditioners for C-vs-I, not standalone timers | H.15 public domain; dollar only from 2006 (Phase 2C finding) |
| 5 | **True breadth** (advance/decline, % above 200-day) | Economically motivated and repeatedly requested, but **no trustworthy free historical archive exists** (Dom, Phase 2C). Do not substitute equal-weight or industry proxies and call them breadth | Licensed sources only — excluded at $0 budget until that changes |

## 5. Are the endpoints wealth-aligned?

**Partially — three gaps to fix in the next round's design (not by reinterpreting this one).**

1. **No endpoint prices a false positive.** E1 Brier rewards catching declines; nothing in the suite charges a model for the rallies missed while defensive. Phase 2A showed that cost dominates in practice. *Fix:* every future downside evaluation must carry a preregistered companion **rally-capture metric** (performance during the strongest forward windows following defensive signals) reported beside the score, and any advancement gate must include it.
2. **Horizon mismatch.** The decision the architecture actually makes is monthly, tranched, and quota-bound; a 20-session event is a reasonable proxy but the 60-session distributional results were hopelessly underpowered (517 overlapping issues = 48 disjoint windows). *Fix:* power calculations on *disjoint* windows before a horizon is admitted as primary; expect 60-session claims to need the long-history partitions or prospective accrual, not 1990–2002.
3. **Asymmetric endpoint roles.** The architecture needs the downside model only for *exit-to-sleeve* decisions and the favorable-exposure model only for *reentry* decisions. Phase 3A scored them as parallel families; the favorable-exposure (positive-excess) family failed replication as a standalone — but it was never tested in its actual job, which is *conditional on having de-risked*. *Fix:* future recovery/reentry endpoints are defined conditional on a prior defensive state, per the Phase 2D design.

## 6. Prospective paper forecasting — independent evidence without touching the quarantine?

**Yes — and it is now the highest-value evidence source available, because every historical partition is either spent or compromised.** Design requirements for it to count as genuinely independent:

- **Freeze and hash** each model (code + coefficients rule + data spec) in a repository commit *before* its first forecast origin; forecasts are appended as timestamped commits on a fixed schedule (monthly origins match the TSP decision cadence). A forecast that is not in the ledger before its outcome window opens does not exist.
- **No fitting on prospective data, ever** — the quarantine's purpose is preventing selection on 2022+ outcomes; a frozen model merely *scored* against maturing outcomes selects nothing. The moment any parameter, threshold, or model choice changes in response to prospective results, the accrued record is spent and the clock restarts for the revised model (which is fine — that is what a new preregistration is for).
- **No interim skill peeking** except under a preregistered alpha-spending schedule; adverse-event endpoints will accrue slowly (a 20-session E1 event base rate near 18% gives usable event counts in ~2 years; E2 major episodes may take a decade — say so in the preregistration so nobody declares futility at month 14).
- Score against **actual TSP NAVs** as they publish (the transfer question and the forecasting question get answered together) and against market proxies in parallel.
- Cost: $0 (public NAV postings, FRED/H.15, French updates within their terms).

## 7. Family dispositions

- **Retain (as hypothesis, pending independent evidence):** downside E1 probability — volatility control and joint model; the momentum-conditioning interaction (skill concentrated after nonpositive momentum) as a *conditioning* hypothesis, not a new family to tune.
- **Retain (new, from descriptive evidence):** momentum-conditioned large/small relative performance → C/S rotation (Proposal P2).
- **Reconsider:** conditional return distributions — the 60-session interval favored the joint model over volatility but failed every gate; the honest reading is *underpowered*, not *absent*. Reconsider only where power exists (long-history partitions, prospective), in distributional form, never as mean point forecasts. Positive-excess probability: failed as a standalone; reconsider only in its reentry-conditional role (§5.3).
- **Retire:** the H.15 slope augmentation (worsened both scores — the one clean negative in the study); 5-session endpoints (failed the margin everywhere); recovery *modelling* on current episode counts (2/5 and 2/4 full recoveries on five-episode samples is numerology — park recovery as a *descriptive* topic until the 1926–72 partition or prospective accrual supplies episodes); any further model complexity on the return-level family (Phase 3A's own conclusion: no basis for more complex models).

## 8. Prioritized proposals

**P1 — Prospective forecast registry (start immediately).** Freeze the E1 joint model, the volatility control, climatology, and the favorable-exposure model; monthly origins; timestamped ledger; first scored review at 24 months under alpha spending. *Targets:* E1 Brier/AP/calibration; Class R favorable-exposure Brier. *Reference models:* climatology and volatility-only. *Falsification:* §1's criteria. *TSP relevance:* this is the only path by which the downside model can ever legitimately reach the sleeve gate.

**P2 — C/S rotation transfer test (one shot, L2).** Preregister the §2 hypothesis on actual C and S Fund NAVs, 2003–2021, development-era transfer validation (not a holdout — labelled as such): conditional 20-session C-minus-S means by sign of 63-session C-fund momentum, with the Phase 2D inference rules (block bootstrap, effective N). *Falsification:* §2's criteria. *TSP relevance:* direct — a positive result designs a rotation rule that never leaves equities; a negative result retires the program's most promising descriptive finding cheaply.

**P3 — Formal 1926–1972 evaluation of the downside family (semi-independent, disclosed).** This partition powered the early *stress* panel, so its direction has been seen descriptively (+2.30% stress gain) — it is **not** pristine, and the preregistration must say so and compensate with stricter gates (e.g., require the full ≥2% gain against *both* controls and calibration slope within [0.5, 1.5], which confirmation failed). *Value:* ~16 E2-segmented declines in the early counts versus 4–5 modern — the only historical sample that can power the recovery and calibration questions. *Falsification:* failure on the stricter gates retires the downside family without appeal to further partitions.

**P4 — Credit-augmented downside model, L1 partitions only.** Add Baa−Aaa (monthly, aligned to the weekly clock by last-published value) to the E1 model on 1973–2002 partitions as a *discovery-grade* study (confirmation alpha there is exhausted — results are hypothesis-generating only, feeding P1's prospective registry as a second frozen model). *Falsification:* no incremental Brier gain over the price-only joint model in both partitions → credit augmentation retires.

**P5 — Wealth-aligned endpoint suite (design only, for the next round).** Rally-capture companion metric, reentry-conditional favorable-exposure endpoint, disjoint-window power floors per horizon. No data touched; this is protocol drafting, done before P1–P4 preregistrations are finalized so they inherit it.

**Explicitly not proposed:** any new test on 1990–2002; any reinterpretation of Phase 3A's exhausted confirmation; any release of 2022+; any allocation optimization. The program's scarcest assets are unspent samples and the quarantine — every proposal above either spends neither, or spends a disclosed, semi-spent one (P3) under stricter rules.
