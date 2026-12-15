# Phase 2C — External Predictor Integration Specification

**Author:** Captain Tornado (independent lane) · **Date:** December 15, 2026
**Companion files:** `manifest.json` (updated with the machine-readable candidate spec), `acquire_external.py`, `acquire_vintages.py`, `DATA_VALIDATION.md`.
**Coordinated with:** Dom's Phase 2C manifest (branch `research/phase-2c-external-data`, `research/phase-2c/manifest.json`, baseline `1bc0a0f`). This specification **adopts Dom's conventions wholesale** for everything shared: America/New_York; observation date ≠ publication date; a feature for a forecast origin on TSP posting session *D* uses only source observations from sessions **strictly before** *D*; **no forward-fill** — a missing or stale observation excludes the case; paired legs must share the same source session; coverage is the exact-date intersection with the pinned development TSP posting calendar; the common receipt fields (provider, series/version, timezone/calendar, observation date, assumed availability lag, vintage, rights, development hash, cutoff).
**Scope discipline:** No model was fit, no forecasting performance evaluated, no feature optimized, no portfolio backtest initiated. January 2022 onward remains quarantined; every coverage statement below ends December 31, 2021. Context from Phase 2B (16 distinct adverse episodes; all principal NAV-only models overestimated downside risk) argues for *few, stable, honestly timestamped* external inputs — which is what this spec admits.

## 1. First experiment — Tier A (genuinely point-in-time, daily, stable)

Exactly four candidate features. All are unrevised market data whose only point-in-time hazard is *timing*, handled by the strictly-before-*D* rule.

| # | Feature | Exact transform | Source of record | Development coverage | Availability / staleness |
|---|---|---|---|---|---|
| A1 | `VIX_LOG` | ln(VIX CLOSE) | Official Cboe history (Dom's validated source; FRED VIXCLS is the same Cboe data — matched exactly on all 4,682 development rows) | 2003-09-22 → 2021-12-31. Rows before 2003-09-22 are backfill of the modern index — excluded. Exclude 2004-06-11 (Cboe closed; row repeats prior close) | Session *t* close usable only for decisions on posting sessions after *t*. Exclude case if newest usable session is >5 TSP sessions before *D* |
| A2 | `TERM_VIX_VIX3M` | ln(VIX / VIX3M), both legs same session; positive = inverted | Official Cboe (Dom); FRED VXVCLS is the mirror | **Primary window 2009-09-18 → 2021-12-31 only.** The FRED-only VXV segment 2007-12-04 → 2009-09-17 is a separate bridge candidate — excluded from the primary experiment, never spliced | Both legs strictly before *D*, same session; missing/stale (>5 sessions) either leg excludes the case |
| A3 | `BAA_AAA_LEVEL` | (Baa yield − Aaa yield), percentage points, unsmoothed | Moody's seasoned corporate yields, H.15 via FRED (`BAA10Y − AAA10Y`, this lane's validated series) | 1986-01-02 → 2021-12-31 (9,003 joint observations) | H.15 value dated *t* publishes after the noon ET TSP cutoff on *t*: usable from *t+1*, implemented as last observation strictly before *D*; >5 sessions stale excludes |
| A4 | `BAA_AAA_CHG63` | `BAA_AAA_LEVEL` minus its value 63 TSP posting sessions earlier, pp | As A3 | First computable 1986-04-02 | Both endpoints must independently satisfy A3's rule |

Design notes: one transform per concept (level for A1/A3, slope for A2, change for A4) — no transform shopping. VIX methodology changes (SPX Weeklys inclusion 2014-10-06; dissemination change 2021-09-27, per Dom's manifest) are versioned facts of the series, not reasons to segment the development window unless the experiment's preregistration says so in advance. The term structure's primary window starting in late 2009 means it has **no 2008-crisis observations** — any Phase 2B-style downside evaluation using A2 alone would rest on even fewer adverse episodes than the 16 already flagged; A2 is a companion to A1 on identical dates, not a standalone crisis predictor.

## 2. Tier B — point-in-time only via ALFRED vintage reconstruction (verified feasible)

**Investigation result: yes — vintages for both ANFCI and ICSA are reproducibly acquirable without an API key**, via `https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=<ID>&vintage_date=<YYYY-MM-DD>`, which returns the series exactly as published on that date. `acquire_vintages.py` implements this (development-sliced, cache-only, never committed). Verified live 2026-12-15 for vintage dates 2015-01-01 and 2020-01-01.

**Why a publication lag alone is not enough — measured revision leakage** (vintage file vs today's file, over observations dated before the vintage date; data QC, not forecasting):

| Series | Vintage | Pre-vintage obs compared | Differing | Mean \|revision\| | Max \|revision\| |
|---|---|---|---|---:|---:|
| ANFCI | 2015-01-01 | 2,191 | 2,190 (100.0%) | 0.59 pts | 4.09 pts |
| ANFCI | 2020-01-01 | 2,555 | 2,550 (99.8%) | 0.16 pts | 1.20 pts |
| ICSA | 2015-01-01 | 2,504 | 222 (8.9%) | 311 claims | 15,000 claims |
| ICSA | 2020-01-01 | 2,764 | 221 (8.0%) | 329 claims | 28,000 claims |

ANFCI is re-estimated so thoroughly that **current-vintage ANFCI history is, observation for observation, a different series from what was published at the time** (its coverage start even moves: 1973 in the 2015 vintage vs 1971 today). ICSA revisions are smaller but material (annual seasonal-factor revisions rewrite up to ~28k claims). Accordingly:

- **B1 `ANFCI_VINT`** — transforms: level and 13-week change, computed *inside the selected vintage only*. Join rule: for decision date *D*, use the vintage dated the last Chicago Fed release Wednesday on or before *D*; take that vintage's latest observation. Current-vintage ANFCI joined to historical decision dates is prohibited for any point-in-time claim.
- **B2 `ICSA_VINT`** — transforms: 4-week mean of SA claims and its 13-week change, computed inside the selected vintage only. Join rule: vintage dated the last DOL release Thursday (Friday after federal holidays) on or before *D*; observations through the week ending the Saturday before that release.
- Tier B enters an experiment only after the per-decision vintage files are acquired, hashed, and stored under the receipt convention. Until then it is specified, not admitted. (Repo note: the existing catalog's ALFRED UNRATE year-end snapshots 2004–2021 are a different, coarser pattern and are not a substitute for per-decision vintages.)

## 3. Tier C — retrospective proxy, explicitly not point-in-time

- **`EBP_PROXY`** — the Fed's EBP file has **no public vintage archive** and is revised in place, so genuine point-in-time EBP cannot be reconstructed by anyone. It is excluded from the first experiment (monthly, and the assignment favors daily stable predictors). Any later use must: apply the ≥ *t+2* month availability lag from `DATA_VALIDATION.md`, carry the label `PROXY` in every output table and figure, and make no real-time or live-style claim. Its strong published record (Gilchrist–Zakrajšek) was itself computed on revised data — that caveat travels with it.

## 4. Calendar alignment and staleness (all tiers)

- Join key: the pinned development TSP posting calendar. A feature row exists for decision date *D* only if its source observation satisfies the tier's availability rule against *D* — features are never carried across a failed join.
- Source calendars differ (Cboe exchange sessions, H.15 business days, Chicago Fed weeks, DOL weeks). Legitimate source-open/TSP-closed days exist; the strictly-before rule plus the 5-session staleness cap handles them without filling.
- Staleness caps: Tier A daily features — 5 TSP posting sessions. Tier B weekly features — the vintage join rule already bounds staleness to one release cycle; a vintage whose latest observation is more than 3 weeks before *D* excludes the case (release-gap guard).
- Every feature row's receipt records: provider, series/version, observation date, vintage date or "unrevised market data", assumed lag rule applied, and the development hash of the source file it came from (Dom's receipt convention).

## 5. Data rights

Cboe data: limited personal noncommercial use under Cboe terms — links, QC counts and hashes only in this repository, never rows. FRED/H.15 Moody's yields and ALFRED vintages: research use with attribution; no raw redistribution in this public repository. Federal Reserve FEDS Notes (EBP): U.S. government work product. None of this is production or trade-use approval.

## 6. What Codex gets

A first experiment with **four** features (A1–A4), each with an exact transform, a named source of record coordinated with Dom's manifest, a conservative availability rule already stress-tested by the Phase 1/2A execution framework, and full development coverage of every crisis in the sample except A2's disclosed 2009 start. Two further features (B1–B2) are specified with a *demonstrated* vintage-reconstruction procedure for when the team wants macro inputs without revision leakage, and one popular predictor (EBP) is honestly fenced off as a proxy rather than smuggled in as point-in-time.
