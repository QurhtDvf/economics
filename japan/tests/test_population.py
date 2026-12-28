import unittest
from src.models.population.cohort import project_population


class PopulationProjectionTests(unittest.TestCase):
    def test_ageing_and_births(self):
        population = {"female": {0: 10, 20: 100}, "male": {0: 10, 20: 100}}
        mortality = {"female": {}, "male": {}}
        migration = {"female": {}, "male": {}}
        result = project_population(population, mortality, migration, {20: 0.1})
        self.assertAlmostEqual(result["female"][21], 100)
        self.assertAlmostEqual(result["male"][21], 100)
        self.assertAlmostEqual(result["female"][0], 5)
        self.assertAlmostEqual(result["male"][0], 5)

    def test_invalid_mortality_rejected(self):
        with self.assertRaises(ValueError):
            project_population({"female": {10: 100}}, {"female": {10: 1.2}},
                               {"female": {}}, {})


if __name__ == "__main__":
    unittest.main()
