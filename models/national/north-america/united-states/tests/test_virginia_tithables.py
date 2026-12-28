import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_virginia_tithables import build, read_rows


class VirginiaTithableTests(unittest.TestCase):
    def test_observations_are_unique_and_validation_only(self):
        rows = read_rows()
        ids = [row["observation_id"] for row in rows]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(rows)
        self.assertTrue(all(row["model_eligibility"] == "validation_only" for row in rows))
        self.assertTrue(all(row["source_url"].startswith("https://") for row in rows))

    def test_1770_gross_and_net_are_separate(self):
        rows = {row["observation_id"]: row for row in read_rows()}
        self.assertEqual(rows["VA_GW_TRURO_1770_GROSS"]["count_value"], "69")
        self.assertEqual(rows["VA_GW_TRURO_1770_NET"]["count_value"], "67")

    def test_summary_builder(self):
        count = build()
        self.assertEqual(count, len(read_rows()))
        summary = ROOT / "data" / "virginia_tithable_observation_summary.csv"
        with summary.open(encoding="utf-8", newline="") as f:
            self.assertEqual(len(list(csv.DictReader(f))), count)


if __name__ == "__main__":
    unittest.main()
