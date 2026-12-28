#!/usr/bin/env python3
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scenarios.run import run
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--scenario",default="baseline")
 p.add_argument("--years",type=int,default=40)
 p.add_argument("--calibration",choices=["baseline","historical"],default="baseline")
 p.add_argument("--output")
 a=p.parse_args()
 rows=run(a.scenario,a.years,a.calibration)
 suffix="_historical_calibrated" if a.calibration=="historical" else ""
 dest=Path(a.output) if a.output else ROOT/"data/derived"/(a.scenario+suffix+".json")
 dest.parent.mkdir(parents=True,exist_ok=True)
 dest.write_text(json.dumps({"scenario":a.scenario,"calibration_source":a.calibration,"status":"model_simulation","series":rows},indent=2),encoding="utf-8")
 print(f"Wrote {len(rows)} rows to {dest}; calibration={a.calibration}; terminal GDP index={rows[-1]['gdp_index']:.3f}")
if __name__=="__main__":main()
