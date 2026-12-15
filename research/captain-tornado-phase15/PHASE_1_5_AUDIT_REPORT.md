# TSP_meffer — Phase 1.5 Independent Investment Strategy and Execution Audit

**Auditor:** Captain Tornado (independent audit lane)
**Date:** December 15, 2026
**Reviewed commit:** `4efa032af698f05c0600439e2d0abb79d96ace4f` (PR #1, head of `dev/phase1-research`)
**Scope:** Portfolio mathematics, TSP transaction simulation, baseline strategy implementation, economic performance measurement. Data integrity, statistical methodology, and scientific validity are Dom's lane and were not duplicated, except where execution correctness depends on them.
**Method:** Read the actual source (`study.py`, `validation.py`, `test_research.py`, `experiment.json`) at the reviewed commit; ran Codex's test suite in a separate copy; re-ran the full development-period reproduction; and ran 15 independent adversarial checks with hand-derived expected values (`independent_checks.py`, committed alongside this report). No Codex implementation files were modified. PR #1 was not merged. No new strategies were implemented or evaluated.

## Recommendation: CONDITIONAL PASS

Phase 1 is sound enough to stand as development infrastructure: the execution simulator's core TSP rules are implemented correctly, the portfolio mathematics check out against independent calculations, and the six baseline results reproduce **byte-identically**. The conditions are narrow and forward-looking — they gate Phase 2 work, not the Phase 1 baselines:

1. **Whole-percentage enforcement must be fixed before any fractional-weight strategy is simulated** (Issue #2). Phase 1 baselines use only whole-percent targets, so their results are unaffected.
2. **The contribution election must become independently configurable before any contribution-inclusive (`monthly > 0`) run is treated as evidence** (Issue #3). Phase 1 uses `monthly: 0`, so its results are unaffected.

Everything else found is a documented limitation (accepted, listed in §6) or a Phase 2 acceptance criterion (§5).

---

## 1. TSP execution simulation

Verified against 5 CFR §1601.32 / tsp.gov rules as documented in the repo's own `DATA.md` (2007 CFR unlimited; cap effective May 1, 2008; counted on posting date; before-noon-ET same-day posting), and by adversarial synthetic scenarios:

| Test | Result |
|---|---|
| Two unrestricted IFTs/month; transfers into G count against the quota (`allowed()`, `study.py:49`; count increments on execution, not on blocked attempts) | **Pass** — including Codex's `test_posting_month` and my cross-month posting check: an order requested in late January that posts in February counts against **February's** quota |
| G-only transfers after quota exhaustion; any post-quota target that increases another holding is blocked — including a target that raises G *and* raises one equity (`allowed()` requires `target_G > current_G` **and** every equity weight ≤ current) | **Pass** (my checks #10, plus Codex's `test_boundary`) |
| Partial reallocations (e.g., 70% C / 30% G after quota) | **Pass** at the target-weight level; the engine accepts full target weights only, so a partial *transfer* must be expressed as the resulting full target — documented design, mathematically equivalent |
| Quota exhausted immediately before a recovery (adversarial, synthetic March 2021): flip C→S (IFT 1), S→I (IFT 2), re-entry to C **blocked**, move to G allowed, second re-entry to C **blocked**; C then doubles — simulated wealth stays flat in G | **Pass** — the simulator correctly *cannot* capture the recovery; no unearned returns leak in |
| Posting-date vs request-date accounting | **Pass** (see cross-month check above) |
| Execution delay: signal at day *t* close posts at day *t+delay* close, after the old portfolio earns the intervening return. Hand check: G→C with C doubling daily posts after the first doubling and captures only subsequent returns (terminal $40,000 vs naive $80,000) | **Pass** — conservative and look-ahead-free |
| Noon Eastern cutoff | **Documented limitation, not modeled.** Orders carry dates, not timestamps; `DATA.md` discloses "no exactly-noon submissions / no intraday order API." Given close-based signals and `delay ≥ 1`, the model is conservative (a real participant submitting before noon next day posts at that day's close, which is what the engine does). Phase 2 criterion in §5 |
| Weekend/holiday handling | Engine operates on observed price sessions only, so delay counts posting sessions and non-business days are skipped implicitly. It does not validate an index against a TSP calendar — documented in `DATA.md` ("observed dates stand in for posting sessions") |
| Month-end rollover | **Pass** — quota resets on the first observed session of the new month, before that day's trade is judged |
| Whole-percentage allocations | **FAIL — Issue #2.** `weights()` (`study.py:38`) checks shape/sign/sum only. A 33.3/33.3/33.4 target executes without error |
| Reallocation vs contribution election distinction | `simulate()` models them distinctly (good); `run()` conflates them — **Issue #3** |
| Historical rule change | **Pass** — unlimited before May 1, 2008 per the 2007 CFR, cap thereafter; `test_boundary` covers the exact transition dates |

## 2. Portfolio mathematics

Independently verified with hand-derived cases (`independent_checks.py` #1–#3, #7, #8):

- **Daily returns / drift / rebalancing:** two-fund drift case (C +10%, S −10%, rebalance to 50/50, then C +10%) reproduces the hand-computed terminal value exactly ($10,500). Returns are computed after applying price ratios and before that day's trade/flow, so trades never retroactively change a day's return.
- **Compounding / terminal value / CAGR:** flow-free NAV is the cumproduct of daily returns; CAGR uses elapsed calendar years (days / 365.2425). With `monthly = 0`, NAV × capital equals terminal wealth for all six baselines (verified in reproduction).
- **Contributions:** flows are added after returns, before any same-day trade, allocated by the election weights; CAGR stays time-weighted (0 in a flat market with $500/mo flows) while terminal wealth includes the flows. Correct — but see §5: with contributions on, "terminal" and CAGR answer different questions and must not be quoted interchangeably.
- **Max drawdown:** peak-to-trough on the compounded flow-free NAV, daily-close basis. Matches independent formula to 1e-12.
- **Sharpe / Sortino / Calmar:** match independent implementations exactly (sample std, √252 annualization, zero hurdle, downside RMS over all days, Calmar = CAGR / |max DD|) — i.e., the code does what README says it does. Two conventions to carry into Phase 2 reporting, not defects: (a) zero hurdle overstates risk-adjusted returns relative to the actual opportunity cost of safety — report excess-over-G Sharpe alongside; (b) daily-close drawdown understates intraday drawdown.
- **G Fund:** enters through its actual TSP share-price series like every other fund — no synthetic yield, no zero-return cash assumption. Correct.
- **Expenses:** TSP share prices are net of fund expenses and no additional fee drag is subtracted — correct, no double counting. No tax or spread drag, appropriate for TSP.
- **Exposure metrics:** `invested` / `mean_equity` use post-trade weights aligned to the following interval — correct alignment. For the binary trend/momentum strategies the two are identical by construction (equity weight is 0 or 1).

## 3. Baseline strategies

Definitions in README match the code in `study.py:144` (`run()`):

- **C / S / I buy-and-hold:** 100% initial, no orders. Correct.
- **Mixed 60/20/20:** initial target held, rebalanced to target on the first observed session of each subsequent month (first rebalance is February 2005), one IFT per month — inside quota. Its ~11.95 trades/yr in `results.csv` are those rebalances.
- **Trend (200-session mean):** starts in G; daily target C if C close > trailing 200-session mean of closes (current close included), else G. Signal uses only data through that close; execution is delayed one session. No look-ahead (Codex's `test_future` mutates the last row and confirms earlier features are unchanged; I concur from the code).
- **Momentum (252-session):** starts in G; evaluated at inception and each month's first observed session only; target C if trailing 252-session C return > 0, else G.
- **Warmup:** features are computed on the full pre-sample history (data from June 2003) before the January 3, 2005 sample start, and `run()` raises if any sample feature is NaN. ~400 pre-sample sessions against 200/252-session windows — adequate.
- **Comparability:** all six run on the identical sample, capital, delay, and execution rules. Timing strategies starting in G while buy-and-hold starts invested is a definitional difference, disclosed in README.
- **Reproduction:** I re-ran `study.py` end-to-end in a separate directory (Python 3, pandas 2.1.4 / numpy 1.26.4 — note: not the pinned 2.2.3 / 2.3.5) and the output `results.csv` was **byte-identical** to the committed file: C 10.69% CAGR / −55.22% DD / $56,165; S 10.85% / −57.43% / $57,546; I 5.69% / −60.89% / $25,595; 60/20/20 9.81% / −56.59% / $49,063; trend 9.13% / −19.31% / $44,108 (29 blocked); momentum 8.74% / −33.83% / $41,548. Codex's suite: 11 tests, all pass (reference test skipped in my copy until the reproduction run populated the cache).
- **Return enhancement vs volatility reduction:** the framework's own numbers already make the distinction the assignment asks about — both timing baselines *lowered* CAGR versus buy-and-hold C (9.13% and 8.74% vs 10.69%) while cutting drawdown sharply. Phase 1 demonstrates risk reduction, not return enhancement, and README says exactly that. No correction needed.

**Readiness for proposed additional benchmarks (assessment only — none implemented or evaluated, per the assignment):**

| Proposed benchmark | Ready? | What's missing |
|---|---|---|
| GEM-TSP | Not yet | A relative (cross-asset) momentum feature — `features()` is C-only — and an absolute-momentum-vs-G decision rule as a strategy plan. Engine mechanics (monthly orders, G fallback, quota) already support it |
| Faber 10-month SMA | Mostly | The trend plan is a daily 200-session variant; a month-end 10-month SMA variant needs a monthly signal schedule like momentum's. No engine change needed |
| Exposure-matched static portfolios | Yes, mechanically | Only a plan generator; `mean_equity` already reports the exposure to match. Note the whole-percent issue (#2): exact exposure matching may want fractional weights — match to the nearest whole percent and disclose |
| Graduated trend ensembles | **Blocked by Issue #2** | Graduated weights are fractional by nature; either fix whole-percent enforcement and round inside the strategy, or Phase 2 results will be unattainable in TSP |
| Volatility-only allocation control | Not yet | No volatility feature exists; engine supports the resulting targets once Issue #2 is resolved |
| C/S/I rotation without G | Yes, mechanically | Engine accepts zero-G targets; needs the same relative-momentum feature as GEM-TSP |

## 4–5. Economic validity and Phase 2 acceptance criteria

The current framework *can* distinguish the effects the project cares about, provided Phase 2 reports are required to use that capability:

- **Return enhancement vs reduced exposure:** compare every timing result against an **exposure-matched static portfolio** (same `mean_equity`). Excess over buy-and-hold C alone proves nothing; excess over the exposure-matched static mix is the timing claim.
- **Avoided losses vs missed gains:** the simulator already forces missed recoveries to hurt (my adversarial check #4). Require reporting of blocked counts and time-in-market next to every drawdown claim.
- **Diversification vs timing:** the 60/20/20 baseline isolates the diversification benefit; a rotation strategy must beat *it*, not just single-fund baselines.
- **Single-episode dependence:** require every headline result to be re-reported excluding the strategy's single best episode (for most trend rules, 2008–09). If the sign of excess-vs-exposure-matched flips, the result is an episode, not an edge.
- **Noise vs skill:** statistical testing is Dom's lane; the economic floor is mine to state below.

**Recommended Phase 2 acceptance criteria** (set now, from principles — none of these were tuned against any strategy's historical outcome):

1. A strategy is a *return-enhancement* candidate only if, over the full development period, it beats its exposure-matched static portfolio on terminal wealth **and** beats GEM-TSP on Sharpe, under identical execution. Anything else is classified as risk reduction and labeled as such.
2. It must remain ahead of the exposure-matched static portfolio in a majority of rolling 5-year windows, not only over the full period.
3. Excluding its single best episode must not reverse criterion 1's terminal-wealth result.
4. All results must survive a +1 session execution-delay re-run and whole-percent rounding of every target.
5. Forecast/decision quality must be scored separately from portfolio outcome (e.g., the probabilistic scoring discipline from the Phase 1 research report), so a lucky portfolio result cannot certify a bad forecaster.
6. Contributions, if enabled, require the Issue #3 fix and separate reporting of time-weighted return vs money-weighted terminal wealth.

## 6. Holdout protection and disclosures

- **Quarantine respected in this audit.** All engine tests used synthetic data or development-period (pre-2022) data. Synthetic flat prices dated 2023 were used for exactly one purpose: confirming the engine *rejects* quarantined dates (check #9 — it does). No strategy was evaluated, ranked, or compared on 2022+ data, and no quarantined market data was loaded. The reproduction run uses Codex's `study.py`, which slices to pre-2022 before feature construction.
- **Disclosure of overlapping results from my previous independent research (Phase 1 report, December 15, 2026):** that literature review — conducted before this quarantine applied to my lane — cited published, aggregate results whose samples extend into the quarantined window, including: SG Trend Index / CTA performance summaries through 2022 (including a +27.4% figure for 2022), an approximately −22% 2022 figure for risk-parity-type portfolios from secondary sources, a summary that GEM underperformed U.S. buy-and-hold over 2014–2022, Zweig breadth-thrust reconstructions spanning up to 2025, and a VIX contrarian study using 2012–2022 data. None of these were TSP fund strategies, none were computed by me, and none entered this audit's tests or conclusions. They are disclosed here because they are historical performance results overlapping quarantined dates that I had examined, as the assignment requires.
- Codex's own access record is in `HOLDOUT.md` at the reviewed commit; assessing it is shared context for the lead, and Dom's disclosure is separate.

## 7. Defects filed

| Issue | Severity | Summary |
|---|---|---|
| [#2](https://github.com/mefferso/TSP_meffer/issues/2) | Medium | Simulator accepts fractional allocations — whole-percentage requirement not enforced (`study.py:38`) |
| [#3](https://github.com/mefferso/TSP_meffer/issues/3) | Low | `run()` cannot specify a contribution election independent of the initial allocation (`study.py:169-171`) |

No other independently substantiated defects were found. The repository had no prior issues, so neither filing duplicates an existing one.

**Documented limitations accepted (not filed):** noon-ET/intraday timing not modeled (conservative under `delay ≥ 1`); observed price dates stand in for the official TSP session calendar; full-target-weight transfers only; zero-hurdle Sharpe/Sortino conventions (recommend adding excess-over-G in Phase 2 reporting); terminal wealth includes contributions while CAGR is time-weighted (must be labeled when `monthly > 0`).

## Verdict restated

**CONDITIONAL PASS** for Phase 1 investment and execution readiness — conditions are Issues #2 and #3, scoped to the Phase 2 uses they gate. The Phase 1 baselines, execution rules, and portfolio mathematics are verified as reported.
