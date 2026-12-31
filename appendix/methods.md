# Model and interpretation

Two sources can still deliver traffic to a 100 Gbit/s link carrying 57 Gbit/s of background load. Each source contributes at most 19 Gbit/s. With a new request of 20 Gbit/s, the combined old contribution must fit within 23 Gbit/s. A controller can admit when its defensible upper bound fits within this margin.

Under the model's cessation and service assumptions, residual backlog cannot grow after injection stops. A valid observed backlog therefore bounds later residual backlog. With a one-second interval the numerical bound in Gbit can be capped by the source's service limit in Gbit/s to bound its average contribution. The validated rule waits for evidence of cessation before applying report reductions. It checks report authentication, generation, scope, source and timestamps. Unknown components retain their service cap.

The controller consumes delivered reports. The simulator separately uses the underlying queues to evaluate each decision. The unchecked comparator intentionally omits validation. An invalid bound can occur without an overload if there is spare capacity.

## Sampling

Eight configurations × three random seeds × 1,000 scenarios give 24,000 scenario configurations and 120,000 policy evaluations. Policies share traces within a comparison. Workloads recur across configurations. The five-point demand sweep reuses the nominal traces for seed 2027.

The model records a blank first-admission time for censored cases. Restricted waiting time is capped at 24 seconds. The paired mean reductions for component-wise drain versus validated bounds at nominal demand were 0.109, 0.096 and 0.089 seconds for seeds 2027, 2028 and 2029 respectively.

The experiment cannot establish sub-second burst safety, real telemetry accuracy, hardware queue residence times or packet loss. The observation and cessation assumptions need separate validation in any deployment.
