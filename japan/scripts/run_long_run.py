"""Re-estimate long-run supply-side GDP and extend the forecast."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.estimation.long_run import run,write_result
if __name__=="__main__":
    result=run(ROOT/"data/historical/annual_factor_panel.csv",
               horizon=int(sys.argv[1]) if len(sys.argv)>1 else 10)
    write_result(result,ROOT/"data/estimated/long_run_model.json")
    print(json.dumps({k:v for k,v in result.items() if k not in ("history","forecast")},
                     ensure_ascii=False,indent=2))
