import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from colonial_labor_model import build_colonial_labor_model

def read_rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

class ColonialLaborModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build_colonial_labor_model()
        cls.rows = read_rows("colonial_labor_force_reconstruction.csv")

    def test_all_decennial_population_regions_have_three_scenarios(self):
        keys = {(r["year"], r["region"]) for r in self.rows}
        self.assertTrue(keys)
        for key in keys:
            scenarios = [r["scenario"] for r in self.rows if (r["year"], r["region"]) == key]
            self.assertEqual(set(scenarios), {"low", "base", "high"})

    def test_population_and_labor_force_accounting(self):
        for r in self.rows:
            pop = int(r["population_persons"])
            free_pop = int(r["free_population_persons_modeled"])
            enslaved_pop = int(r["enslaved_population_persons_modeled"])
            free_lf = int(r["free_labor_force_persons_modeled"])
            enslaved_lf = int(r["enslaved_labor_force_persons_modeled"])
            total_lf = int(r["total_labor_force_persons_modeled"])
            self.assertEqual(free_pop + enslaved_pop, pop)
            self.assertEqual(free_lf + enslaved_lf, total_lf)
            self.assertLessEqual(total_lf, pop)

    def test_occupation_shares_sum_to_one(self):
        for r in self.rows:
            shares = (float(r["agriculture_labor_share_assumed"])
                      + float(r["craft_manufacturing_labor_share_assumed"])
                      + float(r["trade_services_labor_share_assumed"]))
            self.assertAlmostEqual(shares, 1.0, places=3)

    def test_scenarios_are_not_labeled_as_observations(self):
        self.assertTrue(all(r["data_class"] == "scenario_model_estimate" for r in self.rows))
        self.assertTrue(all(r["confidence"] == "low" for r in self.rows))

    def test_scenario_order_is_monotonic_for_labor_supply(self):
        groups = {}
        for r in self.rows:
            groups.setdefault((r["year"], r["region"]), {})[r["scenario"]] = int(r["total_labor_force_persons_modeled"])
        for values in groups.values():
            self.assertLessEqual(values["low"], values["base"])
            self.assertLessEqual(values["base"], values["high"])

if __name__ == "__main__":
    unittest.main()
