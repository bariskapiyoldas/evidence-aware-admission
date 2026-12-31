# Evidence-aware admission during network recovery

**When Is Old-Path Capacity Safe to Reuse? Evidence-Aware Admission During Network Recovery**

Barış Kapıyoldaş · Independent Researcher, Türkiye  
Submitted to *IEEE Networking Letters* on 30 December 2026 · [Manuscript status](manuscript/README.md)

A path change can leave traffic queued on the old path. How much capacity can the controller safely reuse before every queue has drained? This repository compares five admission rules using the reports available to a controller at the time of each decision.

[Model](recovery_evidence.py) · [Methods](appendix/methods.md) · [Results](results/) · [Citation](CITATION.cff)

## What the experiment shows

In the nominal run with seed 2027 and a new demand of 20 Gbit/s, waiting for each source to drain separately captured most of the waiting-time reduction. Using quantitative backlog bounds saved a further 0.109 seconds on average. The size of this advantage depends on demand.

| Rule | Admitted out of 1,000 | Cases exceeding capacity | Mean restricted wait (s) |
| --- | ---: | ---: | ---: |
| Selected path confirmation | 1,000 | 707 | 0.000 |
| All sources drained | 997 | 0 | 13.587 |
| Component-wise drain | 1,000 | 0 | 8.093 |
| Validated bound | 1,000 | 0 | 7.984 |
| Unchecked bound | 1,000 | 0 | 7.972 |

[Source table](results/summary-2027.csv) · [Demand sweep](results/headroom-2027.csv)

![Mean restricted wait for three policies as new demand rises from 10 to 40 Gbit/s](figures/headroom.svg)

These are synthetic one-second intervals. A zero exceedance count in this table does not establish safety under other report conditions. Cases without admission contribute the full 24-second horizon to the mean. No router hardware or operational traffic was used.

## Reproduce the results

Run from the repository root with Python 3.12. The model, tests and verification use the standard library. The verification script regenerates each CSV in a temporary directory and compares its SHA-256 digest with the archived record.

```sh
python3 -m unittest -v
python3 verify.py
```

To retain the per-case CSV files locally and render the original PDF plot, run the following commands in a virtual environment.

```sh
for seed in 2027 2028 2029; do python3 recovery_evidence.py --seed "$seed"; done
python3 sensitivity.py
python3 -m pip install matplotlib
python3 plot_results.py
```

## Provenance

The [original experiment archive](https://github.com/bariskapiyoldas/peaceful-routing-protocol/tree/e4233c4e2c9f931f21e1dc0d0f424f9bcf991291/research/evidence-aware-admission-2026-12-30) contains the per-case ZIP files. This standalone package preserves the archived scripts, aggregate CSV files and checksum manifest. It runs without PRP. The related [IETF Internet-Draft](https://datatracker.ietf.org/doc/draft-kapiyoldas-teas-recovery-capacity/) discusses capacity accounting during coordinator handover.

The [Apache License 2.0](LICENSE) covers this research software. The submitted manuscript and IEEE publication files are outside this package.
