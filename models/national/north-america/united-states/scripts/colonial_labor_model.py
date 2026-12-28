"""Compatibility wrapper for the integrated colonial labor model."""
from colonial_integrated_model import main as build_integrated_colonial_model

def build_colonial_labor_model():
    """Rebuild integrated outputs and return the labor-panel row count."""
    return build_integrated_colonial_model()["labor"]

if __name__ == "__main__":
    print("Integrated colonial labor model rows:", build_colonial_labor_model())
