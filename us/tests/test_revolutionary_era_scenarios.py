import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
sys.path.insert(0, str(ROOT / "scripts"))
from build_revolutionary_era_scenarios import build

class RevolutionaryEraScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.count = build()
        with (DATA / "revolutionary_era_income_scenarios.csv").open(encoding="utf-8", newline="") as f:
            cls.rows = list(csv.DictReader(f))

    def test_full_annual_scenario_coverage_and_endpoints(self):
        self.assertEqual(self.count, 51)
        self.assertEqual(len(self.rows), 51)
        for scenario, endpoint in (("low", 61.0), ("base", 66.5), ("high", 72.0)):
            series = [r for r in self.rows if r["scenario"] == scenario]
            self.assertEqual([int(r["year"]) for r in series], list(range(1774, 1791)))
            self.assertAlmostEqual(float(series[0]["real_per_capita_income_index_1774_100"]), 100.0)
            self.assertAlmostEqual(float(series[-1]["real_per_capita_income_index_1774_100"]), endpoint)

    def test_scenarios_are_ordered_and_not_mislabeled_as_observations(self):
        for year in range(1774, 1791):
            values = {r["scenario"]: float(r["real_per_capita_income_index_1774_100"])
                      for r in self.rows if int(r["year"]) == year}
            self.assertLessEqual(values["low"], values["base"])
            self.assertLessEqual(values["base"], values["high"])
        self.assertTrue(all(r["data_class"] == "source_constrained_annual_scenario_not_observation"
                            for r in self.rows))
        self.assertTrue(all("not GDP level" in r["method_note"] for r in self.rows))

if __name__ == "__main__":
    unittest.main()
