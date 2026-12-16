# Phase 4B | Locked JST R6 valuation research results

**The five-year result is inconclusive.** Valuation concordance was 0.5482 versus 0.5459 for the expanding own-country return benchmark. The paired improvement was **+0.0023** concordance points. Its 95% calendar-block interval was **-0.1014 to +0.1064** and spans both zero and the registered +0.05 practical floor. The experiment met the support floors of 12 windows and six nonempty blocks. The lower bound fell short of +0.05 and the upper bound did not rule it out. There is no advancement.

## Scores and coverage

Means weight calendar windows equally after giving each unordered country pair equal weight within its window. Forecast ties and outcome ties earn 0.5. The constant no-ranking reference is 0.5 in every eligible window.

| Panel | Scored / scheduled windows | Matched country-windows | Unordered pairs | Valuation | Own history | No ranking | Valuation − own history |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary five-year R6 | 14 / 14 | 215 | 1,549 | 0.5482 | 0.5459 | 0.5000 | +0.0023 |
| Original forecasts on strict intersection | 14 / 14 | 213 | 1,519 | 0.5397 | 0.5415 | 0.5000 | -0.0019 |
| Rebuilt closure-exclusion forecasts | 14 / 14 | 213 | 1,519 | 0.5410 | 0.5332 | 0.5000 | +0.0078 |
| Ten-year R6, descriptive | 13 / 13 | 199 | 1,429 | 0.5695 | 0.5754 | 0.5000 | -0.0059 |

No scheduled origin was omitted in an R6 panel. The 14 primary outcome windows are nonoverlapping, from returns in 1947–51 through 2012–16. The bootstrap drew whole fixed ten-year blocks with replacement, with two scored windows in each of seven blocks. Its 19,999 draws used NumPy seed 42006. Simultaneous cross-country observations remain within each window. Seven time blocks leave the interval sensitive to any dependence lasting beyond the block length. Neither the country-window count nor the pair count measures independent information.

## Primary windows and deletion sensitivity

| Origin | Outcome ends | Countries | Pairs | Valuation | Own history | Difference | Difference omitting this origin |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1946 | 1951 | 13 | 78 | 0.3205 | 0.6154 | -0.2949 | +0.0252 |
| 1951 | 1956 | 14 | 91 | 0.6264 | 0.4945 | +0.1319 | -0.0077 |
| 1956 | 1961 | 15 | 105 | 0.5810 | 0.7143 | -0.1333 | +0.0127 |
| 1961 | 1966 | 16 | 120 | 0.6500 | 0.5500 | +0.1000 | -0.0052 |
| 1966 | 1971 | 16 | 120 | 0.5667 | 0.6083 | -0.0417 | +0.0057 |
| 1971 | 1976 | 16 | 120 | 0.5833 | 0.6750 | -0.0917 | +0.0095 |
| 1976 | 1981 | 16 | 120 | 0.5750 | 0.5583 | +0.0167 | +0.0012 |
| 1981 | 1986 | 16 | 120 | 0.6083 | 0.5250 | +0.0833 | -0.0039 |
| 1986 | 1991 | 16 | 120 | 0.5333 | 0.4333 | +0.1000 | -0.0052 |
| 1991 | 1996 | 15 | 105 | 0.7048 | 0.4857 | +0.2190 | -0.0144 |
| 1996 | 2001 | 15 | 105 | 0.4571 | 0.4476 | +0.0095 | +0.0017 |
| 2001 | 2006 | 15 | 105 | 0.7524 | 0.3524 | +0.4000 | -0.0283 |
| 2006 | 2011 | 16 | 120 | 0.4333 | 0.6333 | -0.2000 | +0.0179 |
| 2011 | 2016 | 16 | 120 | 0.2833 | 0.5500 | -0.2667 | +0.0230 |

Leave-one-window-out differences range from -0.0283 to +0.0252. The sign reverses after omitting any one of 1951, 1961, 1981, 1986, 1991, 2001. These are influence diagnostics for the same trial.

## Closure and edition diagnostics

Among the primary observations, 43 country-windows had a flagged or documented observation in the lagged valuation or its centering history, 55 in a completed benchmark block, and 2 in the future return path. The counts can overlap. The two flagged outcome paths occur at origins 1971 and 1976. Comparing the original and rebuilt forecasts on the strict intersection holds the country pairs fixed. The aggregate paired difference shifts from -0.0019 with the original histories to +0.0078 after removing the flagged or documented observations. The [aggregate receipt](results/results.json) records all closure counts by origin and window scores for both strict-intersection panels.

The ten-year panel uses the same five-year origin grid, so consecutive ten-year outcomes overlap. Its scores and counts are descriptive and carry no interval or advancement gate. The receipt reports every ten-year window.

**R5 outcome sensitivity is unavailable.** Dom declined the archived workbook's provenance before scoring. The acquisition and availability audit remains part of the prescore record. No substitute edition was used. [Independent acceptance](https://github.com/mefferso/TSP_meffer/pull/15#issuecomment-7765834881)

## Execution record

One locked historical trial was reserved and executed at the accepted protocol `108db5a0309ac9295045e33dc439acccb704a60d` and the pre-run implementation commit `8b7bf8d73bcfdbe32035a6bd1e46f4ac1d91deb1`. The sole experiment input was the publisher JST R6 file ending in 2020. The [machine-readable receipt](results/results.json) records the source and prescore hashes, dependency versions, command, trial count, metrics, and gate results. The regression suite passed **66 tests with zero skips**.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest -q
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m phase4b.run ../phase4b-locked-source ../phase4b-locked-receipt
```

This was retrospective mechanism research. The January 2022 onward quarantine remains in force. Cost was $0.

JST source and derived aggregate material are attributed to Jordà, Schularick and Taylor (2017) and Jordà, Knoll, Kuvshinov, Schularick and Taylor (2019). [Data provenance and licence](DATA.md) · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
