# Reproducing the Results

[Full manuscript](README.md) · [Implementation](recovery_evidence.py) · [Experimental methods](appendix/methods.md)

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

## Related Work and Attribution

The [original experiment archive](https://github.com/bariskapiyoldas/peaceful-routing-protocol/tree/e4233c4e2c9f931f21e1dc0d0f424f9bcf991291/research/evidence-aware-admission-2026-12-30) contains the per-case ZIP files. This standalone package preserves the archived scripts, aggregate CSV files and checksum manifest. It runs without PRP. The related [IETF Internet-Draft](https://datatracker.ietf.org/doc/draft-kapiyoldas-teas-recovery-capacity/) discusses capacity accounting during coordinator handover.

The [Apache License 2.0](LICENSE) covers this research software. The README reproduces the author’s manuscript. The software license does not grant rights to the manuscript.
