"""Supplement: require k reports before trusting a low backlog bound.

The archived controller keeps the lowest accepted bound of each source, so one
false low report is enough. Here a source's bound is the k-th smallest among
accepted reports with different observation times. The true backlog never
grows after a fence, so if at most k-1 of them are false, at least one of the
k smallest is a truthful bound taken earlier, which still holds. With k=1 this
is the archived validated-bound policy.
"""
import csv
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
import random

from false_evidence import FAULTS, SEEDS, faulty, write
from recovery_evidence import B, C, CAPS, EPOCH, N

LEVELS = (1, 2, 3)


def evaluate(trace, k, new=N):
    arrivals = defaultdict(list)
    for report in trace.reports:
        arrivals[report.received].append(report)
    pending, accepted = [], ({}, {})  # per source: observation time -> bound
    first, exceed = None, 0
    for t, actual in enumerate(trace.actual):
        pending.extend(arrivals[t])
        if trace.fence_received is not None and t >= trace.fence_received:
            for r in pending:
                if (r.authenticated and r.epoch == EPOCH and r.scope == "link-A"
                        and r.source in (0, 1) and 0 <= r.observed <= r.received <= t
                        and r.backlog >= 0):
                    old = accepted[r.source].get(r.observed)
                    accepted[r.source][r.observed] = r.backlog if old is None else max(old, r.backlog)
            pending.clear()
        claim = sum(cap if len(seen) < k else min(cap, sorted(seen.values())[k - 1])
                    for cap, seen in zip(CAPS, accepted))
        if first is None and B + new + claim <= C:
            first = t
        exceed += B + actual + (new if first is not None else 0) > C
    return dict(first=first, exceed=exceed, wait=len(trace.actual) if first is None else first)


def inject_false(trace, count, seed):
    """Replace exactly `count` reports of each source with a false "empty"."""
    pick = random.Random(seed)
    chosen = set()
    for source in (0, 1):
        indexes = [i for i, r in enumerate(trace.reports)
                   if r.source == source and r.epoch == EPOCH and r.scope == "link-A"]
        chosen.update(pick.sample(indexes, min(count, len(indexes))))
    return replace(trace, reports=[replace(r, backlog=0) if i in chosen else r
                                   for i, r in enumerate(trace.reports)])


def run(cases=1000, seeds=SEEDS):
    rows = []
    for fault, amount in FAULTS:
        for seed in seeds:
            traces = [faulty(seed * 100000 + c, fault, amount) for c in range(cases)]
            for k in LEVELS:
                results = [evaluate(trace, k) for trace in traces]
                rows.append(dict(
                    fault=fault, amount=amount, k=k, seed=seed, cases=cases,
                    admitted=sum(r["first"] is not None for r in results),
                    unsafe_cases=sum(r["exceed"] > 0 for r in results),
                    restricted_wait=round(sum(r["wait"] for r in results) / cases, 3)))
    return rows


if __name__ == "__main__":
    out = Path("results")
    out.mkdir(exist_ok=True)
    rows = run()
    write(rows, out / "confirmations.csv")
    for fault, amount in FAULTS:
        for k in LEVELS:
            group = [r for r in rows if (r["fault"], r["amount"], r["k"]) == (fault, amount, k)]
            print(f"{fault:12} {amount:<6} k={k}",
                  "unsafe", sum(r["unsafe_cases"] for r in group),
                  "admitted", sum(r["admitted"] for r in group),
                  "wait", round(sum(r["restricted_wait"] for r in group) / len(group), 3))
