"""Run the Japan macro model from japan/ directory."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.estimation.trend import run
if __name__=="__main__": print(json.dumps(run(ROOT/"data/processed/gdp_growth.csv"),ensure_ascii=False,indent=2))
