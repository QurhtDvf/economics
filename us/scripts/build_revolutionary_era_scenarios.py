#!/usr/bin/env python3
"""Build an explicit, source-constrained real-income index scenario for 1774-1790.

The annual path is a scenario interpolation between published endpoint constraints,
not a sequence of observed annual GDP or income estimates.
"""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
START_YEAR = 1774
END_YEAR = 1790
ENDPOINTS = {
    "low": 61.0,   # 39% cumulative decline
    "base": 66.5,  # midpoint of the published conditional range
    "high": 72.0,  # 28% cumulative decline
}

def build():
    rows = []
    for scenario, endpoint in ENDPOINTS.items():
        for year in range(START_YEAR, END_YEAR + 1):
            elapsed = (year - START_YEAR) / (END_YEAR - START_YEAR)
            index = 100.0 * math.exp(math.log(endpoint / 100.0) * elapsed)
            rows.append({
                "year": year,
                "scenario": scenario,
                "real_per_capita_income_index_1774_100": round(index, 4),
                "endpoint_1790_index": endpoint,
                "cumulative_1774_1790_change_pct": round(endpoint - 100.0, 2),
                "data_class": "source_constrained_annual_scenario_not_observation",
                "source_id": "LINDERT_WILLIAMSON_NBER_WP17211_REVISED_2013",
                "source_url": "https://www.nber.org/papers/w17211",
                "method_note": "Annual geometric interpolation from 1774=100 to conditional 1790 endpoint range 61-72. The authors derive the 28-39% 1774-1790 real-income-per-capita decline conditionally by combining their 1774-1800 estimates with alternative published 1790s growth series. Annual values are model scenarios, not observed data; this is a real-income-per-capita index, not GDP level."
            })
    DATA.mkdir(parents=True, exist_ok=True)
    path = DATA / "revolutionary_era_income_scenarios.csv"
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)

if __name__ == "__main__":
    print({"revolutionary_era_income_scenario_rows": build()})
