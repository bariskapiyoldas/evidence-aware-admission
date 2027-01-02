"""Supplement: what happens when evidence is wrong, not merely missing or late.

Written after the letter was submitted; it is not part of the submitted text.
The archived model is imported unchanged. Only the reports given to the
controller are altered, so the true backlog is the same as in the article.
"""
import csv
from dataclasses import replace
from pathlib import Path
import random

from recovery_evidence import CONFIGS, Trace, evaluate, generate

SEEDS = (2027, 2028, 2029)
POLICIES = ("drain", "component_drain", "validated_bound")
NOMINAL, UNFENCED = CONFIGS[0], CONFIGS[-1]
FAULTS = (("none", 0), ("understated", 0.1), ("understated", 0.25), ("understated", 0.5),
          ("false_empty", 0.001), ("false_empty", 0.01), ("false_empty", 0.05),
          ("false_fence", 1))


def faulty(case_seed, fault, amount):
    """Return the trace a controller would see under one kind of wrong evidence."""
    if fault == "false_fence":
        # Traffic keeps being injected, yet a cessation certificate arrives.
        trace = generate(case_seed, replace(UNFENCED, inject_stale=False))
        return Trace(trace.actual, trace.reports, NOMINAL.fence_delay)
    trace = generate(case_seed, NOMINAL)
    if fault == "understated":
        reports = [replace(r, backlog=int(r.backlog * (1 - amount))) for r in trace.reports]
    elif fault == "false_empty":
        # A separate generator leaves the workload and delivery times unchanged.
        errors = random.Random(case_seed ^ 0x5A5A5A5A)
        reports = [replace(r, backlog=0) if errors.random() < amount else r
                   for r in trace.reports]
    else:
        reports = trace.reports
    return Trace(trace.actual, reports, trace.fence_received)


def run(cases=1000, seeds=SEEDS):
    rows = []
    for fault, amount in FAULTS:
        for policy in POLICIES:
            for seed in seeds:
                results = [evaluate(faulty(seed * 100000 + k, fault, amount), policy)
                           for k in range(cases)]
                rows.append(dict(
                    fault=fault, amount=amount, policy=policy, seed=seed, cases=cases,
                    admitted=sum(r["first"] is not None for r in results),
                    unsafe_cases=sum(r["exceed"] > 0 for r in results),
                    restricted_wait=round(sum(r["wait"] for r in results) / cases, 3)))
    return rows


def write(rows, path):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    out = Path("results")
    out.mkdir(exist_ok=True)
    rows = run()
    write(rows, out / "false-evidence.csv")
    for fault, amount in FAULTS:
        for policy in POLICIES:
            group = [r for r in rows if (r["fault"], r["amount"], r["policy"]) == (fault, amount, policy)]
            print(f"{fault:12} {amount:<6} {policy:16}",
                  "unsafe", sum(r["unsafe_cases"] for r in group),
                  "admitted", sum(r["admitted"] for r in group),
                  "wait", round(sum(r["restricted_wait"] for r in group) / len(group), 3))
