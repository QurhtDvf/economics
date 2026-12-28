import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class DataIntegrityTests(unittest.TestCase):
    def test_colonial_benchmarks_are_labeled(self):
        with (ROOT / "data" / "colonial_benchmarks.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual({r["year"] for r in rows}, {"1774"})
        self.assertTrue(all(r["data_class"] == "historical_benchmark" for r in rows))
        self.assertTrue(all(r["source"] for r in rows))

    def test_series_metadata_declares_frequency_and_adjustment(self):
        metadata = json.loads((ROOT / "data" / "series_metadata.json").read_text(encoding="utf-8"))
        for series in ("GDPC1", "CPIAUCSL", "UNRATE", "FEDFUNDS", "POPTHM"):
            self.assertIn("frequency", metadata["series"][series])
            self.assertIn("seasonal_adjustment", metadata["series"][series])

    def test_no_fabricated_colonial_annual_panel(self):
        path = ROOT / "data" / "fred_observations.csv"
        if path.exists():
            with path.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertTrue(all(int(r["date"][:4]) >= 1900 for r in rows))

if __name__ == "__main__":
    unittest.main()
