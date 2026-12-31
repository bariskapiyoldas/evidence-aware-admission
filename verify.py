"""Regenerate the archived data in isolation and verify all eleven digests."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def main():
    with tempfile.TemporaryDirectory() as directory:
        out = Path(directory)
        for seed in (2027, 2028, 2029):
            subprocess.run([sys.executable, ROOT / "recovery_evidence.py", "--seed", str(seed)],
                           cwd=out, check=True, stdout=subprocess.DEVNULL)
        subprocess.run([sys.executable, ROOT / "sensitivity.py"], cwd=out, check=True)
        records = (ROOT / "SHA256SUMS").read_text().splitlines()
        if len(records) != 11:
            raise SystemExit("Incomplete checksum manifest")
        for record in records:
            expected, name = record.split()
            files = [out / name] if name.startswith("results/") else []
            if not name.startswith("results/cases-"):
                files.append(ROOT / name)
            for path in files:
                if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                    raise SystemExit(f"Checksum mismatch for {path}")
            print("OK", name)


if __name__ == "__main__":
    main()
