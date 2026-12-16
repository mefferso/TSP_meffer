# Phase 5B — Cross-Market Leading Indicators: Evidence Survey and Controlled Experimental Design

**Author:** Captain Tornado (independent lane) · **Date:** December 16, 2026
**Status:** Survey and design only. No backtests, fitting, or threshold work; no quarantined (Jan 2022+) TSP data touched. Budget $0.

## 0. The structural problem, stated first

Two facts discipline everything below:

1. **A sector cannot "lead" the index the way an external variable can.** Sectors *are* the S&P 500. Apparent sector leads are mostly (a) nonsynchronous information diffusion across component stocks (real, but measured in days), or (b) relative momentum wearing a costume — and relative momentum is already Tier 1 evidence in this program. Any candidate below is graded on **incremental information beyond the index's own momentum and volatility**, per the assignment.
2. **The documented lead-lag effects live at horizons the TSP cannot trade.** The robust findings (large→small diffusion, analyst-coverage speed, foreign overnight transmission) operate at 1–10 sessions. TSP execution — noon-ET cutoff, posting delay, two-transfer monthly quota — makes sub-10-session signals nearly unusable and sub-5-session signals entirely so. The honest question for this phase is therefore narrow: *does anything lead at 20–60 sessions, where a TSP decision could actually use it?* The literature's answer is "very little, and most of it is momentum." The design in §4 tests the few exceptions under controls tight enough to convict or acquit them.

## 1. Evidence by candidate

**Semiconductors / technology.** Practitioner doctrine ("SOX leads") plus a diffusion rationale (semis sit early in the tech supply chain). Refereed evidence for SOX *leading the broad market* at multi-week horizons is thin; what exists is consistent with semis being a high-beta, early-cycle *coincident* expression of the same risk factor. Book-to-bill (the old fundamental version) was discontinued. Grade: **lore with a mechanism sketch; likely repackaged beta/momentum.**

**Banks / financials.** Bank equity is a genuine crisis canary — financial-sector declines led broad stress in 2007–08, and the systemic-risk literature (Adrian–Brunnermeier and successors) treats financial equity as a state variable. But the lead is regime-conditional (it appears around credit events, i.e., it is the credit channel wearing equity clothes — a channel this program already measures directly and better via credit instruments) and near-coincident otherwise. Grade: **real but redundant with the credit program; not incremental.**

**Transports (Dow Theory).** The oldest lead claim in markets. Early-sample studies found transports leading industrials at short lags; post-1990s evidence is weak and decaying (services economy, index composition change, air-freight/logistics mix). Cheap to falsify with French industry portfolios (railroads/transportation exist there from 1926). Grade: **historical, decayed; a falsification candidate, not a hope.**

**Small caps.** The assignment lists them as a possible leader; the literature says the opposite at tradable-by-anyone horizons: **large stocks lead small stocks** (Lo & MacKinlay 1990), explained by trading-volume/attention diffusion speed (Chordia & Swaminathan 2000; Brennan–Jegadeesh–Swaminathan analyst-coverage channel, 1993). This matters to the program directly: it predicts *S Fund returns partially echo prior C Fund returns* at 1–2-week horizons — a real effect, at a horizon TSP execution mostly cannot harvest (posting delay + quota), and one that must not be confused with the (retired) momentum-conditioned rotation family: diffusion is unconditional and short-horizon; the retired family was state-conditioned at 20 sessions. Grade: **robust science, execution-mismatched; research-grade only.**

**Consumer discretionary vs. staples.** A risk-appetite ratio, coincident with the cycle; published incremental evidence beyond momentum/volatility is negligible. Grade: **coincident proxy, not a lead.**

**European / Asian markets.** Two distinct effects. (i) *Mechanical time-zone lead:* Asian and European sessions temporally precede the US session, and their returns predict the US *open* — real, and worthless at close-to-close TSP horizons because it is impounded before any TSP posting. (ii) *Genuine monthly-horizon predictability:* **Rapach, Strauss & Zhou (2013)** show lagged returns of several developed foreign markets predict US returns, stronger in recessions, plausibly via lagged transmission of global fundamentals through economically linked markets. This is the survey's best refereed evidence at a TSP-usable horizon. Grade: **(i) real but unusable; (ii) the strongest candidate in this phase.**

**Corporate bonds / Treasuries.** Firm-level evidence runs the *other way*: stock returns lead the same firm's bond returns (Kwan 1996 — bonds are the slow market). Aggregate credit *spreads* are a risk state variable (already in this program), not a lead-lag signal. HY ETF (HYG) "leading" equities intraday is a liquidity-vehicle artifact measured in minutes. Treasury curve variables are macro state, covered by the strategic program. Grade: **bonds lag; spreads already owned.**

**Copper, oil, gold, dollar.** Copper: contemporaneous global-growth proxy; Granger-style studies find copper→equity leads mainly in China-centric samples and unstable in the US. Oil: Kilian & Park (2009) — the *source* of the oil move (supply vs. aggregate demand) determines the equity response's sign; a single oil series without shock decomposition is uninterpretable as a lead. Gold: safe-haven *contemporaneous* correlation, no lead. Dollar: regime-dependent contemporaneous correlation with equities (earnings-translation vs. risk-off), sign flips across decades — unusable as a stable lead. Grade: **a family of coincident macro mirrors; oil-with-decomposition is a research project of its own, not a signal.**

**Bellwether companies (FedEx, Caterpillar, GE lore).** Single-name "bellwether" claims are analyst-coverage diffusion (Brennan et al.) plus narrative selection: the class effect is real, any *named* stock's apparent lead is mostly noise and earnings-calendar accident. Grade: **lore at the single-name level; the underlying diffusion effect is item "small caps" above, reversed.**

**Divergences / breadth (advance–decline, Hindenburg-type omens).** Breadth divergence evidence is weak, definition-sensitive, and the famous omens are multiple-comparison artifacts. Grade: **rejected as designed signals; breadth belongs, if anywhere, in the survey's coincident-gauge category.**

**Creative additions the assignment invited:**
- **Economically linked momentum** (Cohen & Frazzini 2008 customer–supplier; Menzly & Ozbas 2010 cross-industry): real, refereed, economically grounded — and not implementable with three index funds. Mechanism evidence only.
- **Industry momentum** (Moskowitz & Grinblatt 1999): real — and it *is* relative momentum, already owned by the program. Listed to prevent its re-import as a novelty.
- **Bitcoin weekend moves → Monday equity sentiment:** BTC trades when equities don't; weekend BTC returns correlate with subsequent-week risk sentiment in post-2017 samples. Evidence is young, regime-dependent, and the sample contains ~2 crises. Its one virtue: it is *prospective-testable cheaply* with a frozen rule and zero historical fitting temptation (there is barely any history). Grade: **speculative; registry-grade curiosity.**
- **Overnight vs. intraday return decomposition** (Lou–Polk–Skouras "tug of war"): a persistent, interesting structure — but it describes the index itself, not an external lead, and TSP posts at close. Noted, not ranked.

## 2. Ranked ten

| # | Relationship | Best horizon | Evidence grade | Incremental beyond SPX momentum/vol? |
|---|---|---|---|---|
| 1 | Foreign developed returns → US (Rapach–Strauss–Zhou channel) | 20–60 sess. | Refereed, recession-conditional | Plausibly yes — the design's job |
| 2 | Large→small diffusion (C echoes into S) | 2–10 sess. | Robust, multi-paper | Yes, but execution-mismatched |
| 3 | Economically linked / cross-industry momentum | 20–60 sess. | Refereed | No — it *is* momentum (owned); mechanism only |
| 4 | Financial-sector stress lead | Event windows | Moderate, regime-conditional | No — credit channel, already measured better |
| 5 | Semiconductor leadership | 5–20 sess. | Thin / practitioner | Doubtful — beta in a costume, testable cheaply |
| 6 | Copper / global-growth metals complex | 10–40 sess. | Mixed, China-centric | Doubtful |
| 7 | Discretionary–staples relative strength | 20–60 sess. | Weak | No — risk-appetite coincident |
| 8 | Transports vs. industrials (Dow Theory) | 5–20 sess. | Historical, decayed | Falsification value only |
| 9 | Bitcoin weekend → weekly risk sentiment | 5 sess. | Young, unstable | Possibly; prospective only |
| 10 | Named bellwethers (FDX/CAT class) | — | Lore | No |

## 3. Data and licensing (design-stage, all provisional pending Dom)

- **French industry portfolios & international index portfolios** (already program-cleared channels): industries (incl. transportation, banks, semiconductors-adjacent groupings at the 49-industry grain — note: no pure semiconductor industry; "Chips" exists in the 49-industry set), country index returns 1975+. Retrospective claim ceiling applies.
- **Stooq** free daily CSV histories (US indices/ETFs incl. SOX proxies, world indices incl. KOSPI/TAIEX, BTC) — personal-use download posture; **flagged for Dom's ruling** before any acquisition, as are all new channels.
- **Exchange-official** sources where they exist (KRX, TWSE publish index histories) — preferred over aggregators where coverage allows.
- Excluded: Yahoo Finance histories (terms posture per prior program reviews), any FRED-delivered series (per Dom's Phase 2C reasoning), licensed index data (S&P DJI/MSCI direct).

## 4. The tightly controlled experimental design (preregistration-ready skeleton)

**Scope discipline:** exactly **three relationships** advance; everything else in §1–2 is closed by this document unless a future assignment reopens it.

- **R1 — Foreign → US transmission (primary).** Predictors: lagged 20-session returns of French developed-market regional indices (Europe, Japan, APAC ex-Japan — three series, frozen). Target: forward US market excess return at **20/40/60 sessions** (three horizons, frozen). Controls (mandatory): US own 20/60-session momentum and realized volatility — the relationship must show *incremental* rank correlation beyond controls, or it fails by definition. Partitions: 1975–2002 L1 evaluation under program rules (semi-spent labelling where applicable); TSP-era contact, if ever, is a separate L2 decision for the lead, not part of this design. Recession-conditional split is a *pre-specified secondary*, not a rescue path.
- **R2 — Large→small diffusion, research-grade.** French size portfolios; lagged big-portfolio returns → small-portfolio returns at 2/5/10 sessions, with volume-diffusion controls per Chordia–Swaminathan where data allow. Claim ceiling stated in advance: **mechanism documentation only** — no TSP execution claim at these horizons, whatever the result. Its program value is defensive: it quantifies a known short-horizon structure so nobody later mistakes it for a tradable C/S signal.
- **R3 — Bitcoin weekend sentiment, prospective-only.** Frozen rule (weekend BTC return sign/magnitude → following-week US direction), entered into the prospective registry, **no historical fitting** (the temptation is the design flaw; the registry is the cure). First review at 24 months like other registry families.

**Multiple-testing safeguards (the assignment's core demand):**
- Primary family = R1 only: 3 predictors × 3 horizons = **9 primary tests**, Holm-adjusted, plus the program's t ≥ 3 / effect-floor discipline; R2 and R3 are separate families with separate ledgers and cannot borrow R1's alpha.
- Trial ledger caps: R1 ≤ 9 (the primary grid *is* the ledger — no additional specifications), R2 ≤ 6, R3 = 1 frozen rule.
- Every specification names its falsifier in advance: R1 dies if incremental IC ≤ 0 after controls in the evaluation partition, or if the effect is confined to a single region or a single decade; R2 is published as-is regardless of sign (it is documentation); R3 dies at its first registry review if hit-rate/IC gates miss.
- Overlapping-horizon inference: block bootstrap with block ≥ horizon; effective-N (disjoint windows) reported beside every nominal count — the Phase 3B/4B standard.
- Data-snooping hygiene specific to this topic: sector/lead-lag lore is the most data-mined corner of practitioner finance; therefore *no* relationship outside §2's ten may be added to the ledger without a new design document, and ranks 4–10 are closed unless R1–R3 all complete.

## 5. Practical applicability under TSP constraints (summary)

Even a fully successful R1 produces, at best, a *probabilistic tilt input* at 20–60 sessions — compatible with the core+sleeve architecture and the IFT budget policy, sized by the Phase 2A lesson (signals beat matched controls while losing to exposure drag; any implementation must be exposure-aware). R2 changes no decision. R3 changes no decision for at least two years. Anyone proposing to trade a 2–5-session lead inside the TSP has not read the execution record (Phase 3B: the signal reversed with *one* extra posting session of delay).

## 6. Coordination

- Dom: Stooq/aggregator channel ruling (§3); concurrence on the 9-test family definition.
- Lead: approval to draft the R1 preregistration (R2/R3 can ride the same document or wait).
- Nothing in this phase downloads data.
