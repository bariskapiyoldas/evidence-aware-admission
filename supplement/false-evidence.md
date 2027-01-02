# Supplement: wrong evidence

This experiment was added after the letter was submitted. It is not part of the submitted text and has not been reviewed. The letter tests missing, late, stale and misaddressed reports. It does not test a report or certificate that is accepted and is false. [The script](../false_evidence.py) does that, leaving the archived model unchanged.

Each row covers 3,000 nominal cases (seeds 2027, 2028 and 2029). A case is unsafe if true load exceeds capacity in any interval after admission.

| Fault | Component drain, unsafe cases | Validated bound, unsafe cases | Drain, unsafe cases |
| --- | ---: | ---: | ---: |
| None | 0 | 0 | 0 |
| Every backlog understated by 10% | 0 | 1 | 0 |
| Understated by 25% | 0 | 3 | 0 |
| Understated by 50% | 0 | 13 | 0 |
| A report says "empty" with probability 0.001 | 9 | 9 | 0 |
| Same, probability 0.01 | 62 | 62 | 0 |
| Same, probability 0.05 | 328 | 328 | 41 |
| Cessation certified although injection continues | 729 | 765 | 56 |

In the last row only some cases admit at all: 881, 917 and 81 of 3,000. Most admissions by the two per-source rules were unsafe.

## What this suggests

The controller keeps the lowest bound it has accepted from each source, so one false low value is never corrected. Releasing capacity source by source admits sooner in the letter, and it is also more exposed here to a single false "empty" report. Waiting for both sources to drain was the most tolerant rule and also the slowest. A false cessation certificate defeats all three, because the remaining backlog is then no longer bound to decrease.

These are synthetic fault models with chosen rates. The counts do not estimate how often real devices report wrongly.

## Asking for confirmation

[A second script](../confirmations.py) changes one thing in the validated-bound rule: a source's bound is the k-th smallest among reports with different observation times, instead of the smallest. With k = 1 it is the rule from the letter. The remaining backlog does not grow after a valid fence. So if at most k − 1 of a source's accepted reports are false, one of its k smallest is a truthful earlier bound, which still holds.

| Fault (3,000 cases) | k = 1 unsafe | k = 2 unsafe | k = 3 unsafe |
| --- | ---: | ---: | ---: |
| Backlog understated by 50% | 13 | 0 | 0 |
| False "empty", probability 0.001 | 9 | 0 | 0 |
| False "empty", probability 0.01 | 62 | 1 | 0 |
| False "empty", probability 0.05 | 328 | 25 | 3 |
| False cessation certificate | 765 | 100 | 0 |
| Mean restricted wait without faults (s) | 7.715 | 9.966 | 12.152 |

The protection costs time. The letter's waiting-time advantage over whole-source drain (13.567 s on these cases) shrinks as k rises. [The tests](../test_confirmations.py) place exactly k − 1 false reports on each source and find no excess load; with k false reports they find cases that exceed capacity. Random errors can exceed k − 1, as the nonzero rows show.

The last fault is different. Confirmation does not repair a false certificate. It delays admission past the 24 s horizon in most cases: only 214 cases admit with k = 2 and 16 with k = 3, so the lower counts are not a safety property.

This is a one-sided, simple case of the fault-tolerant sensor intersection studied by [Marzullo](https://doi.org/10.1145/128733.128735), applied to upper bounds of a quantity that only decreases. No novelty is claimed for the technique. Errors that repeat, such as a faulty counter that reads zero every time, defeat any k.

## Reproduce

```sh
python3 false_evidence.py
python3 confirmations.py
python3 -m unittest -v test_false_evidence test_confirmations
```

The tables add the three seeds in [false-evidence.csv](../results/false-evidence.csv) and [confirmations.csv](../results/confirmations.csv).
