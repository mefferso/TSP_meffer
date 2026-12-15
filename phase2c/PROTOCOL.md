# Phase 2C preregistration

Base c64d7a6. Development evidence only. The Phase 2B reference results and event counts are known. Lock before any external acquisition or empirical comparison. The rights condition applies per provider and cannot be waived by statistical success. A signed clearance must cover acquisition channel, private storage, transformations and predictive model fitting. Public release requires separate scope review. No approved channel means a blocked trial, never a substitute or a scored failure. Never publish source rows, derived inputs or private approvals.

## Clock and matching

Use only the pinned NAV artifact. Copy the Phase 2B primary definition exactly: weekly first posting after-close origin t, assumed availability before next Eastern noon, entry t+1, event if any of the next 20 C closes at or below 95% of entry. Full maturity e+20. Persistence is the latest comparable label matured strictly before origin on the complete NAV calendar. External gaps do not erase observable NAV history. Discard missing priors and incomplete labels, and test only windows maturing within origin year.

Four inputs only. For each origin D use the last scheduled source date strictly before D (America/New_York). Reject age >5 TSP sessions, missing expected dates or values, neither backfill nor forward-fill. Pair both legs on exactly that date. Use XNYS sessions for the reconciled Cboe close calendar (exclude 2004-06-11), SIFMA_US as the expected credit business-day schedule. Preserve scheduled closures apart from missing expected observations. Stop for reconciliation on unexpected off-calendar prints. The calendar is a conservative proxy pending source validation. No proof of publication time or unrevised history. Use modern official VIX only from 2003-09-22. Official VIX3M starts 2009-09-18. No earlier bridge. Credit is BAA10Y minus AAA10Y in percentage points, plus current spread minus spread independently aligned to posting D−63 with its own cutoff and age limit. Log transforms only on VIX and same-date VIX/VIX3M ratio.

## Four hypotheses, three settings each

| Family | Added to NAV | Designated reference |
|---|---|---|
| A | log VIX | matched NAV |
| B | credit level and change | matched NAV |
| C | log VIX and both credit features | matched NAV |
| D | log VIX and log ratio | matched NAV plus log VIX |

NAV = Phase 2B C (mature prior and log trailing 20-session daily C log-return sample SD, floor 1e−6). Refit NAV, vol alone and Jeffreys expanding rate on every common panel. D also reports the joint gain over NAV. Require identical train, validation and test masks for every within-panel comparison. Keep A independent of term history. Compare matched NAV losses with published complete-sample NAV on the same held-out dates and with the full Phase 2B score. No Phase 2B augmented features. One primary setting plus separately delayed execution (entry t+2, rebuild labels and prior) and delayed sources (second prior source session at each endpoint, original execution). No joint delays or additional targets. Maximum 12 panels, four simultaneous hypotheses.

Reuse annual expanding fits since 2005, first outer year 2012, last 2021. Anchor boundaries at first weekly origin of each calendar year even if excluded. Require m+5 strictly earlier for all training and inner scores entering outer selection. Pool inner calendar-year validation losses from 2008 onward, ending before each outer cutoff. Absent source history or empty inner training means no such validation year, recorded explicitly. One-class or failed training uses A and flags support. If no eligible inner validation exists, exclude the outer year. Training-only standardization, unpenalized intercept, mean binary log loss plus lambda times squared slopes/2, grid 10,1,0.1, choose stronger on exact ties. No feature selection, calibration fit for prediction, or tuning after inspection.

## Decisions

Clip [.01,.99] for scoring. Positive advantage = reference minus challenger mean log loss. Report Brier skill vs designated reference, AP vs prevalence, mean gap, joint logistic calibration intercept/slope (descriptive below 40 episodes/60 quiet), reliability bins pooled to ≥20, and whether absolute calibration gap fell. Use Phase 2B overlapping-window and nearby-hit clusters, nonoverlapping quiet blocks, deletion of all scored windows intersecting each adverse span without refitting. Paired percentile 95% intervals for log loss and Brier differences from 5,000 moving-block draws of 13 and 26 consecutive eligible issues, seed 202615. Primary one-sided centered bootstrap p = (1 + count(resampled gain − observed ≥ observed))/5001 at 13 issues. Holm over A–D, reserving p=1 for unavailable tests. No promotion while a required family-wide adjustment is pending.

Require ≥20 episodes and ≥30 quiet blocks, both classes and converged applicable fits, ≥2% relative log-loss gain, positive lower 13-issue interval, Holm ≤.05, nonnegative Brier skill, absolute mean gap ≤5 pp, positive gains over base and volatility alone, positive gains under each separate delay and after each episode deletion. D must additionally beat matched NAV. Require positive 26-issue lower bound for strong advancement. Insufficient support or an interval spanning zero and the target is inconclusive, even if point estimates look promising. Rank executed base cases by relative gain only. No secondary rescue, trading or access to 2022 onward.
