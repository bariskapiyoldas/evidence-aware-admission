# When Is Old-Path Capacity Safe to Reuse? Evidence-Aware Admission During Network Recovery

**[Barış Kapıyoldaş](https://github.com/bariskapiyoldas)** · Author and Developer  
Independent Researcher, Türkiye · <kapiyoldas.baris@gmail.com>

> Author’s manuscript · Submitted to *IEEE Networking Letters* on 30 December 2026.  
> [Code](recovery_evidence.py) · [Data](results/) · [Reproduction instructions](REPRODUCIBILITY.md) · [Software citation](CITATION.cff)

## Abstract

A forwarding-path change does not establish that residual traffic has stopped consuming an old resource. We study recovery admission using delayed, provenance-checked backlog observations and enforced per-source rate caps. A conservative bound remains valid after certified cessation of injections, even with reordered observations. Across 24,000 synthetic scenario configurations, five policies expose the trade-off between capacity safety and waiting time. Component-wise drain confirmation captures most of the benefit in nominal conditions; finer bounds sometimes improve it, but missing cessation evidence blocks admission. The results characterize model behavior, not operational router performance.

**Index Terms** — Traffic engineering, network recovery, admission control, telemetry, capacity accounting, consistent network updates.

## I. Introduction

After a traffic-engineering (TE) recovery operation, a selected-path acknowledgement can arrive before all traffic admitted to the previous path has ceased contributing load to a shared resource. A replacement coordinator may therefore reconstruct forwarding state without having a sufficient bound on residual consumption. Treating a path change as immediate capacity release is unsafe whenever old and new loads overlap beyond available headroom. Conversely, withholding the entire old allocation until every residual source is confirmed empty may delay otherwise feasible operations.

Consider a directed resource of capacity $`100`$ Gbit/s with $`57`$ Gbit/s continuing load, up to $`38`$ Gbit/s old contribution, and a new $`20`$ Gbit/s demand. Releasing the old claim solely on path selection makes the total appear to be $`77`$ Gbit/s, whereas overlapping offered load can reach $`115`$ Gbit/s. The issue concerns admission semantics rather than shortest-path selection, forwarding consistency alone, or computation of an optimal update schedule.

This letter asks what evidence is sufficient to lower an outstanding capacity claim when residual sources have stopped accepting traffic but their states are observed asynchronously. It distinguishes complete and per-component drain confirmation from quantitative upper bounds. The contributions are: (i) a conditional, future-interval admission invariant using nonincreasing residual backlogs and enforced source envelopes; (ii) a causal discrete-time implementation separating delivered observations from simulator ground truth; and (iii) paired policy comparisons including missing observations, stale and wrongly scoped reports, and unresolved cessation. The comparison deliberately includes a stronger per-component binary baseline. The result is not a new PCEP extension or a claim of a deployable router measurement method.

## II. Related Work

RSVP-TE specifies resource reservation and make-before-break behavior [1]. Stateful PCEP supports LSP delegation and synchronization [2], [3]. Its reconstruction of LSP state is relevant to authority and allocation accounting; whether such state also bounds residual traffic depends on the implementation and assumptions about traffic already in flight.

Consistent network updates have established semantics. Reitblatt *et al.* [4] distinguish per-packet and per-flow consistency. SWAN [5] uses scratch capacity to accommodate uncertain update ordering while avoiding congestion. Dionysus [6] dynamically schedules dependency-constrained updates rather than imposing a predetermined timing sequence. Foerster *et al.* [7] review the broader trade-offs between consistency, update speed and cost. These works motivate conservative handling of transients; the present experiment isolates the evidence available to reduce an already outstanding claim. It does not compare end-to-end update performance with those systems.

In the IETF context, Zhao and Zhang's individual recovery-admission draft [8] already addresses outstanding claims, uncertain operations and resource reconciliation. The motivating individual draft [9] and public prototype examine old-path capacity reuse. This work extends that line through a quantitative comparison using explicitly delivered, validated backlog reports, not through a claim that reconciliation or safe capacity admission itself is new.

## III. Model and Admission Invariant

### A. Resource, sources and trust assumptions

Consider one directed resource and discrete intervals of duration $`\Delta=1`$ s. All rates are interval-average offered rates in Gbit/s; residual backlog is measured in Gbit. The fixed usable capacity is $`C`$, continuing load is bounded by $`B`$, and a single proposed persistent incremental demand is bounded by $`N`$. Two residual sources $`i\in\{1,2\}`$ upstream of the resource have nonnegative true backlog $`Q_i(t)`$ at the beginning of interval $`t`$. Each has an independently enforced contribution cap $`r_i`$. Let $`d_i(t)`$ denote the amount that the source offers to the resource during that interval:

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="figures/equation-1-dark.svg">
    <img src="figures/equation-1-light.svg" width="480" alt="Equation 1: 0 ≤ dᵢ(t) ≤ min{Qᵢ(t), rᵢ Δ}">
  </picture>
</p>

These sources represent outstanding work upstream, not a measured hardware output queue. Offered load may exceed resource capacity; the model does not determine packet drops or the actual service discipline of the shared resource.

A *fence* certifies cessation of injections into all modeled residual sources from boundary $`f=0`$ onward, including pending actions that might otherwise reinject traffic. No replication or new residual arrival is permitted after a valid fence. We assume the source set is complete, the rate caps remain in force, and contributions refer to the same resource, direction and interval. Admission is serialized and the new demand persists. A fence is an abstract trusted input to the controller, not a mechanism constructed or authenticated by this work. Without it, the controller cannot infer cessation.

A report $`(i,e,s,\tau,a,q)`$ contains a source, decision epoch, resource scope, observation boundary, arrival boundary and conservative backlog estimate. For a truthful report, $`q\ge Q_i(\tau)`$. A report is usable at $`t`$ only after receipt and fence confirmation, if it is authenticated, has current epoch and scope, identifies a known source, has $`f\le\tau\le a\le t`$, and its value is nonnegative. Authentication and timestamps are modeled as validatable metadata rather than cryptographic or clock synchronization services. A delayed report is not automatically stale in the semantic sense: monotonic backlog after cessation allows an older post-fence observation to bound a later interval.

### B. Causal upper bound and persistence

Let $`\mathcal{R}_i(t)`$ contain usable reports for source $`i`$ that have arrived by $`t`$. Define

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="figures/equation-2-dark.svg">
    <img src="figures/equation-2-light.svg" width="480" alt="Equation 2: uᵢ(t) = min(rᵢ, min over j ∈ ℛᵢ(t) of qⱼ / Δ)">
  </picture>
</p>

where the minimum over an empty set is infinity. Without a valid fence, $`u_i(t)=r_i`$. The old contribution bound is $`U(t)=\sum_i u_i(t)`$, and the test is

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="figures/equation-3-dark.svg">
    <img src="figures/equation-3-light.svg" width="480" alt="Equation 3: B + N + U(t) ≤ C">
  </picture>
</p>

A missing report thus leaves its source's full cap in the sum, rather than being construed as evidence of zero residual load.

*Proposition:* Under the assumptions above, admission by (3) at time $`t`$ is sufficient to avoid excess interval-average offered load for all subsequent modeled intervals while the assumptions remain true.

*Proof:* Once the fence is valid, $`Q_i(k+1)=Q_i(k)-d_i(k)`$. For every received post-fence report and $`k\ge t`$, $`Q_i(k)\le Q_i(\tau)\le q_j`$. Equation (1) implies $`d_i(k)/\Delta\le u_i(t)`$ even if the actual offered rate increases between intervals. With no usable report, the enforced cap alone supplies this inequality. Adding the independent bounds gives $`B+N+\sum_i d_i(k)/\Delta\le B+N+U(t)\le C`$. No subtraction of unobserved service is needed. $`\square`$

The arithmetic is elementary. Its significance is the prerequisite on evidence. The bound becomes invalid if the source inventory omits residual work, a cap ceases to be enforced, counters underestimate volume, or previously fenced actions can execute again. A new generation or resource change requires renewed accounting; the proposition does not specify revocation of an already admitted operation.

### C. Comparison policies

We evaluate five rules. All use the same $`B,N,C`$; admission becomes permanent on the first feasible boundary. All except the acknowledgement baseline receive the same report stream.

- *Path acknowledgement (PA):* sets the old claim to zero at boundary zero, deliberately optimistic.

- *All-drain (AD):* retains $`r_1+r_2`$ until usable zero-backlog reports exist for both sources.

- *Component-drain (CD):* retains $`r_i`$ for each source until its own usable zero report arrives. Once zero is confirmed, that component contributes zero.

- *Validated bound (VB):* applies (2) with all validation and cessation checks.

- *Unchecked bound (UB):* accepts nonnegative reports for known source identifiers without validating fence, epoch, scope or timestamps, retaining the minimum reported value. This is a negative control, not a behavior attributed to any real protocol.

Because CD retains either the full cap or zero whereas VB may use a positive smaller bound, $`U_{\mathrm{VB}}(t)\le U_{\mathrm{CD}}(t)\le U_{\mathrm{AD}}(t)`$. Hence VB cannot admit later than CD in this model; the magnitude of the difference and effects of information quality are empirical questions rather than claims of a novel optimal scheduling algorithm.

## IV. Experimental Method

### A. Workload and report generation

The resource capacity is $`C=100`$, $`B=57`$, $`N=20`$, and $`r_1=r_2=19`$ Gbit/s. Each trial has 24 one-second intervals. Initial backlogs are independently sampled from integers $`0`$ to $`150`$ Gbit inclusive. At each step each source independently samples an integer offered service opportunity uniformly from $`0`$ to $`19`$ Gbit; actual contribution is the smaller of this opportunity and remaining backlog. We allow zero service in a slot: the prior observation cannot be tightened by assuming a positive depletion rate.

Every reporting period, each visible source produces a backlog observation rounded upward to a multiple of $`g`$ Gbit. Each observation is independently lost with probability $`p`$; surviving reports are delivered with an integer delay sampled uniformly from $`0`$ to $`L`$ intervals. Delays can cause reordering. Observations are generated before that interval's service. The simulator creates a trace containing actual contributions, scheduled reports and fence receipt. A separate controller sees reports only at delivery; reports received before fence confirmation are buffered until it arrives. It sees neither the actual contribution array nor the backlog generator's state. No queue-drain oracle is used by the validated policies.

**Table I.** Telemetry and recovery configurations

| Case | Period (s) | $`L`$ (s) | $`p`$ | $`g`$ (Gbit) | Variation |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nominal | 2 | 3 | 0.10 | 5 | Fence at 2 s |
| Fast | 1 | 1 | 0 | 5 | Fence at 2 s |
| Slow | 4 | 6 | 0.25 | 5 | Fence at 2 s |
| Coarse | 2 | 3 | 0.10 | 20 | Fence at 2 s |
| Missing | 2 | 3 | 0.10 | 5 | Source 2 silent |
| Stale | 2 | 3 | 0.10 | 5 | Old-epoch zeros |
| Scope | 2 | 3 | 0.10 | 5 | Other-link zeros |
| No fence | 2 | 3 | 0.10 | 5 | Reinjection + stale |

Table I specifies eight configurations. The stale case adds zero reports from the previous epoch at boundary zero; the scope case adds current-epoch zeros for another link. In the missing case, the second source is never observed. The no-fence case omits the cessation certificate, includes old-epoch zeros, and adds $`60`$ Gbit to each source at boundaries 4, 10 and 16. Even during injection the global per-source caps remain enforced. This tests withholding admission when snapshot validity is unknown, not Byzantine compromise.

Each configuration uses 1,000 cases for each of seeds 2027, 2028 and 2029. Workload random streams are separated from observation streams and matched across configurations, except for explicitly injected traffic. All policies see exactly the same trace per case. This yields 24,000 scenario configurations and 120,000 policy evaluations, with repeated workload realizations across configuration comparisons, not 24,000 independent network incidents. An additional headroom sweep uses nominal traces of seed 2027 and varies $`N\in\{10,20,30,35,40\}`$ Gbit/s, preserving all other conditions.

### B. Metrics and reproducibility

An exceedance occurs when the sum of continuing and old offered load, plus the admitted new demand, exceeds $`C`$. We report cases with at least one exceedance, regardless of the number of violating intervals. We record the first admission boundary $`T`$ and restricted waiting time $`W=\min(T,H)`$ with $`H=24`$ s, assigning $`W=H`$ to a case not admitted within the observation window. This includes censored cases; it does not estimate unrestricted mean time. We also record invalid claim intervals ($`U(t)`$ below actual old contribution) and delivered report counts; a bad claim does not necessarily cause capacity exceedance.

The [Python implementation](recovery_evidence.py) and per-case CSV files are supplied as supplementary artifacts. Commands are in the [accompanying README](REPRODUCIBILITY.md); no commercial simulator or external data is required. Five unit tests cover non-oracle behavior, malformed/incorrect evidence, a stale-zero counterexample, monotonicity with missing reports, and paired safety/dominance over 800 additional scenario configurations. These checks do not constitute an independent implementation or a proof of measurement correctness.

## V. Results

### A. Nominal conditions and a stronger baseline

**Table II.** Nominal results, 1,000 cases, seed 2027

| Policy | Exceedance cases | Exceedance intervals | Admitted cases | Mean $`W`$ (s) |
| --- | ---: | ---: | ---: | ---: |
| PA | 707 | 1461 | 1000 | 0.000 |
| AD | 0 | 0 | 997 | 13.587 |
| CD | 0 | 0 | 1000 | 8.093 |
| VB | 0 | 0 | 1000 | 7.984 |
| UB | 0 | 0 | 1000 | 7.972 |

Table II shows that immediate release exceeded capacity in 707 of 1,000 nominal cases. The three validated rules produced no exceedance and no invalid claim interval. By keeping the full aggregate claim until both sources report zero, AD delays new demand in many cases: VB lowers mean restricted wait by 5.603 s relative to AD. However, CD already captures most of that benefit. VB improves over CD by only 0.109 s (approximately 1.35% of CD's restricted wait). The normal approximation to a paired 95% interval for $`W_{\mathrm{CD}}-W_{\mathrm{VB}}`$ is $`[0.081,0.137]`$ s, conditional on the chosen synthetic generator. The paired means in seeds 2028 and 2029 are 0.096 and 0.089 s respectively. These are not field reliability or latency estimates.

The small nominal improvement is explainable: available headroom for residual traffic is $`C-B-N=23`$ Gbit/s. One fully drained source leaves a claim of only 19 Gbit/s. For finer bounds to beat CD, both sources must still lack zero observations and the sum of quantitative bounds must be at most 23. The 5-Gbit quantizer and headroom make this a relatively narrow opportunity. The benefit should not be generalized to every demand or topology.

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

UB and PA have identical exceedance cases when invalid zero reports are injected at the start. Valid policies reject wrong-generation and wrong-resource reports, preserving nominal decisions. With no trusted fence, the valid policies retain the full 38-Gbit/s bound and never admit the modeled 20-Gbit/s increment. Both optimistic policies admit immediately and every trial has an exceedance. This is a fail-closed liveness cost, not a guarantee that a system can always recover. The unchecked comparator fails by design, not because of a measured PCEP implementation defect.

![Restricted wait by new demand for AD, CD, and VB](figures/headroom.svg)

**Fig. 1.** Mean restricted wait under changes in new demand, nominal seed 2027. Component-drain overlaps all-drain for demands of at least 30 Gbit/s. The quantitative rule's advantage depends on headroom.

### C. Headroom dependence

Fig. 1 shows the headroom sweep. At $`N=10`$ Gbit/s, CD has mean restricted wait 8.093 s, compared with 6.941 s for VB. At $`N=30`$, residual headroom is 13 Gbit/s, so even one remaining full component claim precludes admission; CD and AD wait 13.587 s, whereas VB waits 12.479 s. At $`N=35`$, VB waits 13.013 s, and at $`N=40`$ all three validated rules wait 13.587 s. None exceeds capacity. The advantage is not monotone in demand: if only zero can fit the budget because of quantization, finer accounting degenerates to binary drain.

## VI. Discussion and Limitations

The experiment isolates a sufficient condition, not a necessary condition for safe recovery. Completeness of source coverage and validity of the fence are stronger than a generic forwarding acknowledgement. A credible implementation would need to account for every relevant upstream queue and in-flight contribution, distinguish reporting scope and authority epochs, guarantee an enforced rate envelope, and prevent older asynchronous actions from reopening a fenced source. Report values would need to conservatively incorporate observation error and transport uncertainty. Authentication alone does not make an underestimating measurement truthful.

There is no modeled contention-dependent service at the shared resource, no physical routing convergence, no router telemetry delay measurement, and no multiple-admission capacity allocator. All rate and backlog units are idealized; interval-average capacity compliance cannot rule out microbursts, delay, queue overflow or packet loss. A real device could impose a stricter short-window envelope, but that is outside this evaluation. The simulator generates trustworthy upper bounds for valid reports by rounding exact simulated backlogs up; it does not establish that a hardware observer can produce such bounds. It also assumes a common interval clock and trusted receipt of a correct cessation certificate. The no-fence trials represent absent evidence, not an undetected false-positive certificate.

Synthetic distributions, source counts, horizons and cap choices are not fitted to field traces. Zero simulated violations do not establish zero real-world failure probability. Independent emulator or physical-testbed validation should evaluate measured queues, burst envelopes, repeated generations, competing operations and faults at the actual evidence producer.

## VII. Conclusion

Reliable old-path capacity release depends on defensible bounds for residual traffic, not solely the selected forwarding path. Under certified cessation, enforced caps and complete source accounting, delayed conservative backlog observations can justify a persistent admission bound without observing future service. In modeled workloads, component-wise drain confirmation captures most of the nominal benefit over waiting for complete drain; finer accounting helps at selected headroom values. Invalid reports and unresolved cessation expose the cost of optimistic release and the liveness cost of conservative accounting. Establishing the corresponding evidence in real networks remains the principal operational research question.

## Acknowledgment

OpenAI ChatGPT assisted in generating and editing manuscript text, developing the simulation and unit tests, analyzing synthetic data, preparing tables and figures, and identifying candidate references. Results are reproducible using the supplied code and data. The author is responsible for checking the manuscript, assumptions, citations and results before submission.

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
