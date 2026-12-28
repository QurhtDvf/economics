#!/usr/bin/env python3
"""Rebuild the colonial real-GDP benchmark/backcast from cited inputs.

The 0.6% rate and c.1774 GDP-per-capita anchor are published by McCusker's
HSUS Cambridge chapter (Tables Eg217-222 and accompanying text). This is a
mechanical benchmark backcast, not an independently observed annual GDP series.
"""
from __future__ import annotations
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

def read_rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write_rows(path: Path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def build_colonial_gdp():
    # c.1774 published historical benchmark in constant 2003 USD.
    anchor_year, anchor_population, anchor_pc_gdp = 1774, 2_376_399, 1_430.0
    annual_pc_growth = 0.006
    population_by_year = {}
    for row in read_rows(DATA / "colonial_population_by_region.csv"):
        year = int(row["year"])
        value = row["population_estimate_persons"].strip()
        if value:
            population_by_year[year] = population_by_year.get(year, 0) + int(value)

    output = []
    for year in sorted(y for y in population_by_year if 1650 <= y <= 1770):
        population = population_by_year[year]
        pc_gdp = anchor_pc_gdp / ((1 + annual_pc_growth) ** (anchor_year - year))
        output.append({
            "year": year,
            "population_persons": population,
            "real_gdp_per_capita_2003_usd": round(pc_gdp, 2),
            "real_gdp_2003_usd": round(pc_gdp * population),
            "annual_pc_gdp_growth_assumption_pct": 0.6,
            "data_class": "source_constrained_backcast",
            "benchmark_source_id": "HSUS_CAMBRIDGE_EG217_222",
            "population_source_id": "HSUS_1975_Z1_19",
            "is_direct_gdp_observation": "false",
            "method_note": "Per-capita GDP backcast from the c.1774 published benchmark at 0.6% annual compound growth; aggregate GDP multiplies by the decennial colonial population. Not an independently observed annual GDP series. Population is the four-region thirteen-colony aggregation and excludes Vermont Kentucky and Tennessee, which are present in the broader HSUS table total."
        })
    output.append({
        "year": anchor_year,
        "population_persons": anchor_population,
        "real_gdp_per_capita_2003_usd": anchor_pc_gdp,
        "real_gdp_2003_usd": round(anchor_pc_gdp * anchor_population),
        "annual_pc_gdp_growth_assumption_pct": "",
        "data_class": "published_historical_benchmark",
        "benchmark_source_id": "HSUS_CAMBRIDGE_EG217_222",
        "population_source_id": "LINDERT_WILLIAMSON_2014_TABLE1",
        "is_direct_gdp_observation": "false",
        "method_note": "Published c.1774 real GDP-per-capita estimate in 2003 dollars multiplied by the 1774 population benchmark; not a modern national-accounts observation. The 1774 population anchor is the Lindert-Williamson thirteen-colony total."
    })
    write_rows(DATA / "colonial_gdp_reconstruction.csv", output)
    return len(output)

if __name__ == "__main__":
    print("Colonial GDP benchmark/backcast records:", build_colonial_gdp())
