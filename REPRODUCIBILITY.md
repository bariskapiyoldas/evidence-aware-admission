# Reproducing the Results

[Full article](README.md) · [Implementation](recovery_evidence.py) · [Experimental methods](appendix/methods.md)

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

## Checking the article statistics

After the checksum comparison, [check_results.py](check_results.py) reads the regenerated case files without importing the simulator. It checks the case identifiers, policy coverage and 24-second waiting-time convention. It recomputes the seven summary measures in all 120 rows and checks for capacity exceedances in the 72,000 evaluations of the three validated policies.

Each seed contributes 1,000 nominal cases. Subtract the validated bound (VB) wait from the component drain (CD) wait for the **same case**. The interval uses the sample standard deviation of these differences and a normal multiplier of 1.96. Cases without admission contribute 24 seconds. The script checks all three means and the article’s seed 2027 interval to three decimal places.

| Seed | Mean CD − VB (s) | Paired 95% interval (s) | Earlier admission with VB |
| --- | ---: | ---: | ---: |
| 2027 | 0.109 | 0.081–0.137 | 67 of 1,000 |
| 2028 | 0.096 | 0.070–0.122 | 60 of 1,000 |
| 2029 | 0.089 | 0.061–0.117 | 48 of 1,000 |

The 2027 mean saving of 109 ms reflects earlier admission in 67 cases. The model advances in one-second steps. The mean therefore does not imply a 109 ms improvement for an individual flow. These intervals describe variability under the synthetic generator. The calculation reuses the original traces and cannot validate the traffic assumptions independently.

## Supplement added after submission

[Wrong evidence](supplement/false-evidence.md) measures reports and certificates that are accepted but false, and the cost of asking for more than one confirmation. It is separate from the submitted letter and from the archived checksum manifest.

## Related Work and Attribution

The [original experiment archive](https://github.com/bariskapiyoldas/peaceful-routing-protocol/tree/e4233c4e2c9f931f21e1dc0d0f424f9bcf991291/research/evidence-aware-admission-2026-12-30) contains the per-case ZIP files. This standalone package preserves the archived scripts, aggregate CSV files and checksum manifest. It runs without PRP. The related [IETF Internet-Draft](https://datatracker.ietf.org/doc/draft-kapiyoldas-teas-recovery-capacity/) discusses capacity accounting during coordinator handover.

The [Apache License 2.0](LICENSE) covers this research software. The README reproduces the author’s article. The software license does not grant rights to the article.
