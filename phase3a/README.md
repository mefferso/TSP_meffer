# Phase 3A | Historical proxy forecasting

**No advancement.** The single 11-comparison round is closed. No confirmation alpha remains. This study concerns the revised French broad US equity market and a synthetic bill hurdle only. It establishes no causal mechanism, fund performance or allocation recommendation.

## What replicated?

Positive values below are percentage reductions in loss against the reference. Each row uses 20 sessions. Discovery is 1973–89 and confirmation is 1990–2002. The curve uses matched data from 1980 for discovery. The last column is a 99.545% paired interval for the **absolute** confirmation loss reduction, with different units across scoring rules.

| Forecast | Reference | Discovery | Confirmation | Interval |
|---|---|---:|---:|---:|
| Downside probability, Brier | Volatility | +1.05% | +3.94% | −.00227 to .01698 |
| Positive excess probability, Brier | Momentum | −1.55% | +1.85% | −.00256 to .01223 |
| Mean excess, squared error | Momentum | −3.53% | +1.23% | −.000041 to .000096 |
| Excess quantiles, pinball | Volatility | −1.17% | +.93% | −.000032 to .000282 |
| Positive probability with slope, Brier | Full market model | −2.37% | −.24% | −.00200 to .00064 |

**Downside risk warrants the most attention if independent evidence becomes available.** Confirmation Brier scores were .14864 for climatology, .14102 for volatility and .13546 for the joint model. Average precision was .351 against .178 prevalence. The joint model underestimated risk by 2.78 percentage points and its calibration slope of 1.516 exceeded 1.5. Discovery fell short of 2% and its worst episode deletion reversed the gain. The effect was concentrated after flat or negative 63-session momentum (confirmation Brier gain .01587 versus .00056 after positive momentum). Entry delay, later inputs and legacy data retained positive gains in both periods. Early stress also showed +2.30%. These diagnostics cannot overcome uncertainty (Holm p=.772). With 34 and 20 adverse clusters and 116 and 88 quiet blocks, the count gate passed, narrowly in confirmation. This is unresolved incremental skill.

**Return forecasts did not replicate.** All three primary improvements changed sign. Confirmation distribution loss even exceeded climatology by .20%. Five-session results failed the margin. The 60-session distribution interval favored the joint model over volatility, but the comparison failed the centered test, Holm adjustment, discovery sign and climatology checks. Its 517 overlapping confirmation issues yield only 48 disjoint windows. All 60-session findings are underpowered. At 20 sessions the main panels have 814/622 nominal and 187/143 disjoint observations. The slope had 478/620 nominal and 110/143 disjoint observations and worsened both scores. No basis here for more complex models.

![Confirmation reliability by forecast quintile and conditional return quantiles](results/diagnostics.png)

The dashed diagonals indicate perfect calibration. The highest downside quintile substantially underestimated realized risk. In the right panel each group compares average forecast quantiles with empirical quantiles, a descriptive comparison of different summaries.

## Secondary evidence

- Average large minus small 20-session returns following nonpositive momentum were +.57 percentage points in each modern period, versus −.22 and −.09 after positive momentum. Early stress had the same direction. This descriptive relationship might justify independent research. No test or transferable size signal is claimed.
- The 20% rally reset gives five major declines per modern evaluation period. Full recovery within 252 sessions occurred in 2/5 and 2/4 complete windows respectively. Full-peak resets give 2/5 and 2/3. Early counts differ sharply (16 versus four declines). Reset choice, censoring and few recoveries preclude reliable recovery modeling.

## Evidence and reproduction

[Registration](PROTOCOL.md) df42cba → [support audit](AUDIT.md) b1fc189 → implementation fa457e5 → simultaneous results 04ca8f2. [Ledger](results/ledger.csv) records every gate, with inapplicable checks marked true. [Contrasts](results/contrasts.csv) report reference minus challenger, including trend cuts and stresses. [Scores](results/scores.csv) give controls and calibration. Only core confirmation spends alpha. Stress panels are descriptive. Effective counts measure disjoint windows, not statistical independence. Episode resampling conditions on adverse and quiet cluster counts. Only 20 confirmation episodes make extreme interval endpoints imprecise.

From repository root install requirements.txt and use the following commands to reproduce the frozen run on identical archives. Do not use reruns to select models.

```sh
python -m phase3a.data
python -m unittest -q phase3a.test_proxy
OPENBLAS_NUM_THREADS=1 python -m phase3a.run
python -m phase3a.charts
```

[Dom's investigation](https://github.com/mefferso/TSP_meffer/tree/08cebd6038e8e383a164ee4a81caee9e9fca769b/research/phase-2d) supplied the parser subset and [pins](pins.json). [Muse's design](https://github.com/mefferso/TSP_meffer/blob/e2dd73b8/research/phase2d/RESEARCH_PROPOSAL.md) informed the sequence. Lead's dates supersede earlier proposed splits. No cost. Use only trusted local private3a files. Changed live ZIPs fail closed and require the original private snapshots. [Kenneth R. French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) permits academic-style research and summaries, prohibits redistribution. Keep archives, panels and individual predictions private. [Board](https://www.federalreserve.gov/disclaimer.htm) published H.15 Treasury estimates are public domain absent contrary indication. No third-party credit or options series or FRED inputs.

The current and December 2024 editions reflect historical revisions, changing listing universes, delisting conventions and market structure. Early trading weeks were longer. Neither release timestamps nor investability are established. Archive downloads and byte hashes cover full files, but numeric parsing stops at December 2002. No post-2002 proxy outcomes, TSP transfer, strategy optimization or 2022+ evaluation. Prior TSP development evidence is already known.
