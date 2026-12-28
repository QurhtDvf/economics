from models.dsge.core import simulate
from models.dsge.calibration import load_calibration,load_scenario
def run(name="baseline",years=40): return simulate(load_calibration(),load_scenario(name),years)
