# When Is Old-Path Capacity Safe to Reuse? Evidence-Aware Admission During Network Recovery

**[Barış Kapıyoldaş](https://github.com/bariskapiyoldas)** · Author and Developer  
Independent Researcher, Türkiye · [ORCID 0009-0007-5217-6138](https://orcid.org/0009-0007-5217-6138) · <kapiyoldas.baris@gmail.com>

> Edited web edition · [Original article text](https://github.com/bariskapiyoldas/evidence-aware-admission/blob/8d564da2a2411a32bd2cb6d923d74c8468c30078/README.md) · Submitted to *IEEE Networking Letters* on 30 December 2026.  
> [Code](recovery_evidence.py) · [Data](results/) · [Reproduction instructions](REPRODUCIBILITY.md) · [Software citation](CITATION.cff)

## Abstract

A router can confirm a path change while packets on the old path still occupy capacity. This article examines when a recovery coordinator can safely admit a new demand using delayed reports of the remaining backlog. Once all sources have stopped accepting new traffic, a conservative backlog estimate and an enforced rate cap bound each source’s future contribution, even if reports arrive out of order.

The simulation compared five admission policies across 24,000 synthetic scenario configurations. In the nominal experiment, confirming that individual sources had drained reduced mean restricted waiting time from 13.587 to 8.093 seconds. Quantitative backlog bounds reduced it further to 7.984 seconds. The additional benefit depended on the capacity available for residual traffic. When the controller could not establish that injection had stopped, all three validated policies deferred admission throughout the observation period.

**Index Terms** — Traffic engineering, network recovery, admission control, telemetry, capacity accounting, consistent network updates.

## I. Introduction

Consider a 100 Gbit/s link carrying 57 Gbit/s of continuing traffic and up to 38 Gbit/s from a flow that is moving to another path. A new request needs 20 Gbit/s. Once the ingress acknowledges the path change, the apparent load after admission is 77 Gbit/s. If packets from the old flow still reach the link at the previous rate, the offered load can reach 115 Gbit/s.

For a traffic engineering (TE) coordinator taking over during recovery, the decision turns on the 23 Gbit/s left after accounting for continuing traffic and the new request. The coordinator can admit as soon as it can establish that residual traffic will stay within that margin. Waiting for every queue to empty may postpone admission unnecessarily.

A sufficient condition for admission follows from two properties of the residual sources. Their backlogs cannot grow after injection stops, and each source has an enforced rate cap. A discrete-time simulation evaluates this condition. The controller sees only reports that have arrived by the time it makes a decision. The simulator uses the underlying queues to assess that decision.

The comparison includes two ways of confirming drain. One waits for all sources to empty. The other releases each source’s claim separately. Comparing quantitative bounds with the second policy isolates the benefit of knowing how much traffic remains. Additional experiments examine missing observations, reports from the wrong generation or link, and uncertainty about whether injection has stopped.

## II. Related Work

RSVP-TE specifies resource reservation and make-before-break behavior [1]. Stateful PCEP supports LSP delegation and synchronization [2], [3]. A coordinator can use this state to reconstruct who controls an LSP and which resources it reserves. Inferring a bound on traffic still in flight requires additional assumptions about the implementation.

Reitblatt *et al.* [4] distinguish per-packet and per-flow consistency during network updates. SWAN [5] reserves spare capacity to accommodate uncertainty in update order. Dionysus [6] schedules updates dynamically as their dependencies are resolved. Foerster *et al.* [7] review the trade-offs between consistency, speed and cost. The experiment isolates one decision within an update sequence. It measures when a controller can reduce an existing claim, leaving end-to-end scheduling outside the comparison.

Zhao and Zhang [8] address outstanding claims, uncertain operations and reconciliation after recovery. The individual Internet-Draft [9] and its accompanying prototype examine the reuse of old-path capacity. The present study quantifies how the timing and validity of backlog reports affect that decision. The model introduces no PCEP extensions.

## Notation and Definitions

### Resource and time

| Symbol | Definition | Unit or range |
| --- | --- | --- |
| C | Usable capacity of the protected link | Gbit/s |
| B | Upper bound on continuing traffic | Gbit/s |
| N | Upper bound on the additional demand if admitted | Gbit/s |
| Δ | Duration of one accounting interval | 1 s |
| t, k | Decision boundary and an interval considered in the proof | k ≥ t |
| f | Boundary from which the fence certifies that all injections have stopped | 0 in the model |
| Q<sub>i</sub>(t) | Actual backlog at source i at the beginning of interval t | Gbit |
| r<sub>i</sub> | Enforced rate cap for source i | Gbit/s |
| d<sub>i</sub>(t) | Volume offered by source i during interval t | Gbit |

### Telemetry report

Each report has six fields, written in the order **(i, e, s, τ, a, q)**. The example below describes a report from source 1 for link A.

| Field | Definition | Example |
| --- | --- | --- |
| i | Source identifier | 1 |
| e | Decision epoch to which the observation belongs | 2 |
| s | Resource covered by the observation | link-A |
| τ | Boundary at which the backlog was observed | 10 |
| a | Boundary at which the controller received the report | 12 |
| q | Reported upper bound on the backlog at τ | 15 Gbit |

At boundary 11 the controller cannot use this report because it has yet to arrive. At boundary 12 it can use the report if the fence and validation conditions in Section III hold. The value 15 Gbit bounds the backlog at boundary 10. It does not imply that 15 Gbit remains at boundary 12.

### Admission and evaluation

| Symbol | Definition | Unit or range |
| --- | --- | --- |
| ℛ<sub>i</sub>(t) | Usable reports for source i received by boundary t | Set of reports |
| j, q<sub>j</sub> | A report in that set and its reported backlog bound | Report index and Gbit |
| u<sub>i</sub>(t) | Rate bound for a single residual source | Gbit/s |
| U(t) | Sum of all residual rate bounds. A policy subscript identifies the rule used to compute the sum. | Gbit/s |
| L | Maximum delivery delay for a surviving report | Intervals |
| p | Probability that an observation is lost | 0 to 1 |
| g | Step size used to round backlog observations upward | Gbit |
| T | Time of first admission, if observed | s |
| H | Observation horizon | 24 s |
| W | Restricted waiting time, equal to H if no admission occurs within the horizon | s |

The five policies are path acknowledgement (PA), all-drain (AD), component-drain (CD), validated bound (VB) and unchecked bound (UB). Section III.C specifies how each policy uses the reports.

## III. Model and Admission Invariant

### A. Resource, sources and trust assumptions

Consider one directed resource and discrete intervals of duration Δ = 1 s. All rates are interval-average offered rates in Gbit/s; residual backlog is measured in Gbit. The fixed usable capacity is C, continuing load is bounded by B, and a single proposed persistent incremental demand is bounded by N. Two residual sources i ∈ {1,2} upstream of the resource have nonnegative true backlog Q<sub>i</sub>(t) at the beginning of interval t. Each has an independently enforced contribution cap r<sub>i</sub>. Let d<sub>i</sub>(t) denote the amount that the source offers to the resource during that interval:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="figures/equation-1-dark.svg">
    <img src="figures/equation-1-light.svg" width="480" alt="Equation 1: 0 ≤ dᵢ(t) ≤ min{Qᵢ(t), rᵢ Δ}">
  </picture>
</p>

These sources represent outstanding work upstream, not a measured hardware output queue. Offered load may exceed resource capacity; the model does not determine packet drops or the actual service discipline of the shared resource.

A *fence* certifies cessation of injections into all modeled residual sources from boundary f = 0 onward, including pending actions that might otherwise reinject traffic. No replication or new residual arrival is permitted after a valid fence. The model assumes the source set is complete, the rate caps remain in force, and contributions refer to the same resource, direction and interval. Admission is serialized and the new demand persists. A fence is an abstract trusted input to the controller, not a mechanism constructed or authenticated by this work. Without it, the controller cannot infer cessation.

A truthful report satisfies q ≥ Q<sub>i</sub>(τ). The controller can use a report at boundary t only after receiving it and confirming the fence. It checks that the report is authenticated, identifies a known source, matches the current epoch and resource, and carries a nonnegative estimate. The timestamps must satisfy f ≤ τ ≤ a ≤ t.

The model treats authentication and timestamps as input metadata. It assumes that the receiver can validate them. Once injection has stopped, the backlog cannot grow. An observation made after cessation can therefore bound a later backlog even if another report arrives first.

### B. Causal upper bound and persistence

Let ℛ<sub>i</sub>(t) contain usable reports for source i that have arrived by t. Define

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="figures/equation-2-dark.svg">
    <img src="figures/equation-2-light.svg" width="480" alt="Equation 2: uᵢ(t) = min(rᵢ, min over j ∈ ℛᵢ(t) of qⱼ / Δ)">
  </picture>
</p>

where the minimum over an empty set is infinity. Without a valid fence, u<sub>i</sub>(t) = r<sub>i</sub>. The old contribution bound is U(t) = ∑<sub>i</sub> u<sub>i</sub>(t), and the test is

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="figures/equation-3-dark.svg">
    <img src="figures/equation-3-light.svg" width="480" alt="Equation 3: B + N + U(t) ≤ C">
  </picture>
</p>

When a source has no usable report, the controller reserves its full rate cap.

*Proposition:* Under the assumptions above, admission by (3) at time t is sufficient to avoid excess interval-average offered load for all subsequent modeled intervals while the assumptions remain true.

*Proof:* Once the fence is valid, Q<sub>i</sub>(k + 1) = Q<sub>i</sub>(k) − d<sub>i</sub>(k). For every received post-fence report and k ≥ t, Q<sub>i</sub>(k) ≤ Q<sub>i</sub>(τ) ≤ q<sub>j</sub>. Equation (1) implies d<sub>i</sub>(k)/Δ ≤ u<sub>i</sub>(t) even if the actual offered rate increases between intervals. With no usable report, the enforced cap alone supplies this inequality. Adding the independent bounds gives B + N + ∑<sub>i</sub> d<sub>i</sub>(k)/Δ ≤ B + N + U(t) ≤ C. No subtraction of unobserved service is needed. □

The guarantee depends on the evidence behind each bound. An omitted source, an unenforced cap, an underestimated backlog or a command that resumes injection can invalidate it. A change of generation or resource requires the coordinator to recompute the bound. The proposition leaves open how to revoke an operation that has already started.

### C. Comparison policies

The simulation compares five rules. All use the same B,N,C; admission becomes permanent on the first feasible boundary. All except the acknowledgement baseline receive the same report stream.

- *Path acknowledgement (PA):* sets the old claim to zero at boundary zero, deliberately optimistic.

- *All-drain (AD):* retains r<sub>1</sub> + r<sub>2</sub> until usable zero-backlog reports exist for both sources.

- *Component-drain (CD):* retains r<sub>i</sub> for each source until its own usable zero report arrives. Once zero is confirmed, that component contributes zero.

- *Validated bound (VB):* applies (2) with all validation and cessation checks.

- *Unchecked bound (UB):* accepts nonnegative reports for known source identifiers without validating fence, epoch, scope or timestamps, retaining the minimum reported value. This is a negative control, not a behavior attributed to any real protocol.

Because CD retains either the full cap or zero whereas VB may use a positive smaller bound, U<sub>VB</sub>(t) ≤ U<sub>CD</sub>(t) ≤ U<sub>AD</sub>(t). Hence VB cannot admit later than CD in this model; the magnitude of the difference and effects of information quality are empirical questions rather than claims of a novel optimal scheduling algorithm.

## IV. Experimental Method

### A. Workload and report generation

The resource capacity is C = 100, B = 57, N = 20, and r<sub>1</sub> = r<sub>2</sub> = 19 Gbit/s. Each trial has 24 one-second intervals. Initial backlogs are independently sampled from integers 0 to 150 Gbit inclusive. At each step each source independently samples an integer offered service opportunity uniformly from 0 to 19 Gbit; actual contribution is the smaller of this opportunity and remaining backlog. A slot may provide zero service. Consequently, a positive depletion rate cannot be assumed when updating the bound from an earlier observation.

Every reporting period, each visible source produces a backlog observation rounded upward to a multiple of g Gbit. Each observation is independently lost with probability p; surviving reports are delivered with an integer delay sampled uniformly from 0 to L intervals. Delays can cause reordering. Observations are generated before that interval's service. The simulator creates a trace containing actual contributions, scheduled reports and fence receipt. A separate controller sees reports only at delivery; reports received before fence confirmation are buffered until it arrives. It sees neither the actual contribution array nor the backlog generator's state. No queue-drain oracle is used by the validated policies.

**Table I.** Telemetry and recovery configurations

| Case | Period (s) | L (s) | p | g (Gbit) | Variation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nominal | 2 | 3 | 0.10 | 5 | Fence at 2 s |
| Fast | 1 | 1 | 0 | 5 | Fence at 2 s |
| Slow | 4 | 6 | 0.25 | 5 | Fence at 2 s |
| Coarse | 2 | 3 | 0.10 | 20 | Fence at 2 s |
| Missing | 2 | 3 | 0.10 | 5 | Source 2 silent |
| Stale | 2 | 3 | 0.10 | 5 | Old-epoch zeros |
| Scope | 2 | 3 | 0.10 | 5 | Other-link zeros |
| No fence | 2 | 3 | 0.10 | 5 | Reinjection + stale |

Table I specifies eight configurations. The stale case adds zero reports from the previous epoch at boundary zero; the scope case adds current-epoch zeros for another link. In the missing case, the second source is never observed. The no-fence case omits the cessation certificate, includes old-epoch zeros, and adds 60 Gbit to each source at boundaries 4, 10 and 16. Even during injection the global per-source caps remain enforced. This tests withholding admission when snapshot validity is unknown, not Byzantine compromise.

Each configuration uses 1,000 cases for each of seeds 2027, 2028 and 2029. Workload random streams are separated from observation streams and matched across configurations, except for explicitly injected traffic. All policies see exactly the same trace per case. This yields 24,000 scenario configurations and 120,000 policy evaluations, with repeated workload realizations across configuration comparisons, not 24,000 independent network incidents. An additional headroom sweep uses nominal traces of seed 2027 and varies N ∈ {10,20,30,35,40} Gbit/s, preserving all other conditions.

### B. Metrics and reproducibility

An exceedance occurs when the sum of continuing and old offered load, plus the admitted new demand, exceeds C. Each case with at least one exceedance counts once, regardless of the number of violating intervals. The simulator records the first admission boundary T and restricted waiting time W = min(T,H) with H = 24 s, assigning W = H to a case not admitted within the observation window. This includes censored cases; it does not estimate unrestricted mean time. The simulator also records invalid claim intervals (U(t) below actual old contribution) and delivered report counts. An invalid claim does not necessarily cause a capacity exceedance.

The [Python implementation](recovery_evidence.py) generates the per-case CSV files from the published seeds. The [reproduction instructions](REPRODUCIBILITY.md) describe how to run the experiments and verify the output using the Python standard library. Five tests check the separation between controller observations and simulator state, malformed reports, stale zero readings, monotonicity with missing observations, and safety and policy ordering across 800 additional paired scenarios. The tests exercise the same implementation and assume that valid observations bound the actual backlog.

## V. Results

### A. Nominal conditions and a stronger baseline

**Table II.** Nominal results, 1,000 cases, seed 2027

| Policy | Exceedance cases | Exceedance intervals | Admitted cases | Mean W (s) |
| --- | ---: | ---: | ---: | ---: |
| PA | 707 | 1461 | 1000 | 0.000 |
| AD | 0 | 0 | 997 | 13.587 |
| CD | 0 | 0 | 1000 | 8.093 |
| VB | 0 | 0 | 1000 | 7.984 |
| UB | 0 | 0 | 1000 | 7.972 |

In the nominal run, immediate release led to excess load in 707 of 1,000 cases (Table II). None of the three validated policies underestimated the residual contribution or exceeded capacity. Most of the reduction in waiting time came from releasing each source’s reservation separately. Of the 5.603 seconds saved by VB relative to AD, CD accounted for 5.494 seconds.

The remaining difference between CD and VB averaged 0.109 seconds, or approximately 1.35% of the CD mean. A normal approximation gave a paired 95% interval of 0.081 to 0.137 seconds for this difference under the synthetic workload generator. The corresponding mean differences were 0.096 seconds for seed 2028 and 0.089 seconds for seed 2029.

The small nominal improvement is explainable: available headroom for residual traffic is C − B − N = 23 Gbit/s. One fully drained source leaves a claim of only 19 Gbit/s. For finer bounds to beat CD, both sources must still lack zero observations and the sum of quantitative bounds must be at most 23. The 5-Gbit quantizer and headroom make this a relatively narrow opportunity. The benefit should not be generalized to every demand or topology.

### B. Evidence quality and failure cases

**Table III.** Altered evidence, seed 2027. AD, CD, VB cells: admitted cases / mean restricted wait (s), rounded to two decimals. UB: exceedance cases. Each row has 1,000 cases.

| Case | AD | CD | VB | UB |
| --- | ---: | ---: | ---: | ---: |
| Fast | 999/11.75 | 1000/6.54 | 1000/6.43 | 0 |
| Slow | 865/17.35 | 996/11.26 | 996/11.18 | 0 |
| Coarse | 997/13.59 | 1000/8.09 | 1000/8.09 | 0 |
| Missing | 0/24.00 | 996/10.60 | 996/10.60 | 0 |
| Stale | 997/13.59 | 1000/8.09 | 1000/7.98 | 707 |
| Scope | 997/13.59 | 1000/8.09 | 1000/7.98 | 707 |
| No fence | 0/24.00 | 0/24.00 | 0/24.00 | 1000 |

Table III shows sensitivity to report quality. AD, CD and VB have zero exceedance throughout all eight configurations and three seeds (72,000 evaluations of validated policies). Fast reporting decreases waiting time of all validated policies, but raises delivered observations: 47.007 reports per case versus 20.710 nominally. Slow reporting lowers that count to 8.373 and increases VB restricted wait to 11.178 s. A coarse 20-Gbit quantizer eliminates the extra advantage of VB over CD in the default cap configuration; any positive rounded observation then exceeds the corresponding source cap. When source 2 is silent, AD never admits while CD and VB admit 996 cases using information about source 1 and the retained cap of source 2. This is possible because that cap fits under the total residual headroom once sufficient evidence arrives from the visible component.

When an invalid report of zero backlog arrived at the start of a trial, UB and PA exceeded capacity in the same cases. AD, CD and VB rejected reports from the wrong generation or resource and retained their nominal decisions.

Without a trusted fence, the three validated policies retained the full 38 Gbit/s claim. They deferred the 20 Gbit/s request in every trial. PA and UB admitted it immediately and exceeded capacity in every trial. The comparison illustrates the cost of waiting for evidence that may never arrive. UB is an experimental control. Its behavior cannot be attributed to an operational PCEP implementation.

![Restricted wait by new demand for AD, CD, and VB](figures/headroom.svg)

**Fig. 1.** Mean restricted wait under changes in new demand, nominal seed 2027. Component-drain overlaps all-drain for demands of at least 30 Gbit/s. The quantitative rule's advantage depends on headroom.

### C. Headroom dependence

Fig. 1 shows the headroom sweep. At N = 10 Gbit/s, CD has mean restricted wait 8.093 s, compared with 6.941 s for VB. At N = 30, residual headroom is 13 Gbit/s, so even one remaining full component claim precludes admission; CD and AD wait 13.587 s, whereas VB waits 12.479 s. At N = 35, VB waits 13.013 s, and at N = 40 all three validated rules wait 13.587 s. None exceeds capacity. The advantage is not monotone in demand: if only zero can fit the budget because of quantization, finer accounting degenerates to binary drain.

## VI. Discussion and Limitations

The experiment isolates a sufficient condition, not a necessary condition for safe recovery. Completeness of source coverage and validity of the fence are stronger than a generic forwarding acknowledgement. A credible implementation would need to account for every relevant upstream queue and in-flight contribution, distinguish reporting scope and authority epochs, guarantee an enforced rate envelope, and prevent older asynchronous actions from reopening a fenced source. Report values would need to conservatively incorporate observation error and transport uncertainty. Authentication alone does not make an underestimating measurement truthful.

There is no modeled contention-dependent service at the shared resource, no physical routing convergence, no router telemetry delay measurement, and no multiple-admission capacity allocator. All rate and backlog units are idealized; interval-average capacity compliance cannot rule out microbursts, delay, queue overflow or packet loss. A real device could impose a stricter short-window envelope, but that is outside this evaluation. The simulator generates trustworthy upper bounds for valid reports by rounding exact simulated backlogs up; it does not establish that a hardware observer can produce such bounds. It also assumes a common interval clock and trusted receipt of a correct cessation certificate. The no-fence trials represent absent evidence, not an undetected false-positive certificate.

Synthetic distributions, source counts, horizons and cap choices are not fitted to field traces. Zero simulated violations do not establish zero real-world failure probability. Independent emulator or physical-testbed validation should evaluate measured queues, burst envelopes, repeated generations, competing operations and faults at the actual evidence producer.

## VII. Conclusion

A controller can release part of an old reservation before the last packet leaves the old path. The sufficient condition is that the sum of the residual bounds fits within the capacity left after admission. Once injection has stopped, delayed observations remain useful because the remaining backlog can only decrease. This reasoning depends on complete source coverage, truthful upper bounds and enforced rate caps.

In the nominal experiment, learning which sources had drained accounted for most of the reduction in waiting time. Quantitative reports helped when the combined residual bounds fit within the available capacity before the controller could release enough whole source reservations. The unresolved operational question is whether a controller can establish those bounds at the point where traffic actually competes for capacity.

## Acknowledgment

The author used OpenAI ChatGPT to draft and edit the article, develop the simulator and unit tests, analyze synthetic data, prepare figures and tables, and identify candidate references. The author is responsible for the article, assumptions, citations, results and interpretation.

## References

[1] D. Awduche *et al.*, *RSVP-TE: Extensions to RSVP for LSP Tunnels*, RFC 3209, Dec. 2001, doi: 10.17487/RFC3209.

[2] E. Crabbe, I. Minei, J. Medved, and R. Varga, *Path Computation Element Communication Protocol (PCEP) Extensions for Stateful PCE*, RFC 8231, Sep. 2017, doi: 10.17487/RFC8231.

[3] E. Crabbe *et al.*, *Optimizations of Label Switched Path State Synchronization Procedures for a Stateful PCE*, RFC 8232, Sep. 2017, doi: 10.17487/RFC8232.

[4] M. Reitblatt, N. Foster, J. Rexford, C. Schlesinger, and D. Walker, *Abstractions for network update*, in Proc. ACM SIGCOMM, 2012, pp. 323–334, doi: 10.1145/2342356.2342427.

[5] C.-Y. Hong *et al.*, *Achieving high utilization with software-driven WAN*, in Proc. ACM SIGCOMM, 2013, pp. 15–26, doi: 10.1145/2534169.2486012.

[6] X. Jin *et al.*, *Dionysus: Dynamic scheduling of network updates*, in Proc. ACM SIGCOMM, 2014, pp. 539–550, doi: 10.1145/2619239.2626307.

[7] K.-T. Foerster, S. Schmid, and S. Vissicchio, *Survey of consistent software-defined network updates*, IEEE Commun. Surveys Tuts., vol. 21, no. 2, pp. 1435–1461, 2019, doi: 10.1109/COMST.2018.2876749.

[8] J. Zhao and S. Zhang, Eds., *PCEP extensions for conditional recovery admission and coordination*, Internet-Draft draft-zhao-pce-recovery-admission-00, work in progress, Nov. 2026.

[9] B. Kapıyoldaş, *Reusing link capacity after a change of traffic engineering coordinator*, Internet-Draft draft-kapiyoldas-teas-recovery-capacity-00, work in progress, Dec. 2026. Project documentation: <https://github.com/bariskapiyoldas/peaceful-routing-protocol>.
