"""Deterministic annual UK transition-path model.

The model is a transparent nonlinear RBC/DSGE-style accounting core, not a
stochastic rational-expectations solution. All quantities are indices unless
otherwise noted. Gross investment is measured in the same GDP-index units as
output; capital is the net productive-capital stock.
"""

def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def simulate(cal, sc, years=40):
    if years < 1 or years > 500:
        raise ValueError("years must be 1..500")

    pr, hh, fi, mo, ex = (cal[k] for k in
        ("production", "households", "fiscal", "monetary", "external"))
    alpha, energy_share = pr["capital_share"], pr["energy_share"]
    labour_share = 1 - alpha - energy_share
    if min(alpha, energy_share, labour_share) <= 0:
        raise ValueError("Invalid production shares")

    y = float(cal["normalization"]["real_gdp_index"])
    population = float(cal["normalization"]["population_index"])
    depreciation = float(pr["depreciation"])
    ky = pr.get("capital_output_ratio")
    if ky is None or ky <= 0:
        ky = alpha / (1 / hh["discount_factor"] - 1 + depreciation)
    capital = y * ky
    energy = 0.20 * y
    debt = y * fi["debt_to_gdp"]
    rate = float(mo["policy_rate"])
    inflation = float(mo["inflation_target"])
    tfp = float(pr["tfp"])
    energy_efficiency = float(pr["energy_efficiency"])

    hours_index = hh.get("hours_per_worker", 37.5) / 37.5
    labour_trend = population * hh["participation"] * hours_index
    initial_wage = labour_share * y / max(labour_trend, 1e-12)
    # Scale TFP once so the production function exactly matches the observed
    # base-year GDP index and the calibrated initial net capital stock.
    tfp_scale = y / (tfp * capital**alpha * labour_trend**labour_share
                     * (energy * energy_efficiency)**energy_share)

    investment_share = float(pr.get("gross_investment_share", 0.18))
    adjustment = clamp(float(pr.get("investment_adjustment_speed", 0.25)), 0.01, 1.0)
    output = []

    for t in range(years + 1):
        if t:
            population *= 1 + sc["population_growth"]
            labour_trend *= 1 + sc["population_growth"] + sc["labour_growth"]
            tfp *= 1 + sc["tfp_growth"]
            energy_efficiency *= 1 + sc["energy_efficiency_growth"]
            energy = max(1.0, energy * (1 + sc["energy_efficiency_growth"] * 0.25))

        wage_reference = max(0.05, labour_share * y / max(labour_trend, 1e-12))
        labour = max(1.0, labour_trend * clamp(
            (wage_reference / max(initial_wage, 1e-12))**hh["labour_elasticity"],
            0.85, 1.15))
        y_prod = max(1.0, tfp_scale * tfp * capital**alpha
                     * labour**labour_share
                     * (energy * energy_efficiency)**energy_share)

        government_share = clamp(fi["government_share"] + sc["government_shock"], 0.05, 0.40)
        government = y_prod * government_share
        net_exports = y_prod * (ex["net_exports_share"]
                               + sc["trade_shock"] * (1 + ex["trade_elasticity"]))

        # The first observation reproduces the actual GFCF/GDP calibration.
        # Thereafter gross investment replaces depreciated capital and closes
        # part of the gap to the calibrated net-capital/output target.
        if t == 0:
            investment = investment_share * y_prod
        else:
            target_capital = ky * y_prod
            investment = (depreciation * capital
                          + adjustment * (target_capital - capital)
                          + sc["investment_shock"] * y_prod)
        investment = clamp(investment, 0.0, max(0.0, y_prod - government - net_exports))
        consumption = max(0.0, y_prod - investment - government - net_exports)

        output_gap = y_prod / max(y, 1e-12) - 1
        inflation = clamp(mo["inflation_target"] + 0.12 * output_gap, -0.02, 0.15)
        rate_target = max(0.0, mo["policy_rate"] + sc["policy_rate_shock"]
            + mo["taylor_inflation"] * (inflation - mo["inflation_target"])
            + mo["taylor_output"] * output_gap)
        rate = mo["smoothing"] * rate + (1 - mo["smoothing"]) * rate_target

        taxes = fi["tax_rate"] * y_prod
        interest = rate * debt
        deficit = government + interest - taxes
        debt_next = max(0.0, debt + deficit)
        capital_next = max(1e-9, (1 - depreciation) * capital + investment)

        sectoral_output = {
            name: y_prod * share for name, share in cal["sectors"].items()
        }
        resource_residual = y_prod - consumption - investment - government - net_exports
        output.append({
            "year": cal["base_year"] + t,
            "gdp_index": round(y_prod, 8),
            "consumption": round(consumption, 8),
            "investment": round(investment, 8),
            "investment_share": round(investment / max(y_prod, 1e-12), 8),
            "government": round(government, 8),
            "net_exports": round(net_exports, 8),
            "capital": round(capital, 8),
            "capital_output_ratio": round(capital / max(y_prod, 1e-12), 8),
            "capital_next": round(capital_next, 8),
            "labour": round(labour, 8),
            "population_index": round(population, 8),
            "tfp": round(tfp, 8),
            "energy_efficiency": round(energy_efficiency, 8),
            "wage_index": round(labour_share * y_prod / max(labour, 1e-12), 8),
            "inflation": round(inflation, 8),
            "policy_rate": round(rate, 8),
            "debt": round(debt, 8),
            "debt_to_gdp": round(debt_next / max(y_prod, 1e-12), 8),
            "fiscal_balance": round(-deficit, 8),
            "sectoral_output": {k: round(v, 8) for k, v in sectoral_output.items()},
            "resource_residual": round(resource_residual, 10)
        })
        y, capital, debt = y_prod, capital_next, debt_next

    return output
