# Phase 3B prospective registry planning receipt

**Decision.** Defer activation. None of the tested horizons meets the joint 80% probability and 25 bp precision requirements in both planning scenarios. The January 2022 onward quarantine remains in force.

The verified development artifact supplied 726 eligible weekly origins, from ISO weeks beginning 2008-01-07 through 2021-11-29. Of those, 194 (26.7%) were in the nonpositive momentum state, in 31 runs. The pooled 20-session C-minus-S spread standard deviation was 234.6 bp. The simulation sampled the state sequence and pooled-centered spreads independently in chronological blocks. The simulated interaction was fixed at 50 bp. No historical conditional spread, predictive skill or portfolio outcome was calculated.

| Horizon | Support probability, base | Support probability, stress | 95% half-width, base | 95% half-width, stress | Joint pass probability, base | Joint pass probability, stress |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 years | 0.00% | 0.00% | 121.2 bp | 156.1 bp | 0.00% | 0.00% |
| 10 years | 32.72% | 31.30% | 82.7 bp | 108.1 bp | 6.95% | 2.93% |
| 15 years | 91.73% | 89.70% | 68.1 bp | 84.2 bp | 26.27% | 17.57% |
| 20 years | 99.82% | 99.58% | 58.8 bp | 74.7 bp | 33.45% | 25.20% |
| 25 years | 100.00% | 100.00% | 50.5 bp | 66.6 bp | 48.68% | 29.63% |
| 30 years | 100.00% | 100.00% | 47.6 bp | 60.3 bp | 53.08% | 35.75% |
| 35 years | 100.00% | 100.00% | 44.3 bp | 56.2 bp | 59.58% | 42.88% |
| 40 years | 100.00% | 100.00% | 40.4 bp | 50.5 bp | 63.92% | 45.42% |

The fixed five-week spacing used as the planning support proxy yields only 52 total disjoint slots in five years, below the combined 60-window floor even before accounting for the regime imbalance. At 40 years the simulated support floor is readily met, but sampling uncertainty still exceeds the precision target and the joint passing probability remains below 80%. These numbers do not account for missed forecasts, future distribution shifts or failure of the registered influence checks.

Reproduced with CPython 3.12.14, NumPy 2.3.5 and pandas 2.2.3 from the repository root, with the verified development artifact supplied as the sole data input.

```sh
OPENBLAS_NUM_THREADS=1 python -m phase3b.plan_registry development/CSIG.csv
```

[Prespecified analysis and activation requirements](PROTOCOL.md)
