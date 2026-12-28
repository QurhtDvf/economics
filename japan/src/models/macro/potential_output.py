"""Transparent baseline production-function calculations."""
import math


def potential_output(productivity, capital_stock, labor_input, capital_share=0.35):
    """Cobb-Douglas potential output: A * K^alpha * L^(1-alpha)."""
    if productivity <= 0 or capital_stock <= 0 or labor_input <= 0:
        raise ValueError("Productivity, capital stock, and labor input must be positive")
    if not 0 < capital_share < 1:
        raise ValueError("capital_share must be between zero and one")
    return productivity * capital_stock**capital_share * labor_input**(1-capital_share)


def output_gap(real_gdp, potential_gdp):
    """Log output gap; positive means real GDP is above potential."""
    if real_gdp <= 0 or potential_gdp <= 0:
        raise ValueError("GDP values must be positive")
    return math.log(real_gdp) - math.log(potential_gdp)


def update_capital_stock(previous_stock, gross_investment, depreciation_rate):
    """Per-period perpetual-inventory update: K[t]=(1-delta)K[t-1]+I[t]."""
    if previous_stock < 0 or gross_investment < 0:
        raise ValueError("Capital stock and investment cannot be negative")
    if not 0 <= depreciation_rate <= 1:
        raise ValueError("Depreciation rate must be between zero and one")
    return previous_stock * (1-depreciation_rate) + gross_investment
