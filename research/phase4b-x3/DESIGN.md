# Phase 4B — Experiment X3 Design Investigation: Strategic Expected-Return Forecasting Across Developed Markets

**Author:** Captain Tornado (independent lane) · **Date:** December 16, 2026
**Status:** Design-stage investigation only. No forecasting experiment, no allocation optimization, no quarantined outcomes accessed. Budget $0. Dom's credit-data questions (Phase 4A) are a separate lane and unaffected by this document.

## 1. The distinction the assignment insists on — and why it eliminates the obvious data source

**Country-level valuation data** = a time series of the aggregate index's valuation level (CAPE, E/P, D/P, P/B for the whole market) at each date.
**Valuation-sorted portfolio returns** = returns of portfolios *formed by sorting stocks within a country* on a valuation ratio (the French library's country portfolios).

The French library supplies only the second. The return spread between a country's high-E/P and low-E/P portfolios says nothing about whether the country's *aggregate* E/P was high or low at that date, and no transformation of sorted-portfolio returns recovers the level. **Any X3 design that treats French country portfolios as a valuation data source is invalid at the data layer**, and this investigation does not. (French country *index* returns, 1975+, remain usable as return outcomes — that is a different input.)

## 2. Actual country-level valuation datasets: availability and rights

| Source | Valuation content | Coverage | Rights / status |
|---|---|---|---|
| **Jordà–Schularick–Taylor Macrohistory Database, Release 6** | `eq_dp` — equity dividend-price ratio (dividend yield) per country-year, plus equity total/capital-gain returns, CPI, USD exchange rate | **18 advanced economies, annual, 1870–2020** | **CC BY-NC-SA 4.0**, free download from macrohistory.net. Noncommercial terms fit this project; ShareAlike implications for publishing derived datasets go to Dom for a ruling. Releases are versioned (R6 current) — prior releases remain citable, which makes revision measurable (§3). **Primary candidate.** |
| Shiller online data | US CAPE, earnings yield, dividend yield | US only, 1871+ | Public research data; US leg only — no cross-country panel |
| StarCapital country CAPE research | Country CAPE, P/B for ~40 countries, built from **MSCI P/E ratios via Datastream** | Valuations from Dec 1979 (17 MSCI countries in the published studies) | Published as research reports and current snapshots. **No licensed downloadable history**; underlying MSCI/Datastream data are proprietary. Status: *context and cross-check only* — its published in-sample correlations may be cited as literature, its data may not be acquired or republished by this project on $0 budget |
| World Bank Global Financial Development Database | Stock market capitalization / GDP (a valuation-adjacent aggregate), turnover | Annual, many countries, ~1975/1989+ varying | World Bank open data terms (free). Auxiliary predictor at best — market-cap/GDP mixes valuation with financial-structure development; not a substitute for yield measures |
| Damodaran online | Current implied ERP and valuation snapshots by country; US historical | Current + US history | Snapshots only; no country panel history |
| MSCI index levels/factsheets; Dimson–Marsh–Staunton (UBS Yearbook) | The canonical country valuation/return histories | — | Licensed/commercial. **Excluded on $0 budget**, named here so the exclusion is on the record |

**Conclusion of the source investigation:** exactly one free, rights-clear dataset supplies genuine country-level valuation history at strategic horizons: **JST R6, via dividend yield** (and, derivable from its components, earnings yield only where earnings can be reconstructed — JST does not carry index earnings, so CAPE is *not* constructible from JST; the honest X3 predictor set from JST is dividend yield and market-cap-adjacent quantities, full stop). CAPE-by-country at $0 exists only inside proprietary underpinnings (StarCapital/MSCI) and is therefore **not an eligible X3 input**, however strong its published record.

## 3. Point-in-time and revision limitations

- **JST is a retrospective historical reconstruction**, assembled from historical sources decades later. Nothing about it is point-in-time: a 1925 dividend yield in R6 was not knowable in 1925 in this form. For *strategic* research this is the accepted standard (the framework's §3 separation applies: strategic priors may rest on retrospective data with disclosure; tactical claims may not), but the claim ceiling in §7 follows from it.
- **Revisions are real but measurable:** JST releases are versioned; R5→R6 changed coverage and back-revised series. The design requires a release-over-release revision audit (share of country-years revised, mean |revision| in `eq_dp`) as a data-QC deliverable — the same standard applied to ANFCI in Phase 2C.
- **Survivorship/composition:** JST's 18 are today's advanced economies traced backward — a mild success-conditioned universe (no market that permanently closed except through the wars the data do record, e.g., interruptions are documented). Disclosed, not curable at $0.
- StarCapital's CAPE history additionally embeds MSCI index composition as currently defined — a second retrospective layer, reinforcing its exclusion as an input.

## 4. Dependence and effective sample size (the decisive constraint)

Design arithmetic, stated before any result exists:

- JST panel: 18 countries × up to 150 years. At a **10-year horizon with non-overlapping origins**, that is ~15 windows per country, ~270 country-windows nominal. But decade returns across countries are strongly correlated (two world wars, 1970s global inflation, 2008): clustering by decade leaves **~15 time clusters**. A pooled rank test (within-decade cross-country rank correlation, averaged over decades) has effective information closer to those 15 clusters than to 270 — detectable pooled rank correlation is roughly **ρ ≳ 0.30–0.35** at conventional power. Smaller true effects → inconclusive by construction.
- The modern MSCI-era variant (1979–2021, monthly CAPE, 17–40 countries) is far weaker than it looks: ~4 non-overlapping decades. Published per-country CAPE–return correlations of −0.75 to −0.99 (StarCapital) are computed on **overlapping** 10–15-year windows over ~35 years — effectively ~3 independent observations per country — and are in-sample. They are evidence the relation is *plausible and large in-sample*, not evidence of detectable out-of-sample power. This design will not cite them as power justification.
- **Within-country demeaning** (each country's yield vs. its own history) removes level differences in payout culture (e.g., structurally high-yield UK vs. low-yield US) and is mandatory; raw cross-country yield levels conflate payout policy with valuation.

## 5. Horizons and reference forecasts

- **Horizons:** 5 and 10 years (primary 10 for yield-based strategic forecasting; 5 as the shorter companion). Horizons under 3 years are tactical territory and out of scope for X3 by the framework's separation rule. Origins: annual, non-overlapping primary; overlapping as sensitivity with decade-clustered inference only.
- **Returns basis:** USD total returns (JST local returns converted at its USD exchange rates) — the I Fund is an unhedged USD exposure, so local-currency results (StarCapital's basis) are the wrong target for TSP relevance.
- **Reference forecasts every candidate must beat** (the "simple historical references" the assignment requires):
  1. **Own-history mean:** the country's long-run average real/USD return to date (expanding window).
  2. **Global mean:** the equal-weight developed-basket average return.
  3. **Yield-plus-growth Gordon reference:** dividend yield + the country's trailing long-run real dividend growth — a *model* reference with no fitted parameters, the honest straw man for any valuation claim.
  4. **No-ranking null:** equal expected returns for all countries (for rank-based evaluation).
  Evaluation: rank correlation of forecast vs. outcome within origin-year (primary), and Campbell–Thompson-style out-of-sample R² against reference 1 for level forecasts, with block-bootstrap intervals clustered by decade. Diebold–Mariano-type tests are not credible at ~15 clusters and are excluded by design.

## 6. Independent evaluation opportunities

- **Temporal split inside JST:** fit/characterize on 1870–1945, evaluate 1946–2020 (and the reverse as sensitivity) — genuinely different monetary regimes, and *all of it predates the TSP quarantine entirely* (JST R6 ends in 2020). X3 is the one experiment in this program with **zero quarantine adjacency**.
- **Leave-one-country-out** and **leave-one-decade-out** stability, mandatory.
- **Cross-source check on the US leg:** JST US dividend yield vs. Shiller's independently constructed US series — agreement audits JST's construction where an independent series exists.
- **Prospective leg:** annual registry entries going forward (current yields are public aggregates), first meaningful scoring a decade out — stated plainly so nobody expects otherwise.

## 7. Relevance to C vs. I — and the honest ceiling

The TSP question is a *two-basket* reduction of the panel: US (C) vs. developed ex-US (I; benchmark MSCI ACWI IMI ex USA ex China ex Hong Kong since Oct 2024). A panel rank test across 18 countries, if positive, validates the **mechanism** ("relative valuation ranks relative long-horizon returns across developed markets"). Applying it to the single US-vs-ex-US contrast is an extrapolation from ~15 decade clusters to one pair — the resulting strategic prior would carry a wide interval and could justify, at most, the kind of statement an annual allocation review can use ("ex-US trades at a relative yield advantage historically associated with X ± Y pp/yr over the following decade"). It cannot justify a rule, a tilt schedule, or any tactical action, and the design's claim ceiling is set accordingly: **mechanism evidence + a documented strategic prior, nothing more.**

## 8. Verdict on feasibility

- **Feasible, with narrowed claims:** X3 redesigned as *JST dividend-yield panel, 1870–2020, within-country demeaned ranks, 5/10-year USD horizons, decade-clustered inference, Gordon reference as the straw man.* Power is adequate only for moderate-to-large rank effects (ρ ≳ 0.3); that limitation is intrinsic to 150 years of annual data and no specification choice removes it. "Inconclusive" is a pre-committed legitimate outcome.
- **Not feasible at $0:** X3 as originally sketched with cross-country CAPE — the data exist only behind MSCI/Datastream licensing. If the lead ever funds one dataset for this program, a licensed country-valuation history is the candidate; on the current budget the CAPE variant is closed, not deferred-and-hoped.
- **Not valid at any budget:** French sorted portfolios as valuation levels (§1).

## 9. Coordination and next steps

- To Dom (alongside his Phase 4A queue, no urgency): ShareAlike ruling for JST-derived publications; concurrence on the decade-cluster power framing.
- To Codex (when authorized): JST R6 acquisition + R5/R6 revision audit under the program's archive-and-hash discipline.
- Preregistration drafting is **not** part of this deliverable and awaits the lead's decision on the narrowed design in §8.
