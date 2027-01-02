import csv
from pathlib import Path
import unittest

from recovery_evidence import CONFIGS, generate
from false_evidence import NOMINAL, POLICIES, faulty, run

ROOT = Path(__file__).resolve().parent


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


class FalseEvidenceTests(unittest.TestCase):
    def test_without_faults_the_archived_nominal_results_return(self):
        rows = {(r["seed"], r["policy"]): r for r in run() if r["fault"] == "none"}
        for seed in (2027, 2028, 2029):
            archived = [r for r in read(ROOT / "results" / f"summary-{seed}.csv")
                        if r["config"] == "nominal" and r["policy"] in POLICIES]
            self.assertEqual(len(archived), 3)
            for old in archived:
                new = rows[seed, old["policy"]]
                for field in ("admitted", "unsafe_cases"):
                    self.assertEqual(new[field], int(old[field]))
                self.assertEqual(new["restricted_wait"], float(old["restricted_wait"]))

    def test_faults_change_reports_but_not_the_true_backlog(self):
        clean = generate(202700007, NOMINAL)
        for fault, amount in (("understated", 0.5), ("false_empty", 1)):
            trace = faulty(202700007, fault, amount)
            self.assertEqual(trace.actual, clean.actual)
            self.assertEqual([r.received for r in trace.reports],
                             [r.received for r in clean.reports])
        self.assertTrue(all(r.backlog == 0 for r in trace.reports))

    def test_unfenced_trace_keeps_injecting(self):
        trace = faulty(202700007, "false_fence", 1)
        self.assertEqual(trace.actual, generate(202700007, CONFIGS[-1]).actual)
        self.assertIsNotNone(trace.fence_received)

    def test_recorded_table_matches_a_new_run(self):
        recorded = read(ROOT / "results" / "false-evidence.csv")
        self.assertEqual(recorded, [{k: str(v) for k, v in row.items()} for row in run()])


if __name__ == "__main__":
    unittest.main()
