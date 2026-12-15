# Phase 2D — Long-History Quantitative Research Design

**Author:** Captain Tornado (independent lane) · **Date:** December 15, 2026
**Status:** Design proposal for preregistration. No historical experiment was run, no model fit, no Codex implementation modified. Budget: **$0** — every data source named is free; licensed sources (CRSP, Ibbotson/Morningstar, commercial breadth) are explicitly out of scope.
**Motivation:** Phase 2B's NAV-only evaluation contained only **16 distinct adverse episodes** and every principal model overestimated downside risk. Sixteen episodes cannot discriminate between competing downside models. The remedy is more *independent episodes*, not more transformations of the same 2003–2021 window — hence a long-history program, designed so its extra episodes cannot leak into TSP-era validation.

## 1. Objective and primary endpoint

The program exists to improve **compounded wealth** of an implementable TSP allocation (the Phase 2C core + tactical-sleeve architecture). Primary endpoint for any strategy claim: CAGR / terminal wealth versus the strategic benchmark, net of realistic TSP execution, with the Phase 2A advancement gate retained (≥ +0.50 pp/yr vs benchmark **and** vs exposure-matched control). Drawdown, Sharpe, and forecast skill are *intermediate* endpoints: a forecast that scores well but cannot be converted into wealth through the sleeve does not advance, and drawdown-only improvement is classified `risk_only`, never as return enhancement (Phase 2A convention).

Research questions, in priority order: (1) downside-risk probability at 3–12 month horizons; (2) recovery dynamics after significant declines (speed and sizing of reentry); (3) probability of favorable equity exposure (is expected excess return high enough to justify full strategic weight?); (4) conditional return distributions (quantiles, not just means); (5) large- vs small-cap relative performance across regimes; (6) credit stress and volatility regimes as state variables for (1)–(4). Forward equity excess return *level* forecasting is deliberately last: the Goyal–Welch record says it is the hardest and least reliable of these, and the architecture needs probabilities more than point forecasts.

## 2. Three-layer architecture (the leakage firewall)

| Layer | Data | Window | Permitted use |
|---|---|---|---|
| **L1 — Extended proxy research** | Historical market proxies (§5) | **1926 – 2002** | Hypothesis generation, model-class screening, parameter *ranges*. Selection decisions happen here or nowhere |
| **L2 — TSP validation** | Actual TSP fund NAVs through the accepted Phase 1 simulator | **2003 – 2021** | Frozen L1 survivors only, executed under real TSP constraints (whole %, posting lag, 2-unrestricted-IFT quota, G-only escape). No selection, no re-tuning |
| **L3 — Reserved evaluation** | 2022+ (existing quarantine) + prospective paper record from preregistration date | 2022 → | Untouched until the project lead formally releases a partition, in writing, for a named frozen model |

**The overlap rule (load-bearing):** proxy data for 2003–2021 *exists* (French, Shiller, FRED all extend through it) and is therefore the leak path. Any use of 2003–2021 proxy observations for model selection, threshold choice, or feature screening **spends** those years: they can never afterward be represented as independent validation in L2. This program therefore bans selection use of post-2002 proxy data outright. Post-2002 proxy data may be used only for *measurement* checks (e.g., how well a proxy tracks the corresponding TSP fund), which must be logged and may not feed back into model choices. Symmetrically, L1 results may not be re-weighted after seeing L2 outcomes; an L2 failure sends the model back as *retired or revised-as-new-trial*, never as silently re-tuned.

## 3. Chronological partitions and episode accounting

- **P1 Discovery: 1926–1969.** **P2 Confirmation: 1970–2002.** A model advances to L2 only if its effect has the preregistered sign and at least the preregistered minimum magnitude in **both** partitions independently. (This is the anti-regime-fitting device: P1 contains the Depression, WWII, and Bretton Woods; P2 contains the inflation regime, 1973–74, 1987, and the dot-com peak. A relationship that survives both has earned a TSP-era test.)
- **Episode definition (preregister once, use everywhere):** an adverse episode is a peak-to-trough decline of ≥ 15% in the total-return market proxy, episodes separated by a new all-time high. Under this definition the proxy era 1926–2002 contains roughly ten episodes (1929–32, 1937–38, 1946–47 borderline, 1961–62, 1968–70, 1973–74, 1980–82, 1987, 1990, 2000–02) versus roughly three to five in the TSP era — the entire point of the extension. (Phase 2B's broader outcome definition yielded 16; definitions change counts, which is why the definition is frozen here, not improvised per study.)
- **Minimum episode requirements:** a downside claim needs ≥ 8 independent adverse episodes across P1+P2 with a consistent-sign effect, and ≥ 2 adverse episodes in L2 with no sign reversal. A recovery claim needs ≥ 8 qualifying declines across P1+P2. Claims failing the episode floor are reported as *underpowered*, not as negative results.
- **Dependence:** all inference is clustered/bootstrapped **by episode**, never by observation row — monthly observations inside one bear market are not independent evidence.

## 4. Structural differences that must be modelled, not ignored

- **Proxy ≠ fund.** The French market portfolio is a value-weighted NYSE/AMEX/Nasdaq composite, not the S&P 500 (C Fund); French small-cap portfolios are not the Russell 2000 / Wilshire 4500 completion index (S Fund, itself two different benchmarks across time); there is no I Fund analogue before MSCI EAFE (1970) and the modern I benchmark changed again in 2024; **the G Fund has no historical proxy at all** — it is an administered rate with no price risk, so pre-1988 "defensive asset" in proxy research means Treasury bills, and that substitution must be stated in every L1 result.
- **Microstructure and information speed.** Pre-decimalization spreads, pre-ETF arbitrage, slower news diffusion, and (pre-1990s) no same-day index derivatives mean historical signal-to-price lags differ from today's. L1 execution assumptions are therefore *more* conservative than L2's, never less.
- **Anachronistic constraints.** The 2-unrestricted-IFT rule dates from 2008 (unlimited transfers before). Applying modern TSP constraints inside L1 is a deliberate conservative modelling choice for comparability — label it as such; do not claim historical investors faced them.
- **Regimes.** Gold standard / Bretton Woods (P1), inflation and Reg Q (P2), inflation targeting and QE (L2). Any model whose mechanism depends on a specific monetary regime must say so and is expected to fail the other partition — that is a finding, not a bug.
- **Publication reality.** Long-history *macro* series (claims, industrial production) are heavily revised and their early vintages are unrecoverable; French data are also revised in place (current CRSP vintage). Therefore **L1 predictors are restricted to series that were observable contemporaneously**: market prices and returns, yields and yield spreads (H.15 lineage), credit spreads (Moody's lineage), and price-derived volatility. Macro predictors enter only in L2, under the Phase 2C vintage rules. L1 as a whole is labelled *retrospective research on revised data* — its job is screening model classes across many episodes, and L2/L3 exist precisely because L1 evidence is weaker per observation.

## 5. Data requirements (for Dom's validation lane; all $0)

Requested in Dom's receipt format (provider, version, calendar, observation vs publication, vintage status, rights, development hash, cutoff), development slices ending 2021:

1. **Ken French Data Library** (free): market (Mkt-RF), size portfolios (large/small), momentum factor, 1926-07 →. The $0 substitute for CRSP; construction differences from TSP benchmarks documented per §4.
2. **Shiller online data** (free): S&P composite price/dividends, long Treasury yield, CAPE, 1871 → (program use 1926 →).
3. **FRED long series** (free): Moody's Aaa/Baa monthly yields (1919 →, the century-scale credit spread), DGS10/DGS3MO lineage and H.15 monthly predecessors, 3-month T-bill (1934 →).
4. **Cboe VXO/VIX** (Dom's lane, already validated conventions): VXO from 1986, VIX from 1990 with the backfill rules Dom established — volatility-regime work in L1 is a 1986+ subprogram and must not pretend to 1926 coverage.
5. **NBER cycle dates** (free, reference only — never a real-time predictor; turning points are announced with long lags).
6. **AQR public datasets** (free, optional): century-scale trend/value series for cross-checking L1 findings against an independent construction.

Explicitly excluded by the $0 budget: CRSP, Compustat, Ibbotson/Morningstar, commercial breadth archives, ICE index history (licensing, per Phase 2C).

## 6. Methods ladder — simple controls first, complexity must earn its place

Evaluate in this order; a rung advances only by beating **all** lower rungs it competes with, on the preregistered proper scoring rule, in P2 (confirmation), by a preregistered margin:

1. **Climatology / base rates** (expanding-window unconditional probabilities and quantiles).
2. **Single-predictor logistic / quantile models** (one predictor, monotone transform fixed in advance).
3. **Regularized regression** (ridge / elastic net, penalty chosen by nested walk-forward *inside* the selection partition only; Firth correction for rare-event logistic).
4. **Bayesian logistic / hierarchical regime models** (weakly informative priors, posterior predictive checks, full posterior reported — the natural fit for "probability of favorable exposure" with few episodes, because uncertainty stays visible instead of being averaged away).
5. **Markov regime-switching (Hamilton)** — **filtered** probabilities only; smoothed probabilities are look-ahead and are banned from any feature.
6. **Change-point detection** (e.g., PELT, Bayesian online) — descriptive/diagnostic by default; admissible as a signal only if preregistered as one, with its detection delay counted as execution lag.

Scoring: Brier and log score for probabilities, pinball/CRPS for distributions (continuing Phase 2B's scoring stack), calibration intercept/slope reported for every probability claim. For return-magnitude claims across many trials, the Harvey–Liu–Zhu discipline applies (t ≥ 3.0 hurdle; deflated Sharpe for any strategy-level selection).

## 7. Trial budget, acceptance criteria, stop rules

- **Trial ledger:** one global ledger (Phase 2A pattern) records *every* specification tried in L1, including failures. Family budgets: ≤ 12 specifications per predictor family per partition round; Holm correction within family; the ledger — not the preregistration's optimism — defines the multiple-testing family.
- **Advancement (L1 → L2):** sign-consistent in P1 and P2; P2 scoring-rule skill vs climatology > 0 with episode-block bootstrap 95% CI excluding 0; calibration slope within [0.5, 1.5]; episode floor (§3) met; and a stated mechanism (what economic friction the predictor proxies). No mechanism, no advancement — pure pattern matches retire at L1.
- **Advancement (L2 → candidate):** the Phase 2A gates unchanged (≥ +0.50 pp vs benchmark and vs exposure-matched control, robustness to +1 session delay and horizon perturbation, no dependence on a single episode: excluding the best episode must not flip the sign).
- **Stop rules:** (a) a predictor family with two consecutive P2 confirmation failures is **retired**; re-entry requires new *external* published evidence, not a new transform. (b) Futility stop: if a family's P2 skill CI upper bound falls below the preregistered minimum useful effect, stop spending trials on it. (c) Any quarantine breach, partition-order violation, or unlogged trial halts the program pending the lead's review. (d) L2 is run **once** per frozen model; a failed L2 is a result, published in the ledger like Phase 2A's negative findings.

## 8. What this design buys, honestly stated

Roughly tripling the independent adverse-episode count (≈10 in L1 partitions vs ≈3–5 strict episodes in the TSP era) at the price of weaker per-observation evidence (revised data, proxy mismatch, dead regimes). That trade is worth making for **screening model classes and killing fragile ideas cheaply** — which is most of what Phase 2B could not do. It does not manufacture certainty: anything that matters must still survive L2 on real TSP NAVs and, ultimately, L3. The program's success metric is not strategies found; it is fragile strategies *prevented* from consuming the quarantine.
