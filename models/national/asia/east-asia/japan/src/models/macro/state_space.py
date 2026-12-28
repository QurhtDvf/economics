"""Small state-space building blocks for the output-gap process.

This module currently provides only the deterministic prediction step.
A complete filter and measurement equations require official quarterly
series and a documented revision-vintage policy.
"""


def predict_gap(previous_gap, persistence, shock=0.0):
    """AR(1) prediction: x[t] = rho*x[t-1] + epsilon[t]."""
    if not -1 < persistence < 1:
        raise ValueError("persistence must lie strictly between -1 and 1")
    return persistence * previous_gap + shock
