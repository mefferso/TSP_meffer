# Phase 4A — Experiment X1 Design: Industry Financing Dependence × Financing Conditions

**Author:** Captain Tornado (independent lane) · **Date:** December 16, 2026
**Status:** Design only. No data downloaded for this phase, no predictive experiment, no preregistration proposed yet — §6 lists what Dom must rule on first. Budget $0.
**Parent documents:** Expanded Framework (`research/expansion-framework/`, X1), Dom's Phase 2C rights review (`phase2c/RIGHTS.md`, branch `dev/phase2c-external`).

## 1. The source conflict, resolved

My expansion framework named **Moody's Baa−Aaa (via FRED)** as X1's primary credit-state variable. That conflicts with Dom's prior, documented exclusion, and **Dom's exclusion stands**. The record, from `phase2c/RIGHTS.md`:

1. **FRED delivery of Moody's BAA10Y/AAA10Y is blocked.** FRED's legal notices apply to "all use," including personal research, and prohibit use "in connection with the development or training of any software program or system or machine learning." Separately, Moody's own notice on those series states the data "MAY NOT BE COPIED OR OTHERWISE REPRODUCED" without prior written consent.
2. **Direct H.15 does not cure it.** The Board discontinued corporate bond publication effective October 11, 2016; the underlying yields remain Moody's data; routing through an intermediary or mirror does not clear rights; and splicing histories to bridge the gap is prohibited by the same review.

**Resolution:** Baa−Aaa is withdrawn as an X1 input in every delivery channel (FRED, H.15 reconstruction, mirrors, third-party files). My Phase 2C/3B work that used Baa−Aaa as a *design-stage candidate* is superseded on this point; no Phase 4A artifact may carry it as an approved source. What X1 actually needs is not Moody's series specifically — it is *a* financing-conditions state variable with (a) rights this project can hold, (b) long coverage, (c) a defensible relation to the cost/availability of external finance. §2 evaluates replacements against those criteria. This is the correct order of operations: the mechanism hypothesis survives the loss of one vendor's series; it would not survive using a series the project has already ruled out.

## 2. Approved-channel alternatives for the financing-conditions state

All candidates below are delivered from the **originator's own channel** (not FRED), consistent with the rights posture Dom established. Each is marked **provisional pending Dom's validation** — his lane owns final source rulings.

| # | Candidate | Channel & rights posture | Coverage | What it measures | Fit for X1 |
|---|---|---|---|---|---|
| A1 | **Gilchrist–Zakrajšek excess bond premium (EBP) and GZ credit spread** | Federal Reserve Board (FEDS) download page; Board website content is public domain unless otherwise indicated (Board disclaimer, as cited in Dom's review) | Monthly, Jan 1973+ (588 obs through 2021, verified in my Phase 2C acquisition QC) | The component of corporate credit spreads not explained by expected default — the literature's standard *price of credit risk-bearing capacity* | **Primary candidate.** Long, monthly, economically the closest rights-clean analogue to a credit spread. Caveats: built from proprietary underlying bond data (the *published aggregate* is a Board product — Dom to rule on exactly this distinction); no vintages exist → retrospective-grade only (see §4) |
| A2 | **Board commercial paper tier spread: A2/P2 minus AA nonfinancial, 30-day** | Federal Reserve Board CP release files; public domain per Board disclaimer | Daily from Jan 2, 1997 (4,435 same-date pairs through Dec 15, 2021, per Dom's count) | Short-term funding-quality premium — acute financing stress | **Secondary/robustness candidate** (Dom's own #1-ranked free credit direction in RIGHTS.md). Only 1997+ → cannot carry the long-history leg; carries Dom's publication/revision-ledger requirement |
| A3 | **SLOOS small-minus-large tightening gap (program reconstruction)** | Federal Reserve Board survey; program's own release-vintage reconstruction (`research/phase3c-sloos`) | Quarterly, 1990+ | Bank credit *supply* by firm size — the quantity-side twin of A1's price | **Mechanism-sharpest candidate** for the post-1990 leg; genuinely point-in-time (release-joined). Quarterly frequency limits cross-section count |
| A4 | **OFR Financial Stress Index — credit category contribution** | Office of Financial Research; federal work, "no copyright may be claimed" for employee works, third-party constituents excluded | Daily from Jan 3, 2000 | Composite credit stress | Robustness only. Per Dom: retrospective exploration only pending dated vintages (methodology changes, 2017 introduction) |
| A5 | **Equity Market Uncertainty (EPU project)** | policyuncertainty.com; **CC BY 4.0** (explicit license — the cleanest rights posture in this table) | Daily from Jan 1985 | News attention to equity-market uncertainty — *not* a financing price | Robustness only; different construct. Useful as a placebo-adjacent control: if A1's interaction is really an attention effect, A5 will show it |
| A6 | **Bank credit quantity growth (long-history leg)** | Board H.8 historical / NBER Macrohistory database (free, academic) | Monthly from early 1900s (series-dependent) | Quantity of intermediated credit, not its price | **Exploratory only.** The only rights-clean way to give the 1926–72 era any state variable at all; price-vs-quantity mismatch must be disclosed wherever used |
| A7 | Jordà–Schularick–Taylor Macrohistory Database | macrohistory.net, free for research with citation | Annual, 17 countries, 1870–2020 | Credit aggregates, rates, asset returns | International-leg context only; annual frequency is too coarse for X1's monthly cross-sections |

**Design consequence, stated plainly:** with Baa−Aaa excluded, *no rights-clean monthly price-of-credit series reaches back before 1973.* X1's primary era therefore becomes **1973–2002** (A1), with A2/A3 covering 1990/1997–2002 as cross-checks, and the 1926–72 era demoted to an A6-based exploratory appendix or dropped — Dom's call (§6, Q3). The framework's original "1926+" ambition does not survive contact with the rights record, and this design does not pretend otherwise.

## 3. Financing-dependence rankings × French industries: comparability verification

**Source ranking:** Rajan & Zingales (1998, *American Economic Review*), Table 1 — external finance dependence (capital expenditures minus cash flow, over capital expenditures, 1980s US listed firms) for ~36 ISIC 3-digit industries, manufacturing only. Financial firms are excluded by the paper's design; utilities are outside the sample frame.

**Comparability findings (design-stage verification, to be frozen before preregistration):**

1. **Universe mismatch is manageable but real.** French 49 industries are SIC-based and include non-manufacturing (Utilities; Banking, Insurance, Real Estate, Trading; Transportation; services). RZ covers manufacturing. Expected outcome: roughly **30–36 of the French 49 map** (all manufacturing industries plus a few near matches); the financial industries and Utilities have **no RZ counterpart and must be excluded from the cross-section**, not assigned imputed values.
2. **Mapping path is standard in the literature.** ISIC→SIC concordance via published bridges (the route used by Braun 2003 and successors). Each French industry gets a match grade — *exact / approximate / none* — published in full with the preregistration; approximate matches get a sensitivity run excluding them.
3. **Known hard cases** (flagged now, not discovered later): French "Petroleum and Natural Gas" (extraction) vs. RZ "Petroleum and coal products" (refining) — *different industries*, do not merge; French "Computers" spans RZ office machinery + electronics partially; French "Healthcare/Medical Equipment/Pharmaceuticals" splits across two RZ rows (drugs; professional/scientific instruments in part). These three alone justify the approximate-grade category.
4. **The ranking is a fixed 1980s cross-section.** Using it for 1973–2002 assumes dependence is a stable technological trait — RZ's own identifying assumption, and the reason the design interacts it with time-varying state rather than re-estimating it. A post-1990 sensitivity using only the A3 era is included because the assumption is weakest late in the sample.
5. **Transcription discipline:** dependence values are transcribed from the published Table 1 by two independent passes (Codex + Dom) and reconciled before any use; this design document deliberately does **not** reproduce the values, to avoid an unverified copy becoming the working source.

## 4. Claim ceiling: retrospective mechanism testing, not point-in-time forecasting

X1's state variables (A1, A2 as currently published, A4) are **retrospective**: EBP has no vintages; the CP release has corrections and a documented May 2020 outlier-filter change; French industry returns are reconstructed at each library update. Only A3 (SLOOS) is point-in-time, and only from 1990, quarterly.

Therefore X1's maximum claim, whatever it finds, is: **"the financing-dependence gradient is/is not present in historical data, consistent/inconsistent with the credit-supply mechanism."** It is evidence *about a mechanism*, usable to raise or lower the prior on D1 (the SLOOS fund-level hypothesis) and on future point-in-time work. It is **not** a forecasting result, cannot be converted into one by relabelling, and any future forecasting use would require a separate point-in-time reconstruction of the winning state variable (the SLOOS-vintage treatment) plus a new preregistration. This ceiling is part of the design, not a caveat appended to results.

## 5. Preliminary statistical feasibility (design arithmetic — for Dom to check, not results)

- Monthly Fama–MacBeth, primary era Jan 1973–Dec 2002 = **360 cross-sections**, each with ~30–36 mapped industries. The estimand is the time-series mean of the monthly interaction slope (dependence rank × state); its standard error scales with the *time-series* volatility of that slope over 360 months — cross-sectional breadth (30+) is adequate for a stable monthly slope; the binding constraint is state variation: the era contains roughly **6–8 distinct credit cycles** (1973–75, 1980–82, 1990–91, 2000–02, plus minor tightenings), so regime-level effective N is ~7, not 360. Power against a *small* gradient is poor; against the gradient magnitudes implied by the RZ literature's long-run growth effects translated to returns, it is marginal-to-adequate. **A simulation-based power calculation under Dom's preferred null (block-resampled state, permuted ranks) is required before preregistration** — analytic formulas will overstate power because the state is highly autocorrelated.
- The A3 (SLOOS) leg has only ~48 quarterly cross-sections in 1990–2002: underpowered standalone; its role is sign/magnitude consistency with A1, not independent conviction.
- Multiplicity budget: one primary specification (A1 × rank, monthly FM, era 1973–2002), everything else labelled robustness. Trial ledger cap 8, per framework governance.

## 6. Coordination requests to Dom (preregistration is blocked on these)

- **Q1 (rights):** Rule on A1's posture — does Board publication of the EBP aggregate clear the underlying-bond-data concern for this project's use, as the CP reasoning in RIGHTS.md suggests, or does the Moody's-style constituent logic extend to it? Same question, smaller stakes, for A4's OFR credit contribution.
- **Q2 (rights):** Confirm A2/A3/A5 postures as stated (Board public domain; CC BY 4.0) and whether the FRED-terms reasoning affects any *Board-channel* delivery (my reading: no — but your review, your call).
- **Q3 (design):** 1926–72 era — A6 quantity-state appendix, or drop the era entirely?
- **Q4 (statistics):** Preferred null construction for the power simulation (block length for the state series; rank permutation vs. rotation), and whether you concur that regime-count (~7) is the honest effective-N headline.
- **Q5 (mapping):** Who owns the authoritative RZ→French concordance — your lane or Codex's — and do you accept the exact/approximate/none grading with an approximate-excluded sensitivity?

Replies should land as amendments to this document or a companion review on Dom's branch, per team convention (doc first). **No preregistration will be drafted until Q1–Q5 are answered**; if Q1 fails, X1's primary state falls to A2+A3 and the era contracts to 1990–2002, which likely makes X1 a consistency study rather than a test — that consequence is Dom's and the lead's to weigh with the ruling in hand.

## 7. What this design deliberately does not do

No downloads (acquisition follows Dom's rulings), no fitted values, no TSP data, no contact with 2022+ anything, no portfolio construction. The deliverable is a conflict resolved on the record, a rights-clean candidate set, a verified mapping path, an honest claim ceiling, and a blocked-on-coordination path to preregistration.
