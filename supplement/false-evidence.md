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

These are synthetic fault models with chosen rates. The counts do not estimate how often real devices report wrongly, and no countermeasure is evaluated.

## Reproduce

```sh
python3 false_evidence.py
python3 -m unittest -v test_false_evidence
```

The table above adds the three seeds in [false-evidence.csv](../results/false-evidence.csv).
