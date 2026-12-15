# Phase 3A • single locked proxy round

Base c64d7a6. Follow Dom 08cebd6038e8e383a164ee4a81caee9e9fca769b and Muse e2dd73b8 with lead's revised dates. $0. Archive hashes verified before registration. No labels or fits seen. Retrospective revised proxies only. No TSP or executable claims. No data rows or predictions published.

## Calendar and access

Use Dom's hash-pinned US and VW size archives, Mkt-RF plus RF, synthetic RF bill hurdle and Hi/Lo 30, percent to decimal. Respect observed sessions including Saturdays. Filter before numeric conversion at end 2002. Restart all histories in Jan 1963, train through 1972, discovery 1973–89, confirmation 1990–2002. Separate July 1926 start with training through 1936 and walk 1937–62 solely for stress. Never train modern fits on early data. 2003–21 reserved for subsequent development-era transfer, 2022+ quarantined.

First observed ISO weekly close t after 252 sessions. Predict from close t (assumed known before next decision), enter e=t+1. At m=e+h, excess = compounded broad return from e exclusive to m inclusive minus compounded RF. E1 hits any close ≤95% of entry over 20 subsequent sessions, matures only at m. No windows crossing annual evaluation boundaries. Refit annually expanding on all labels with m+5 strictly before first session of test year, including mature prior cross-year windows. Minimum 150 training rows and both classes for binary fits. Freeze coefficients within each year. No confirmation-based choices.

## One joint family, one simultaneous confirmation batch

11 fixed comparisons. E1 Brier, then at h=20,5,60 each positive excess (>0) Brier, mean excess squared error and conditional distribution average pinball at .1,.5,.9. Each return task has primary h=20, others secondary and cannot advance. Last comparison adds Board H.15 10y minus 2y CMT (percentage points) to full model for positive 20 only, matched masks for all controls. Starts June 1976, reserve through 1979 for initial training, discovery 1980–89. Take exact seventh preceding US market session, both rates status A, no fills. Conservative retrospective delay for historically weekly releases, no verified release timestamps.

Controls first: expanding training mean (Jeffreys binary), empirical quantiles, then single log volatility for E1 and distributions, 63-session momentum for sign and mean. Full model adds joint information on persistence, asymmetric risk, time underwater and size rotation as possible proxies for slow adjustment and financing constraints. Inputs through t:
- 20,63,252 sums of daily market log returns, fraction of last 63 daily returns positive, latest 20 sum minus previous 20.
- Log 20-session RMS of daily log returns and log RMS of negative part (floor 1e-6 before logs).
- Fraction below trailing 252-close high, sessions since most recent such peak, 63-session Hi minus Lo cumulative log return.
- E1 also uses latest weekly E1 label matured strictly before t on complete clock. Drop unavailable histories.

Standardize on training only (population SD, constant scale 1). Fixed ridge mean loss plus .1 times half squared slopes, free intercept. Logistic for probabilities (clip [.01,.99] for scores), linear for means. Distribution uses ridge location plus training residual quantiles scaled by ratio of current to training-row RMS (standardize residuals by own RMS then multiply quantiles by current RMS). No tuning, regime fits or selection. Compare full to single, slope to matched full, also require beating every simpler control. All 11 reported regardless of discovery sign to measure replication without screening.

## Support before scoring

Audit all clocks first. E1 Phase 2B overlapping and nearby-hit groups ≥20 and ≥30 disjoint quiet blocks in EACH modern evaluation partition. Underpowered panels descriptive only. Returns need ≥50 greedy nonoverlapping windows per partition and ≥20 of each sign among those for binary claims. Report nominal and nonoverlap equivalent (not independent IID count). Secondary Hi minus Lo compounded 20-session means by trend sign, no claim. Separately segment each era at first ≥15% fall from running peak, reset on ≥20% trough rally, compare reset at full peak regain. Record recovery to original peak within 252 sessions of first breach, censor incomplete follow-up. Require ≥8 declines and separately ≥8 fully observed windows across discovery and confirmation, ≥2 each partition for respective descriptions. No recovery fitting or inference.

## Inference and stop

One irrevocable global .05 allocation, equal Bonferroni .05/11 per contrast (also report Holm p). No recycling. One simultaneous two-sided 1−.05/11 percentile interval per paired mean loss gain (reference minus candidate), 19999 draws seed 3103 per comparison. Centered two-sided bootstrap p with plus-one correction. Returns resample contiguous 26 weekly issues (circular blocks, truncate at n). E1 jointly resample whole adverse spans including intersecting windows, union overlapping masks, and separately contiguous quiet runs split into chunks of up to five issues, retain stratum cluster counts, pool by row. Report gains by sign of 63-session momentum. Descriptive calibration logistic intercept/slope, mean gap, AP and log loss for probabilities.

Require ≥2% relative gain against each simpler control in BOTH modern partitions, support, positive confirmation lower bound and adjusted significance, probability slope .5–1.5 and absolute gap ≤.05 in both, mean gain/bootstrap SD ≥3 for mean forecasts. E1 must stay positive deleting each adverse span. Also require positive incremental gain in each modern partition under each separate stress: entry t+2 rebuild, French December 2024 legacy edition rebuild, one extra session input lag (including prior and rates). Early and trend cuts descriptive only. No sensitivity can rescue failure. Stop after this single batch, record all results together. No alpha remaining for this confirmation sample. Stop on leakage or unlogged trial. No wealth tests.
