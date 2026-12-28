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
    def test_colony_source_rows_reproduce_1650_new_england_aggregate(self):
        source = rows("colonial_population_by_colony.csv")
        vals = [int(r["population_estimate_persons"]) for r in source
                if r["year"] == "1650" and r["colony_or_historical_unit"] in
                {"Maine", "New Hampshire", "Plymouth", "Massachusetts", "Rhode Island", "Connecticut"}]
        self.assertEqual(sum(vals), 22832)
        vermont = next(r for r in source if r["year"] == "1770" and r["colony_or_historical_unit"] == "Vermont")
        self.assertEqual(vermont["included_in_original_13"], "false")

    def test_population_source_totals_are_reconciled_and_residuals_preserved(self):
        data = rows("colonial_population_reconciliation.csv")
        for r in data:
            self.assertEqual(
                int(r["source_table_total_persons"]) - int(r["out_of_scope_VT_KY_TN_persons"]),
                int(r["original_13_region_sum_persons"]) + int(r["reconciliation_residual_persons"])
            )
        self.assertEqual(max(abs(int(r["reconciliation_residual_persons"])) for r in data), 50)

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

    def test_welfare_ratio_is_a_separate_real_purchasing_power_measure(self):
        data = rows("colonial_welfare_ratio.csv")
        ne_1650 = next(r for r in data if r["year"] == "1650" and r["region"] == "New England")
        self.assertAlmostEqual(float(ne_1650["welfare_ratio_barebones_baskets_per_family_of_four"]), 1.13)
        all_1774 = next(r for r in data if r["year"] == "1774" and r["region"] == "All 13 Colonies")
        self.assertAlmostEqual(float(all_1774["welfare_ratio_barebones_baskets_per_family_of_four"]), 3.29)

    def test_age_structure_benchmarks_are_not_mislabeled_as_region_aggregates(self):
        data = rows("colonial_age_structure.csv")
        ny = [r for r in data if r["region"] == "New York"]
        self.assertEqual([r["year"] for r in ny], ["1703", "1723", "1746", "1749", "1756", "1771"])
        self.assertTrue(all(r["geography"] == "colony" for r in ny))
        all_colonies = next(r for r in data if r["geography"] == "all_colonies")
        self.assertEqual(float(all_colonies["share_pct"]), 50.0)

    def test_derived_income_panel_uses_exact_year_matches_only(self):
        data = rows("colonial_regional_panel.csv")
        ne_1700 = next(r for r in data if r["year"] == "1700" and r["region"] == "New England")
        self.assertEqual(int(ne_1700["population_persons"]), 92763)
        self.assertAlmostEqual(float(ne_1700["derived_nominal_personal_income_million_gbp"]), 0.714275, places=6)
        ne_1675 = next(r for r in data if r["year"] == "1675" and r["region"] == "New England")
        self.assertEqual(ne_1675["population_persons"], "")
        self.assertEqual(ne_1675["derived_nominal_personal_income_million_gbp"], "")
        self.assertEqual(ne_1675["derivation"], "not_calculated_no_same_year_population")

    def test_1774_labor_force_and_income_benchmarks_reconcile(self):
        data = rows("colonial_labor_income_1774.csv")
        total = next(r for r in data if r["region"] == "All 13 Colonies")
        regions = [r for r in data if r["region"] != "All 13 Colonies"]
        self.assertEqual(int(total["free_labor_force_persons"]), 538812)
        self.assertEqual(int(total["total_labor_force_persons"]), 800021)
        self.assertEqual(int(total["enslaved_labor_force_persons"]), 261209)
        self.assertEqual(int(total["enslaved_population_persons"]), 416822)
        self.assertEqual(sum(int(r["total_labor_force_persons"]) for r in regions), 800021)
        self.assertEqual(sum(int(r["enslaved_labor_force_persons"]) for r in regions), 261209)
        self.assertAlmostEqual(sum(int(r["enslaved_population_persons"]) for r in regions), 416822, delta=1)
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
