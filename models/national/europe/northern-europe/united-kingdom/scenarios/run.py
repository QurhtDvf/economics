from models.dsge.core import simulate
from models.dsge.calibration import load_calibration,load_scenario

def run(name="baseline",years=40,calibration_source="baseline"):
    cal=load_calibration(calibration_source)
    scenario=load_scenario(name)
    growth_inputs=cal.pop("_historical_scenario_growth_inputs",{})
    if calibration_source=="historical":
        for key,value in growth_inputs.items():
            if value is not None:scenario[key]=value
    return simulate(cal,scenario,years)
