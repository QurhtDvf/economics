"""Run a minimal smoke test of the model primitives."""
from pathlib import Path
import sys

# Allow execution as: python scripts/run_model.py from the japan/ directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.models.macro.potential_output import potential_output, output_gap
from src.models.macro.state_space import predict_gap


def main():
    potential = potential_output(1.0, 100.0, 80.0)
    print({
        "potential_output_index": round(potential, 4),
        "output_gap_at_real_gdp_102": round(output_gap(102.0, potential), 6),
        "next_gap_if_ar1": round(predict_gap(0.01, 0.7), 6),
        "status": "primitive smoke test only; no official data loaded",
    })


if __name__ == "__main__":
    main()
