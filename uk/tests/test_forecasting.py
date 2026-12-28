import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from forecasting.level_shape_ridge import LevelShapeRidge
class TestForecast(unittest.TestCase):
 def test_horizon(self):
  y=LevelShapeRidge().forecast([10,12,11,13,11,13,12,14,12,14,13,15],6)
  self.assertEqual(len(y),6);self.assertTrue(all(v>0 for v in y))
 def test_short_sample(self):
  with self.assertRaises(ValueError):LevelShapeRidge().forecast([1,2,3])
if __name__=="__main__":unittest.main()
