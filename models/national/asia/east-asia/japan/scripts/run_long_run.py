"""Backward-compatible entry point for the completed long-run GDP model."""
from pathlib import Path
import json, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from build_long_run import run, write_outputs
if __name__=="__main__":
    horizon=int(sys.argv[1]) if len(sys.argv)>1 else 20
    result=run(horizon=horizon)
    write_outputs(result)
    print(json.dumps({k:v for k,v in result.items() if k not in ("history","forecast","factor_diagnostics")},ensure_ascii=False,indent=2))
