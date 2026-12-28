import unittest
from src.models.population.grouped_cohort import project_groups


class GroupedCohortTests(unittest.TestCase):
    def test_projection_returns_requested_years(self):
        rows = project_groups(13.1, 73.3, 36.1, years=10)
        self.assertEqual(len(rows), 10)
        self.assertGreater(rows[-1]["total"], 0)

    def test_zero_births_and_migration_are_allowed(self):
        rows = project_groups(13.1, 73.3, 36.1, years=2, births=0, net_migration=0)
        self.assertEqual(len(rows), 2)


if __name__ == "__main__":
    unittest.main()
