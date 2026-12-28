import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]

def load_calibration(source="baseline"):
    calibration=json.loads((ROOT/"data/parameters/calibration.json").read_text())
    if source=="baseline":
        return calibration
    if source!="historical":
        raise ValueError("calibration source must be 'baseline' or 'historical'")
    history_path=ROOT/"data/historical/historical_calibration.json"
    if not history_path.exists():
        raise FileNotFoundError("Historical calibration is not available; run scripts/calibrate_historical_model.py")
    history=json.loads(history_path.read_text())
    calibration["base_year"]=history["base_year"]
    calibration["normalization"].update(history.get("normalization",{}))
    for section,values in history.get("calibration_parameters",{}).items():
        for key,value in values.items():
            if value is not None:calibration[section][key]=value
    calibration["_historical_anchors"]=history.get("anchors",{})
    calibration["_historical_scenario_growth_inputs"]=history.get("scenario_growth_inputs",{})
    return calibration

def load_scenario(name):
    scenarios=json.loads((ROOT/"data/parameters/scenarios.json").read_text())
    if name not in scenarios: raise KeyError(f"Unknown scenario {name}; choose from {', '.join(scenarios)}")
    return scenarios[name]
