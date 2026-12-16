# Phase 3B | Locked C/S development results

**Neither experiment passed.** The weekly interaction was negative, and the monthly tilt added only 0.33 bp/year over monthly 50/50 C/S at the primary clock and lost ground when delayed one extra posting session. The registered specification does not advance. All historical TSP evidence through 2021 is development evidence. The January 2022 onward quarantine remains in force.

## A. Weekly predictive transfer

The estimated interaction is the 20-session C-minus-S spread after nonpositive 63-session C momentum minus the spread after positive momentum. The percentage-point spreads below are shown in basis points.

| Clock or schedule | Nonpositive / positive windows | Nonpositive mean | Positive mean | Interaction |
| --- | ---: | ---: | ---: | ---: |
| Next posting close | 194 / 532 | −22.60 bp | −2.18 bp | **−20.42 bp** |
| Extra posting session | 194 / 532 | −20.43 bp | −5.08 bp | −15.35 bp |
| Greedy disjoint, primary clock | 45 / 108 | −33.78 bp | +5.95 bp | −39.73 bp |
| Fixed-origin disjoint, primary clock | 39 / 107 | −21.78 bp | −8.17 bp | −13.61 bp |

The primary 95% paired moving-block interval was **−89.97 to +57.55 bp** at 26 weeks, and **−89.13 to +48.48 bp** at 52 weeks. All 19,999 draws were defined at each block length. The primary effect missed the +25 bp floor, and both intervals include zero and the practical floor. The gate failure does not establish a precisely estimated negative effect.

Nonpositive and positive momentum accounted for 26.72% and 73.28% of primary origins. There were 31 total runs in each state. The greedy disjoint sample covered 22 and 24 runs across 11 and 14 origin years, respectively. The largest disjoint run shares were 20.00% and 12.96%. All support gates passed. Every leave-one-origin-year-out estimate was negative (−35.93 to −7.23 bp), with 2015 the most influential deletion. Every leave-one-state-run-out estimate was also negative (−33.07 to −7.29 bp). The fixed-origin and extra-delay direction gates failed.

Primary origins ran from January 7, 2008 to November 29, 2021, entries from January 8, 2008 to November 30, 2021, and maturities from February 6, 2008 to December 29, 2021. The [aggregate receipt](results/results.json) includes C and S means separately, exact date ranges for both clocks, state-run durations, nominal and disjoint support, every year-deletion estimate and each individual gate.

## B. Monthly portfolio implementation

Primary results use continuous portfolios rebased to $10,000 at the last 2007 close. CAGR annualizes the ratio of closing wealth to opening wealth over elapsed calendar days using 365.2425 days per year. The opening close supplies the starting wealth, and its incoming return belongs to the preceding period. Rally capture compounds returns over the 114 positive months for that clock's monthly 50/50 benchmark. Drawdown is signed.

| Portfolio | CAGR | Max drawdown | Rally capture | Terminal wealth |
| --- | ---: | ---: | ---: | ---: |
| Fixed monthly tilt | 11.040% | −52.85% | 99.30% | $43,332 |
| Monthly 50/50 C/S | 11.037% | −53.30% | 100.00% | $43,314 |
| Causal exposure match | 11.002% | −53.36% | 101.99% | $43,122 |
| C buy and hold | 11.061% | −52.49% | 74.21% | $43,446 |
| S buy and hold | 10.824% | −54.87% | 132.49% | $42,163 |

The primary tilt gained **+0.33 bp/year in CAGR** versus 50/50 against a +25 bp/year requirement, and **+3.85 bp/year** versus the exposure match. Annualized log growth relative to the exposure match was **+3.47 bp/year**, with a 95% paired interval of **−39.98 to +48.51 bp/year** from 9,999 draws. The tilt passed the positive exposure-match point estimate, drawdown and rally-capture gates. It failed the 50/50 CAGR floor, the paired lower-bound gate and the extra-delay direction gate.

| Portfolio with extra posting session | CAGR | Max drawdown | Rally capture | Terminal wealth |
| --- | ---: | ---: | ---: | ---: |
| Fixed monthly tilt | 10.980% | −53.03% | 98.85% | $43,005 |
| Monthly 50/50 C/S | 11.049% | −53.28% | 100.00% | $43,377 |
| Causal exposure match | 11.021% | −53.34% | 102.09% | $43,225 |
| C buy and hold | 11.061% | −52.49% | 74.14% | $43,446 |
| S buy and hold | 10.824% | −54.87% | 132.35% | $42,163 |

At the extra-delay clock, the tilt trailed by **6.83 bp/year in CAGR** versus 50/50 and **4.03 bp/year** versus the exposure match.

In 2008–21, all 168 orders filled for each of the three monthly portfolios under either clock, with zero denied, no-op or out-of-range orders. The standard clock filled after one posting session and the replay after two. The primary tilt's average opening S exposure was 54.59%, versus 53.69% for its causal match. One-way turnover over the period was 689.76% of account value for the tilt, 72.50% for monthly 50/50 and 76.40% for the exposure match, summing trade fractions at each fill. These executions use the registered historical posting assumptions and do not establish actual historical NAV availability timestamps. The [aggregate receipt](results/results.json) includes initiation-period results, both clocks' full execution statistics, annual matched targets and all portfolio gates.

![Monthly cumulative wealth at both posting clocks](results/wealth.png)

[Primary monthly curve data](results/wealth_primary.csv) · [Extra-session monthly curve data](results/wealth_extra_session.csv)

## Execution record

Protocol `337aa69ae50a7a20be08300544f782bfa0e219f9`, registry planning `58d516ffe1ac00a29d83c15177913172a18621dc` and implementation `0b2265adde5440455b75c6430a039420b73466af` preceded one locked historical run. The verified private development artifact was the sole data input. Its SHA-256, dependency versions and result values are in the machine-readable receipt. A synthetic end-to-end check exercised publication without historical inputs. The regression suite passed 54 tests with zero skips. No registry activation, new predictors, threshold changes or reruns. Cost was $0.

Issue #14 corrected primary-period CAGR and its derived comparisons for all five portfolios at both posting clocks using the sealed wealth endpoints. The 2005–07 initialization CAGRs already agree with the endpoint calculation. The revised values produce the same gate outcomes. Forecast diagnostics, portfolio orders, wealth curves, paired intervals and the trial budget retain the original run's values. The remediation regression suite passed 55 tests with zero skips, including a synthetic check that changes only the incoming return at the rebasing close. [Issue #14](https://github.com/mefferso/TSP_meffer/issues/14) · [Original sealed receipt](https://github.com/mefferso/TSP_meffer/blob/fe86195f69cc3eaf35b9ec16e142fbe72f621503/phase3b/results/results.json)

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest -q
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m phase3b.run <new-output-dir>
```

The experimental command is recorded for independent acceptance. The committed report includes aggregate data only.
