import csv
from pathlib import Path
import unittest

from confirmations import evaluate, inject_false, run
from false_evidence import NOMINAL, faulty
from recovery_evidence import evaluate as archived, generate

ROOT = Path(__file__).resolve().parent


class ConfirmationTests(unittest.TestCase):
    def test_one_confirmation_is_the_archived_rule(self):
        for case in range(300):
            for fault, amount in (("none", 0), ("false_empty", 0.05), ("false_fence", 1)):
                trace = faulty(202700000 + case, fault, amount)
                new, old = evaluate(trace, 1), archived(trace, "validated_bound")
                self.assertEqual((new["first"], new["exceed"]), (old["first"], old["exceed"]))

    def test_up_to_k_minus_one_false_reports_per_source_are_tolerated(self):
        for case in range(1000):
            trace = generate(202700000 + case, NOMINAL)
            for k in (2, 3):
                for count in range(k):
                    result = evaluate(inject_false(trace, count, case), k)
                    self.assertEqual(result["exceed"], 0, (case, k, count))

    def test_k_false_reports_can_still_exceed_capacity(self):
        for k in (1, 2, 3):
            self.assertTrue(any(
                evaluate(inject_false(generate(202700000 + case, NOMINAL), k, case), k)["exceed"]
                for case in range(1000)), k)

    def test_recorded_table_matches_a_new_run(self):
        with (ROOT / "results" / "confirmations.csv").open(newline="") as stream:
            recorded = list(csv.DictReader(stream))
        self.assertEqual(recorded, [{k: str(v) for k, v in row.items()} for row in run()])


if __name__ == "__main__":
    unittest.main()
