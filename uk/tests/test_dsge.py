import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from models.dsge.core import simulate
from models.dsge.calibration import load_calibration,load_scenario
class TestDSGE(unittest.TestCase):
 def test_identity_and_positive_output(self):
  r=simulate(load_calibration(),load_scenario("baseline"),25)
  self.assertEqual(len(r),26)
  self.assertTrue(all(x["gdp_index"]>0 and abs(x["resource_residual"])<1e-7 for x in r))
 def test_productivity_scenario(self):
  c=load_calibration();b=simulate(c,load_scenario("baseline"),25);p=simulate(c,load_scenario("productivity"),25)
  self.assertGreater(p[-1]["gdp_index"],b[-1]["gdp_index"])
 def test_ageing(self):
  r=simulate(load_calibration(),load_scenario("ageing"),20);self.assertLess(r[-1]["population_index"],r[0]["population_index"])

 def test_historical_calibration_is_applied(self):
  c=load_calibration("historical")
  self.assertEqual(c["base_year"],2025)
  self.assertGreater(c["production"]["capital_share"],0)
  self.assertGreater(c["production"]["depreciation"],0)
  r=simulate(c,load_scenario("baseline"),10)
  self.assertEqual(len(r),11)
  self.assertTrue(all(x["gdp_index"]>0 for x in r))

 def test_invalid_horizon(self):
  with self.assertRaises(ValueError):simulate(load_calibration(),load_scenario("baseline"),0)
if __name__=="__main__":unittest.main()
