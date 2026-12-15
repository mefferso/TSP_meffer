# Short-term funding and C Fund downside risk

**Inconclusive. No advancement.** Registered locally at 5c4fa1d before evaluation. The 2012–21 primary sample has 39 losses across 16 adverse episodes (20 required) and 71 quiet blocks. Joint availability and exclusions at both endpoints retain 410 of 478 issues. Missingness may be informative.

| Setting | Issues | Episodes | Matched NAV minus augmented log loss | Paired 95% interval, 13 issues |
|---|---:|---:|---:|---:|
| Primary |410|16|0.00370|−0.00348 to 0.00978|
| Earlier source |417|16|0.00253|−0.00475 to 0.00851|
| Later entry |409|15|0.00173|−0.00532 to 0.00730|

Each delay changes the eligible panel. Primary log loss fell from 0.34408 to 0.34038 (1.08%, required 2%). Holm p = 0.272. The 26-issue interval spans −0.00311 to 0.01019. Every episode deletion retained a positive gain (minimum 0.00270). All fits converged.

Brier fell from 0.09442 to 0.09319 (1.30% skill, paired difference interval −0.00131 to 0.00323). Average precision fell from 10.75% to 10.15% against 9.51% prevalence. Mean forecast 15.40% overshoots by 5.89 points, exceeding the five-point limit. Calibration slope −0.33 is descriptive with sparse episodes. The original NAV model scored 0.34534 overall and 0.34466 on these dates before matched refitting.

## Source decisions

- Federal Reserve Board [terms](https://www.federalreserve.gov/disclaimer.htm) allow copying and distribution of public-domain Board information unless otherwise indicated. No contrary restriction identified for these Board estimates. Private statistical fitting and aggregate reporting cleared on this basis. [Method](https://www.federalreserve.gov/releases/cp/about.htm) specifies typical one-day lag without guarantee. [Board notices](https://www.federalreserve.gov/feeds/cp.html) document the June 5, 2020 change from 9:45 am to 1 pm Eastern, after noon. Thursday data ordinarily released Friday first qualify Monday. Both endpoints use strict prior-day publication. Exceptions include conservative whole-day exclusions even for some resolved delays. The February 2016 revisions and May 8, 2020 outlier filter removal preclude assuming a stable, unrevised series. No comprehensive timestamp or vintage archive verified. This is conditional historical evidence only.
- Economic Policy Uncertainty project's [daily equity index](https://www.policyuncertainty.com/equity_uncert.html), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), 6,788 days June 2003–2021. Coverage audit only. No defensible historical release bound or vintage chain across the 2013 redesign and correction. Daily timestamps alone cannot establish availability.
- OFR aggregate credit and volatility contributions have 4,681 joint dates over that span. Federal-work notice retains third-party exceptions. Two-business-day lag cannot resolve pre-launch backfill or subsequent methodology changes. See [rights and methodology sources](../phase2c/RIGHTS.md). Neither blocked source entered a fit. No claims of equivalence to options or corporate bond data.

## Reproduction and access

Download [Board XML](https://www.federalreserve.gov/releases/cp/data/FRB_CP_xml.zip) outside the repository. With project dependencies and accepted development NAV installed, run `python -m phase2c_free.run /path/to/cp.zip` then `python -m unittest phase2c_free.test_free`. The extractor streams a full archive but converts rates only for June 2, 2003 through December 31, 2021. Both series start in 1997 per date-only QC. 4,435 joint development dates through December 15, 2021. The normalized development hash stops revised downloads. Exact replay requires the same vintage. No raw inputs committed.

NAV warmup from June 2003, training from 2005, inner validation from 2008, outer scoring 2012–21. No 2022+ inputs, labels, selection or scoring. [Receipts](results/) include both assumed clocks, exclusions, annual fits, predictions, calibration bins, paired scores and deletions. The matching routine specializes the parent implementation to independent CP columns. Verification calls the parent directly.
