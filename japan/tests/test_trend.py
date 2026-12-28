import csv
import tempfile
import unittest
from pathlib import Path
import numpy as np
from src.estimation.trend import hp_filter, estimate_ar1, run


class TrendModelTests(unittest.TestCase):
    def test_hp_filter_returns_smooth_trend_and_gap(self):
        y = np.log(np.array([100, 101, 100.5, 102, 103, 102.5, 104, 105, 106, 105.5]))
        trend = hp_filter(y, 1600)
        self.assertEqual(len(trend), len(y))
        self.assertTrue(np.all(np.isfinite(trend)))
        self.assertLess(float(np.std(np.diff(trend, n=2))), float(np.std(np.diff(y, n=2))))

    def test_ar1_is_bounded(self):
        rho, sigma = estimate_ar1(np.array([0.01, 0.02, 0.015, 0.01, 0.005]))
        self.assertGreaterEqual(rho, -0.2)
        self.assertLessEqual(rho, 0.98)
        self.assertGreaterEqual(sigma, 0)

    def test_run_produces_requested_forecast_horizon(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "growth.csv"
            with path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["quarter", "gdp_qoq_sa_percent"])
                for i in range(12):
                    writer.writerow([f"2020-Q{(i % 4) + 1}", 0.2 if i % 2 == 0 else 0.1])
            result = run(path, horizon=6)
            self.assertEqual(len(result["history"]), 12)
            self.assertEqual(len(result["forecast"]), 6)
            self.assertTrue(all(x["lower_95"] <= x["gdp_index"] <= x["upper_95"] for x in result["forecast"]))


if __name__ == "__main__":
    unittest.main()
