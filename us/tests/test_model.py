import csv
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

def rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

class ColonialReconstructionTests(unittest.TestCase):
    def test_population_is_regional_and_not_annualized(self):
        data = rows("colonial_population_by_region.csv")
        years = sorted({int(r["year"]) for r in data})
        self.assertEqual(years, list(range(1650, 1781, 10)))
        self.assertEqual(len(data), len(years) * 4)
        self.assertEqual(len([r for r in data if r["year"] == "1650" and r["region"] == "New England"]), 1)
        ne_1650 = next(r for r in data if r["year"] == "1650" and r["region"] == "New England")
        self.assertEqual(int(ne_1650["population_estimate_persons"]), 22832)
        self.assertEqual(ne_1650["data_class"], "historical_estimate")

    def test_missing_region_is_not_encoded_as_zero(self):
        data = rows("colonial_population_by_region.csv")
        lower_south_1650 = next(r for r in data if r["year"] == "1650" and r["region"] == "Lower South")
        self.assertEqual(lower_south_1650["population_estimate_persons"], "")

    def test_1774_labor_force_and_income_benchmarks_reconcile(self):
        data = rows("colonial_labor_income_1774.csv")
        total = next(r for r in data if r["region"] == "All 13 Colonies")
        regions = [r for r in data if r["region"] != "All 13 Colonies"]
        self.assertEqual(int(total["free_labor_force_persons"]), 538812)
        self.assertEqual(int(total["total_labor_force_persons"]), 800021)
        self.assertEqual(sum(int(r["total_labor_force_persons"]) for r in regions), 800021)
        self.assertEqual(sum(int(r["population_total_persons"]) for r in regions), 2376399)
        self.assertAlmostEqual(sum(float(r["gross_total_income_million_usd_1774"]) for r in regions), 173.15, delta=0.02)

    def test_income_benchmarks_preserve_original_periods_and_units(self):
        data = rows("colonial_income_per_capita.csv")
        self.assertTrue(all(r["currency"] == "GBP_per_person" for r in data))
        self.assertIn("1650", {r["year"] for r in data})
        self.assertIn("1774", {r["year"] for r in data})
        self.assertTrue(all(r["data_class"] == "published_historical_benchmark" for r in data))

    def test_modern_data_metadata(self):
        metadata = json.loads((DATA / "series_metadata.json").read_text(encoding="utf-8"))
        for series in ("GDPC1", "CPIAUCSL", "UNRATE", "FEDFUNDS", "POPTHM"):
            self.assertIn("frequency", metadata["series"][series])
            self.assertIn("seasonal_adjustment", metadata["series"][series])

if __name__ == "__main__":
    unittest.main()
