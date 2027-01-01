"""Regenerate the archived data in isolation and verify all eleven digests."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
from check_results import check

ROOT = Path(__file__).resolve().parent


def manifest(records):
    required = {"plot_results.py", "test_recovery_evidence.py", "recovery_evidence.py",
                "sensitivity.py", "results/headroom-2027.csv"}
    required.update(f"results/{kind}-{seed}.csv" for kind in ("cases", "summary")
                    for seed in (2027, 2028, 2029))
    entries = [line.split() for line in records]
    if len(entries) != len(required) or {name for _, name in entries} != required:
        raise ValueError("Missing, duplicate or unexpected checksum entry")
    return entries


def main():
    with tempfile.TemporaryDirectory() as directory:
        out = Path(directory)
        for seed in (2027, 2028, 2029):
            subprocess.run([sys.executable, ROOT / "recovery_evidence.py", "--seed", str(seed)],
                           cwd=out, check=True, stdout=subprocess.DEVNULL)
        subprocess.run([sys.executable, ROOT / "sensitivity.py"], cwd=out, check=True)
        records = (ROOT / "SHA256SUMS").read_text().splitlines()
        for expected, name in manifest(records):
            files = [out / name] if name.startswith("results/") else []
            if not name.startswith("results/cases-"):
                files.append(ROOT / name)
            for path in files:
                if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                    raise SystemExit(f"Checksum mismatch for {path}")
            print("OK", name)
        for seed in (2027, 2028, 2029):
            check(out / "results", seed)


if __name__ == "__main__":
    main()
