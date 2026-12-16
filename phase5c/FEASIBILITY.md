# Phase 5C | Prescore support and power

**Recommendation.** Defer historical scoring pending independent review. The fixed design has an estimated 32.3% chance in the base scenario and 24.5% in the stress scenario of clearing the practical floor when the true slope is +25 bp per +1 percentage point of trailing C return. Both fall short of the prespecified 80% planning target. This estimate covers the primary gate alone. Passing the full screen also requires positive direction under the extra posting delay.

## Calendar and nuisance estimates

| Item | Verified planning value |
| --- | ---: |
| Development posting dates, June 2003–December 2021 | 4,645 |
| Eligible pilot windows, 2005–11 | 174 |
| Evaluation windows, 2012–21, calendar upper bound | 249 |
| Grid origins omitted for crossing the period boundary or cutoff | 2 |
| Pilot correlation of trailing five-session C and S returns | 0.9636 |
| Pilot unconditional spread standard deviation | 135.1 bp |

The calendar supports evaluation signals from January 3, 2012 through December 7, 2021 and final maturity on December 21, 2021. Numeric NAV values were decoded only through 2011 for this planning exercise. The 2012–21 count uses posting dates alone, so incomplete or undefined features could reduce it at execution. The pilot correlation leaves limited independent variation for estimating the C slope after controlling for S. No historical pilot association between a feature and its future outcome was fitted or scored.

## Synthetic planning receipt

For each scenario, 4,000 trajectories independently resampled feature blocks and blocks of pooled-centered 2005–11 spreads. The hypothetical slope was injected into those synthetic data. Each probability is for the lower endpoint of the registered 95% interval reaching the +10 bp practical floor. Square brackets give the 95% Wilson interval for Monte Carlo error only.

| Injected slope, bp per +1 pp of C | Base gate probability | Stress gate probability |
| ---: | ---: | ---: |
| 0 | 0.28% [0.15%, 0.49%] | 0.48% [0.30%, 0.74%] |
| +10 | 3.03% [2.54%, 3.60%] | 3.70% [3.16%, 4.33%] |
| +25 | 32.30% [30.87%, 33.77%] | 24.45% [23.14%, 25.81%] |

The median 95% interval half-width is 19.53 bp in the base scenario and 24.45 bp in the stress scenario. The base uses six-origin blocks and the stress case uses 12-origin blocks and 25% larger spread noise. Independently drawing the historical feature and spread blocks preserves their separate short-run dependence while deliberately removing any observed feature-to-outcome association. It neither preserves conditional heteroskedasticity tied to those features nor guarantees that later development regimes resemble the pilot. Simulated pass rates describe these assumptions and do not establish predictive skill. [Machine-readable receipt](feasibility.json)

## Reproduction and review

The protocol and simulation were committed before feasibility calculation. The implementation was checked on synthetic arrays against the full matrix HAC formula. The date test verified the posting offsets, cutoff and disjoint origin grid. With the already verified development artifact available, run from the repository root.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m phase5c.plan development/CSIG.csv
```

Muse's Phase 5B design supplied the diffusion premise and the warning about posting delays and transfer limits. Dom's separate Phase 5B assessment was unavailable in the accessible project sources during preparation. Independent review should identify that assessment and specify any changes before this protocol can be accepted. [Muse's Phase 5B design](https://github.com/mefferso/TSP_meffer/blob/3a5f075e5db7eb1de5432f0ed14e8982491d3820/research/phase5b/DESIGN.md)
