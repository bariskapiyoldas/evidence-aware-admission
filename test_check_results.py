import tempfile
import unittest
from pathlib import Path

from check_results import check, interval
from verify import ROOT, manifest


class ResultChecks(unittest.TestCase):
    def test_manifest_coverage(self):
        lines = (ROOT / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(manifest(lines)), 11)
        with self.assertRaises(ValueError):
            manifest(lines[:-1] + [lines[0]])

    def test_paired_interval(self):
        self.assertEqual(interval([2, 2, 2]), (2, 2, 2))
        center, low, high = interval([0, 2])
        self.assertEqual(center, 1)
        self.assertAlmostEqual(low, -0.96)
        self.assertAlmostEqual(high, 2.96)

    def test_bad_records(self):
        header = "config,case,seed,policy,first,wait\n"
        record = "nominal,0,2027,drain,,24\n"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for bad in (record + record, record.replace("2027", "2028"),
                        record.replace("24", "23"), record.replace("drain", "other")):
                with self.subTest(record=bad), self.assertRaises(ValueError):
                    (root / "cases-2027.csv").write_text(header + bad)
                    check(root, 2027)
