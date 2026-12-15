# Phase 2C · readiness and source decision

**External skill remains untested.** None of the four registered comparisons has permission for its original source workflow. Zero historical external fits. No effect ranking, calibration curves, paired intervals or external forecast receipts exist. The previous NAV-only result is inconclusive. These are rights and feasibility findings only.

[Rights, coverage audit and vendor checklist](RIGHTS.md) · [Preregistration 4c81dd9](PROTOCOL.md) · [Manifest](manifest.json) · [12 planned panels](calendar_budget.csv)

| Family | Blocker | Possible first training rows | Possible primary evaluation |
|---|---|---:|---:|
| A · VIX level | Cboe | 355 | 478 |
| B · Credit level and change | FRED and Moody’s | 355 | 478 |
| C · Level plus credit | Both | 355 | 478 |
| D · Term given level | Cboe | 114 | 478 |

The calendar calculation assumes every expected observation exists. The initial D training history begins September 21, 2009. An extra source-session lag cuts it to 113 rows. An extra execution session leaves up to 477 scored issues in each family. The independent source reports are [Dom](https://github.com/mefferso/TSP_meffer/tree/023217638ce1a1854c33e292937a5dd9bb8a8bad/research/phase-2c) and [Muse](https://github.com/mefferso/TSP_meffer/blob/bc9bd527c1035af6104497e098b7e89ea093c0ec/phase2c/INTEGRATION_SPEC.md). Source hashes and counts are inherited QC references, not evidence of acquisition here.

On the complete [Phase 2B reference](../phase2b/results/scores.csv), mean probability was 16.01% versus 9.62% observed, Brier .09512, log loss .34534 and AP .11098. With identical evaluation dates the same labels would still yield 16 episodes and 74 quiet blocks, below the required 20 episodes. Missingness could split clusters artificially. Do not interpret that as new market evidence or tune exclusions to increase support.

**Priority.** Establish time-of-release and correction evidence for the free Fed commercial-paper pair, then seek the catalog confirmations in the rights memo if preserving the original economic constructs is essential. News uncertainty and OFR aggregates are separate retrospective questions. Any substitution requires a distinct approved protocol. No proxy was used to rescue the locked comparisons.

## Reproduction and controls

Use the root requirements in an isolated checkout with only the approved development artifact. Run `python -m phase2c.plan` to reproduce the calendar table and `python -m unittest -v` for regression checks. The independent calendar libraries are proxies. XNYS matches Dom's 4,681 valid sessions across the NAV span after excluding the June 2004 closure. Options calendars can list Good Fridays without an index close. SIFMA_US is an expected bond schedule pending reconciliation against authorized source prints. An off-calendar print halts integration. A missing expected observation produces an explicit exclusion. No automatic fallback.

The private runner fails closed before external requests or model fitting. Documentary clearance must be reviewed for each channel before changing the manifest status and recording a review ID. Editing a flag cannot create legal permission. Only for cleared original channels, `python -m phase2c.sources VIX VIX3M BAA10Y AAA10Y` prepares private normalized inputs and retrieval hashes in an acquisition workspace. Pass only development files and private sidecars into isolated research. `python -m phase2c.run` processes cleared families and writes private receipts, matched fits, case exclusions, episode deletions, Holm decisions, paired intervals and charts under private2c/results. No automatic publication. Provider changes need new adapters and review.

Seven new synthetic tests exercise refusal before I/O, calendar gaps, paired legs, launch dates, independent change endpoints, matched folds, multiplicity, support and chart generation. These checks cannot validate unavailable provider payloads or prove publication times. Historical integration and external verification remain pending.
