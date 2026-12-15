# Phase 2A · Did NAV signals increase compounded wealth?

**No challenger advanced.** Across 14 walk-forward years, holding C turned $10,000 into $43,446. The strongest timing challenger ended at $40,448. Four rotation rules beat the nearly equal-weight control, but all four trailed the frozen 60/20/20 portfolio. Smaller losses during downturns were the clearest benefit.

[Preregistration](PROTOCOL.md) · [Ranked ledger](results/ledger.csv) · [Performance](results/performance.csv) · [Paired contrasts](results/pairs.csv) · [Annual, regime and rolling windows](results/windows.csv) · [Training targets](results/training_targets.csv)

## Common comparison

Returns run from the final 2007 posting close through December 31, 2021. Every portfolio is rebased to $10,000 without resetting its holdings. Earlier sessions from June 2003 supply trailing indicators, and 2005–07 provides the initial exposure estimates. The 14 calendar-year folds share history. Prior Phase 1 results were known, so these are exploratory development comparisons.

| Rule | CAGR | Terminal | Worst drawdown | Mean equity | Trades / blocked |
|---|---:|---:|---:|---:|---:|
| C | 11.06% | $43,446 | −52.49% | 100% | 0 / 0 |
| 60/20/20 | 9.55% | $35,869 | −54.02% | 100% | 168 / 0 |
| 34/33/33 | 8.55% | $31,527 | −55.01% | 100% | 168 / 0 |
| 200-session trend | 10.37% | $39,788 | −19.31% | 78% | 54 / 29 |
| 252-session momentum | 8.60% | $31,763 | −33.83% | 81% | 14 / 0 |
| Faber adaptation | 9.98% | $37,908 | −20.82% | 79% | 20 / 0 |
| GEM-TSP adaptation | 7.07% | $26,036 | −33.83% | 77% | 29 / 0 |
| Multi-horizon winner | 9.15% | $34,054 | −55.78% | 100% | 44 / 0 |
| 21-session volatility | 10.50% | $40,448 | −30.20% | 87% | 90 / 0 |
| Banded daily | 9.72% | $36,631 | −14.50% | 70% | 92 / 3 |
| Monthly graduated | 8.53% | $31,469 | −20.09% | 72% | 117 / 0 |
| Daily graduated | 7.98% | $29,311 | −12.55% | 63% | 616 / 1,560 |
| Budgeted graduated | 8.80% | $32,573 | −12.65% | 68% | 145 / 0 |

## Ranked findings

1. **Rotation cleared one hurdle and failed the other.** The multi-horizon winner led 34/33/33 by 0.60 percentage points annually (paired 95% interval −2.21 to +3.83 pp), but trailed 60/20/20 by 0.41 pp. Removing 2010 changed its lead to −0.16 pp. A second execution session left +0.12 pp, shorter lookbacks +1.36 pp and longer ones −0.05 pp. The remaining rotation edges were +0.25, +0.11 and +0.07 pp. Historical I represents EAFE exposure. The current I benchmark differs.
2. **Volatility alone came closest to C among timing challengers.** The 21-session cap trailed C by 0.57 pp (−5.04 to +3.75 pp), but beat its annually reset exposure comparator by 0.82 pp (−2.98 to +4.77 pp). Its advantage over C was +8.02 pp in 2008–09, −1.31 pp in 2010–19 and −7.62 pp in 2020–21. Excluding the crisis left −2.31 pp. Adding the 21- or 63-session cap to monthly graduated trend reduced CAGR by 0.38 or 0.78 pp respectively versus trend alone.
3. **Trading less helped execution.** The banded rule earned 9.72% against 7.98% for daily graduated. Its 1.88 pp lead over its training-based comparator had a wide interval (−2.57 to +6.30 pp). Mean exposures actually differed, 69.9% versus 62.6%. Without 2008–09 the banded rule lagged C by 5.35 pp. Daily graduated logged 1,560 blocked equity increases including repeat attempts and small drift corrections. The band reduced that count to three and the budget schedule to zero. The positive C-over-G moves missed on the first interval after denied increases summed to about 344.5 percentage points for daily graduated versus 0.9 for banded. These gross sums omit down moves and compounding. They measure repeated exposure gaps, not recoverable wealth or distinct rallies.
4. **Trend mainly reduced drawdowns.** Monthly graduated beat monthly binary (8.53% vs 7.75%) and nearly cleared the 0.50 pp matched hurdle (+0.48 pp), yet trailed C by 2.53 pp. Three-month C-over-G had the highest CAGR of the four single horizons at 9.04%. All 14 timing or sizing challengers met the drawdown-only classification. The four pure rotations were rejected. Both required components failed, so the combined trial was skipped.

![Annualized differences and bootstrap intervals](results/intervals.png)

All 18 primary intervals span zero. Every Holm-adjusted p-value is 1.00 across the reserved family of 19. The 5,000 paired moving-block resamples preserve local dependence over 63 sessions and condition on the observed portfolio paths. They cannot create independent crises or quantify all model uncertainty. Removing the best year is an attribution check, not an alternative trading history.

![Rolling five-year differences](results/rolling.png)

The ten overlapping five-year windows are descriptive. For example, the 21-session volatility rule beat C only in the window ending 2012. The window ending 2013 already excluded 2008.

## Interpretation and next research

Execution assumes the prior NAV is usable before next-session noon Eastern. Direct historical timestamp validation remains incomplete. Training matches are fixed C/G targets for each coming year using expanding prior observations with a five-session embargo. They drift between monthly trades and can differ materially from realized strategy exposure. No supervised labels or fitted predictors were used. The C/G comparisons also cannot isolate international exposure in GEM. No annualized advantage here establishes predictive skill.

For Phase 2B, preregister one downside forecast against an expanding base rate and measure calibration before adding portfolio rules. Separately test reentry after large declines with episode-level uncertainty, quota-aware execution and explicit missed-rebound costs. Keep these questions separate from the return claim. The present results provide no reason to expand the rotation search or release the quarantine.

## Reproduction and output guide

Use Python 3.12 with the root requirements. In a fresh directory copy the root Python files, experiment.json, results.csv, phase2a/ and the existing verified development/CSIG.csv. Leave the archive cache behind. From that directory run:

```sh
python -m phase2a.run
python -m unittest -v
sha256sum results.csv
```

The preregistration commit was 19136d8. The frozen six-row SHA-256 is fd5ee50bd57205b0dedfaf6b6dbbd9aa66ca2fb070577a0b5e94cd568d2b44b6. No rule or hypothesis changed after inspection. A clean test invocation exposed a missing cache directory assumption. The reference test now writes temporary ledgers to its own directory.

- **performance.csv** contains every executed path. Base has 12 controls, 18 challengers and 19 annual matches on both windows. Delay has 18 challengers plus two primary benchmarks. Short and long have 18 challengers each. Matches start in C for the training years. Full-window results are descriptive. The primary period uses 2008 start rows.
- **ledger.csv** ranks challenger differences against C or equal. Secondary means the matching C/G rule or mixed for rotation. Short, long, delay, no_best and no_crisis are annual growth differences. The reserved unrun combination carries p=1 for correction. **pairs.csv** gives additional paired intervals without confirmatory claims. **windows.csv** uses calendar-year endpoints and **training_targets.csv** reports integer C percentages.
- Returns, exposures and differences are fractions. Terminal values are dollars. Underwater counts consecutive posting sessions below the running peak. Sharpe and Sortino use zero hurdles unless suffixed G. Denied is the subset of blocked orders requesting more equity. Missed sums prior G weight times positive C-minus-G daily returns when C began below its running peak since 2005. Missed_after_denial further requires a denial at the preceding close.
