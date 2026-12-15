# Phase 2B · Can C and G NAVs improve short-term loss forecasts?

**Inconclusive. Do not advance the augmented model.** Of 478 weekly forecasts, 46 met the loss definition. Overlapping windows collapsed to **16 adverse episodes**, below the 20 required for provisional inference. The augmented model overpredicted risk and scored worse than the reference. The uncertainty still permits both meaningful improvement and deterioration.

[Preregistration](PROTOCOL.md) · [Forecast receipts](results/forecasts.csv) · [Scores](results/scores.csv) · [Counts](results/counts.csv) · [Decision gates](results/decision.csv)

## Primary result

At the first posted close each ISO week, forecast whether any of the 20 closes **after** next-session entry would be at least 5% below that entry. An early hit still takes 20 sessions to mature. Expanding fits began with 2005 history. Annual evaluation ran from 2012 through 2021. Of 522 candidate issues, 40 crossed a year boundary and four lacked complete development outcomes. There were 74 nonoverlapping quiet blocks versus a minimum of 30. The episode count is a dependence proxy, not proof of independence.

| Model | Mean risk | Log loss ↓ | Brier ↓ | Skill vs A | Skill vs C | Average precision |
|---|---:|---:|---:|---:|---:|---:|
| A · Expanding rate | 18.84% | .35440 | .09726 | 0.00% | −2.24% | 8.84% |
| B · Mature persistence | 17.47% | .35077 | .09722 | +0.03% | −2.21% | 9.35% |
| V · Volatility alone | 16.08% | .34515 | .09497 | +2.35% | +0.16% | 11.00% |
| C · Persistence + volatility | 16.01% | .34534 | .09512 | +2.19% | 0.00% | 11.10% |
| D · C + spread + distance | 18.60% | .35565 | .09745 | −0.20% | −2.45% | 10.34% |
| Equal A/D blend | 18.72% | .35471 | .09728 | −0.02% | −2.27% | 9.19% |

**Observed prevalence was 9.62%.** D added the 63-session C-minus-G return and distance below the 252-close high. Its log loss rose 2.99% versus C, missing the 2% improvement requirement. Its average precision exceeded prevalence by only 0.72 percentage points and trailed C. V had the lowest point losses, but was a control. There is no promotion path through V or the blend.

![Reliability for the six forecasts](results/reliability.png)

D overpredicted by 8.98 percentage points, breaching the five-point tolerance. The two pooled D bins averaged 17.21% and 22.93% predicted versus 10.50% and 6.90% observed. Joint calibration intercept was −5.09 (95% interval −10.84 to −0.92) and slope −1.88 (−5.33 to +0.97). For C, intercept was −2.36 (−4.62 to −0.92) and slope −0.07 (−1.25 to +0.80). With only 16 episodes versus 40 required for interpretation, these unstable slopes cannot establish a reversed signal. The base rate also overpredicted, so the calibration problem extends beyond D.

[Precision-recall curves](results/precision.png) · [Reliability bins](results/bins.csv)

## Paired uncertainty and influence

| Reference minus augmented loss | Estimate | 95% moving-block interval |
|---|---:|---:|
| Log loss, 13 issues | −.01032 | [−.02867, +.01183] |
| Log loss, 26 issues | −.01032 | [−.02921, +.01335] |
| Brier, 13 issues | −.00233 | [−.00730, +.00378] |
| Log loss, two-session entry, 13 issues | −.00798 | [−.02257, +.01030] |

Positive favors D. Both primary intervals include zero and the practical gain of about +.00691. The delayed panel had 44 positives among 477 forecasts and 15 adverse episodes. Removing each primary episode and every forecast overlapping it left log-loss differences from −.01508 to −.01028. The largest episode (February–April 2020) had seven positive forecasts. Removing its 15 overlapping issues left −.01028. The adverse point result survived deletion, but the study lacks precision for an adequately supported negative conclusion.

![Dependence and leave-one-episode-out checks](results/uncertainty.png)

[All contrasts](results/paired.csv) · [Deletion ledger](results/episodes.csv). The 5,000 paired resamples condition on the original forecasts. They do not recreate independent markets, re-estimate the models or undo the known development history.

## Secondary evidence only

- **10% loss within 60 sessions:** 23 of 391 forecasts, just three adverse episodes and 27 quiet blocks. C/D log losses were .27954/.28164. The disjoint sensitivity retained 31 issues with two events and losses .29309/.30067. The 2008 inner fit lacked positives, so all nine severe-loss model/penalty combinations reverted to A there. No primary fit needed fallback. Inconclusive.
- **Recovery:** five distinct origins across development, one before evaluation and one crossing a year. Of three evaluable episodes, two rebounded first (67%, Wilson 95% interval 21–94%), one fell further (33%, 6–79%), and none reached neither barrier (0%, 0–56%). No regression was fitted. Smoothed empirical vs uniform log loss was 1.252 vs 1.099 and multiclass Brier .794 vs .667. Estimates are too sparse for inference. [Episodes](results/recovery.csv) · [Rates](results/rates.csv) · [Paired episode intervals](results/multiclass.csv)
- **Conditional C-minus-G returns:** empirical, volatility-only and extended central 80% intervals covered 84.94%, 76.57% and 78.03%, with mean widths 9.60, 8.79 and 8.35 percentage points. Extended upper-quantile pinball loss improved from .00579 to .00469 versus empirical, while lower and median losses worsened slightly. Only volatility-only quantiles crossed (2 of 478), sorted as planned. [Quantile receipts](results/quantiles.csv) · [Pinball by level](results/pinball.csv)
- **C beats G by over one percentage point:** 279/478 (58.37%). C/D log losses were .68892/.68895. With positive trailing spread, 208/378 (55.03%) met the threshold and losses were .68867/.68873. No separate fit or strategy.

## Reproduction and limits

Protocol commit f67cc6d and code freeze 33d28d7 preceded evaluation. Use Python 3.12 and the root requirements. In a clean copy of the tracked files place only the approved development/CSIG.csv at its expected path. Run from the repository root.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m phase2b.run
python -m phase2b.charts
python -m unittest -v
```

[Fit ledger](results/fits.csv) contains 468 inner and 120 outer records. Inner rows score each penalty on the indicated year. Outer selection loss pools only inner scores eligible at the outer cutoff. [Split counts](results/splits.csv) separate year crossings from incomplete terminal windows. In the forecasts, t/e/m are zero-based session positions and hit = −1 denotes no event. For favorable returns hit denotes terminal verification. Probabilities are native before scoring clips. Recovery outcome codes −1/0/+1 indicate loss/neither/rebound. No raw NAV files are published.

Only verified development C and G observations entered calculations. Publication before the next posting-session cutoff remains an assumption. The study cannot establish trading utility or prospective performance. Keep the quarantine and stop under the registered trial budget. Any new source, revised model or prospective verification requires a separate protocol.
