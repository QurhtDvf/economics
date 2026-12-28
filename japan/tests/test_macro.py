import unittest
from src.models.macro.potential_output import output_gap, potential_output, update_capital_stock
from src.models.macro.state_space import predict_gap


class MacroPrimitiveTests(unittest.TestCase):
    def test_output_gap_zero_at_potential(self):
        y = potential_output(1.0, 100.0, 80.0)
        self.assertAlmostEqual(output_gap(y, y), 0.0)

    def test_capital_accumulation(self):
        self.assertAlmostEqual(update_capital_stock(100, 10, 0.1), 100)

    def test_gap_prediction(self):
        self.assertAlmostEqual(predict_gap(0.02, 0.5), 0.01)


if __name__ == "__main__":
    unittest.main()
