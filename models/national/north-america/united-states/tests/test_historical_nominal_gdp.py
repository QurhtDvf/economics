import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_data import parse_measuringworth_nominal_gdp


class HistoricalNominalGDPTests(unittest.TestCase):
    def test_parser_extracts_complete_1790_2020_annual_table(self):
        rows = "".join(
            f"<tr><td>{year}</td><td>{year * 10:,}</td><td>Plot</td></tr>"
            for year in range(1790, 2021)
        )
        parsed = parse_measuringworth_nominal_gdp("<table>" + rows + "</table>")
        self.assertEqual(len(parsed), 231)
        self.assertEqual(parsed[0]["year"], 1790)
        self.assertEqual(parsed[-1]["year"], 2020)
        self.assertEqual(parsed[0]["gdp_nominal_million_usd"], 17900.0)
        self.assertEqual(parsed[-1]["gdp_nominal_billion_usd"], 20.2)


if __name__ == "__main__":
    unittest.main()
