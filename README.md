# Evidence-Aware Admission During Network Recovery

**[Barış Kapıyoldaş](https://github.com/bariskapiyoldas)** · Author and Developer  
Independent Researcher · Türkiye

[Reference implementation](recovery_evidence.py) · [Experimental methods](appendix/methods.md) · [Results](results/) · [Reproduction instructions](#6-reproducibility) · [Citation](CITATION.cff)

## Abstract

An ingress can select a new path while packets on the old path still consume link capacity. A controller that immediately releases the old reservation risks overloading the link. Waiting for every queue to drain can delay recovery even when enough capacity is available.

This document describes an admission rule that bounds the remaining traffic from each source using evidence available to the controller. It compares five policies in a discrete-time model and examines how delayed, incomplete, or misattributed reports affect admission decisions.

## Status of This Document

This repository accompanies the manuscript *When Is Old-Path Capacity Safe to Reuse? Evidence-Aware Admission During Network Recovery*, submitted to *IEEE Networking Letters* on 30 December 2026. See the [manuscript record](manuscript/README.md) for its publication status.

This document describes a research model and its implementation. It defines no protocol extensions or interoperability requirements.

## 1. Scope and Terminology

The model considers one protected link, two sources of residual traffic, and one new demand. Each accounting interval lasts one second. All rates refer to offered traffic on the same link over the same interval.

- **Residual traffic** consists of packets admitted to the old path that can still reach the protected link.
- **Cessation evidence** establishes the time from which no further packets can enter the old traffic aggregate.
- **Residual bound** is an upper limit on the rate at which old traffic can reach the link during an interval.
- **Restricted wait** is the time to first admission, capped at the 24-second observation horizon. A case without admission contributes 24 seconds.

## 2. Admission Procedure

Let `C` denote usable link capacity, `B` the background load bound, `N` the new demand, and `U` the aggregate residual bound. The controller admits the new demand when

```text
B + U + N ≤ C
```

### 2.1. Establishing the Residual Bound

1. Retain each source's full service cap until the controller receives evidence that injection has stopped.
2. Check the source, recovery generation, link, authentication status, and observation and delivery times of each report.
3. For each source, use the smallest valid backlog bound observed since cessation. Limit its contribution to the amount it can serve in one interval. Retain the full cap for a source without a valid report.
4. Sum the source contributions and apply the admission test.

The controller can retain an earlier, smaller bound because the model excludes further injection after confirmed cessation. If an earlier command can resume injection, that assumption no longer holds.

### 2.2. Worked Example

A 100 Gbit/s link carries up to 57 Gbit/s of background traffic. A new request needs 20 Gbit/s, leaving 23 Gbit/s for residual traffic. Each old source can contribute up to 19 Gbit/s.

| Evidence available | Residual bound | Total offered load bound | Decision |
| --- | ---: | ---: | --- |
| Neither source has a valid report | 38 Gbit/s | 115 Gbit/s | Defer |
| Source A is bounded at 5 Gbit/s, source B retains its cap | 24 Gbit/s | 101 Gbit/s | Defer |
| Source A is bounded at 4 Gbit/s, source B retains its cap | 23 Gbit/s | 100 Gbit/s | Admit |

The last case permits reuse while both sources may still have packets in flight.

## 3. Policies Under Evaluation

| Policy | Treatment of the old reservation |
| --- | --- |
| Selected path confirmation | Release the entire reservation when the new path is selected. |
| All sources drained | Retain both service caps until both sources report zero backlog. |
| Component-wise drain | Release each source's cap separately when its validated backlog reaches zero. |
| Validated bound | Reduce each source's claim using the procedure in Section 2.1. |
| Unchecked bound | Apply reported reductions without validating generation, scope, or cessation. This is a negative control. |

## 4. Experimental Results

The evaluation covers eight configurations, three random seeds, and 1,000 scenarios per configuration and seed. Each of the 24,000 scenario configurations is evaluated under all five policies. The policies share workload traces for paired comparisons.

### 4.1. Nominal Conditions

The following results use seed 2027 and a new demand of 20 Gbit/s. A case counts as an exceedance if offered traffic exceeds capacity in at least one interval.

| Rule | Admitted out of 1,000 | Cases exceeding capacity | Mean restricted wait (s) |
| --- | ---: | ---: | ---: |
| Selected path confirmation | 1,000 | 707 | 0.000 |
| All sources drained | 997 | 0 | 13.587 |
| Component-wise drain | 1,000 | 0 | 8.093 |
| Validated bound | 1,000 | 0 | 7.984 |
| Unchecked bound | 1,000 | 0 | 7.972 |

Component-wise drain reduced the mean restricted wait by 5.494 seconds relative to waiting for both sources. Quantitative bounds reduced it by a further 0.109 seconds. The additional reduction varied with the new demand.

[Source table](results/summary-2027.csv) · [Demand sweep](results/headroom-2027.csv)

![Mean restricted wait for three policies as new demand rises from 10 to 40 Gbit/s](figures/headroom.svg)

### 4.2. Reports from an Earlier Generation

In the [stale-generation experiment](results/summary-2027.csv) with the same seed, the unchecked policy exceeded capacity in 707 of 1,000 cases. The validated policy recorded zero exceedances. The nominal results alone would have concealed this difference.

## 5. Security Considerations and Limitations

The simulator represents authentication and cessation as trusted inputs. A false backlog report or an incorrect cessation time can invalidate a bound. A deployment would need to establish report provenance and protect the association between an observation, its source, and the recovery operation.

The experiments use synthetic traffic. One-second averages cannot establish safety against shorter bursts, queue overflow, or packet loss. The results do not measure router performance.

## 6. Reproducibility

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

## 7. Related Work and Attribution

The [original experiment archive](https://github.com/bariskapiyoldas/peaceful-routing-protocol/tree/e4233c4e2c9f931f21e1dc0d0f424f9bcf991291/research/evidence-aware-admission-2026-12-30) contains the per-case ZIP files. This standalone package preserves the archived scripts, aggregate CSV files and checksum manifest. It runs without PRP. The related [IETF Internet-Draft](https://datatracker.ietf.org/doc/draft-kapiyoldas-teas-recovery-capacity/) discusses capacity accounting during coordinator handover.

The [Apache License 2.0](LICENSE) covers this research software. The submitted manuscript and IEEE publication files are outside this package.
