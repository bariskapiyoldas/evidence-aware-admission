"""Recompute article statistics from case records without importing the simulator."""
import csv
from math import sqrt
from statistics import mean, stdev

CONFIGS = ("nominal", "fast_reports", "slow_reports", "coarse_reports",
           "missing_source", "stale_epoch", "wrong_scope", "unknown_fence")
POLICIES = ("path_ack", "drain", "component_drain", "validated_bound", "unchecked_bound")
EXPECTED = {2027: 0.109, 2028: 0.096, 2029: 0.089}


def interval(differences):
    center = mean(differences)
    radius = 1.96 * stdev(differences) / sqrt(len(differences))
    return center, center - radius, center + radius


def check(directory, seed):
    groups = {(c, p): {} for c in CONFIGS for p in POLICIES}
    with (directory / f"cases-{seed}.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["config"], row["policy"]
            case = int(row["case"])
            if (int(row["seed"]) != seed or key not in groups or case not in range(1000)
                    or case in groups[key]):
                raise ValueError(f"Invalid or duplicate record {seed} {key} {case}")
            first = int(row["first"]) if row["first"] else 24
            if first != int(row["wait"]) or not 0 <= first <= 24 or row["first"] == "24":
                raise ValueError(f"Inconsistent admission time {key} {case}")
            groups[key][case] = row

    remaining = set(groups)
    with (directory / f"summary-{seed}.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["config"], row["policy"]
            remaining.remove(key)
            data = groups[key].values()
            if len(data) != 1000:
                raise ValueError(f"Incomplete case series {key}")
            values = dict(cases=len(data), admitted=sum(bool(r["first"]) for r in data),
                          unsafe_cases=sum(int(r["exceed"]) > 0 for r in data),
                          unsafe_intervals=sum(int(r["exceed"]) for r in data),
                          invalid_bound_cases=sum(int(r["bad_bound"]) > 0 for r in data),
                          restricted_wait=mean(int(r["wait"]) for r in data),
                          mean_reports=mean(int(r["reports_delivered"]) for r in data))
            for field, value in values.items():
                if float(row[field]) != value:
                    raise ValueError(f"Summary mismatch {seed} {key} {field}")
            if key[1] in POLICIES[1:4] and values["unsafe_cases"]:
                raise ValueError(f"Validated policy exceeded capacity {seed} {key}")
    if remaining:
        raise ValueError(f"Missing summary rows {remaining}")

    cd, vb = (groups["nominal", p] for p in POLICIES[2:4])
    delta = [int(cd[i]["wait"]) - int(vb[i]["wait"]) for i in range(1000)]
    center, low, high = interval(delta)
    if center != EXPECTED[seed] or (seed == 2027 and
            (round(low, 3), round(high, 3)) != (0.081, 0.137)):
        raise ValueError(f"Paired result differs from article for {seed}")
    print(f"{seed} nominal CD minus VB, seconds {center:.3f} "
          f"(95% normal interval {low:.3f} to {high:.3f}), "
          f"VB earlier in {sum(d > 0 for d in delta)} of 1000 cases")
