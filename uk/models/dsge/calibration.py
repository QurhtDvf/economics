import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load_calibration():
    return json.loads((ROOT/"data/parameters/calibration.json").read_text())
def load_scenario(name):
    scenarios=json.loads((ROOT/"data/parameters/scenarios.json").read_text())
    if name not in scenarios: raise KeyError(f"Unknown scenario {name}; choose from {', '.join(scenarios)}")
    return scenarios[name]
