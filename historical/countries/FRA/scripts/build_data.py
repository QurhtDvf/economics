#!/usr/bin/env python3
"""Rebuild France's annual long-run GDP series from archived source extracts.

No network access is required. Population is log-linearly interpolated only
where MPD 2023 provides benchmark years rather than annual observations.
"""
from __future__ import annotations
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HIST = ROOT / "data" / "historical"
OUT = ROOT / "data" / "derived" / "france_long_run_annual.csv"

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

source = read_csv(HIST / "mpd2023_france.csv")
by_year = {int(r["year"]): r for r in source}
population = {
    int(r["year"]): float(r["population_thousands"])
    for r in source
    if r["population_thousands"].strip()
    and (int(r["year"]) in {1000, 1500, 1600, 1700} or int(r["year"]) >= 1820)
}
pop_years = sorted(population)

def population_at(year):
    if year in population:
        return population[year], "mpd_population_observation"
    left = max(y for y in pop_years if y < year)
    right = min(y for y in pop_years if y > year)
    t = (year - left) / (right - left)
    value = math.exp(math.log(population[left]) +
                     (math.log(population[right]) - math.log(population[left])) * t)
    return value, "log_interpolated_population_between_mpd_benchmarks"

rows = []
for year in range(1276, 2023):
    r = by_year[year]
    gdppc = float(r["gdp_per_capita_2011_international_dollars"])
    pop, pop_status = population_at(year)
    gdp_million = gdppc * pop / 1000.0
    if pop_status.startswith("log_"):
        status = "mpd_gdp_per_capita_x_log_interpolated_population"
    elif 1825 <= year <= 1860:
        status = "mpd_gdp_per_capita_x_mpd_smoothed_population"
    else:
        status = "mpd2023_gdp_per_capita_x_population"
    rows.append({
        "year": year, "gdp_per_capita_2011_int_dollars": gdppc,
        "population_thousands": pop, "population_status": pop_status,
        "mpd_real_gdp_million_2011_int_dollars": gdp_million,
        "atlas_linked_value_million_2011_int_dollars": gdp_million,
        "atlas_status": status, "source": "Maddison Project Database 2023",
        "growth_percent": ""
    })

last = rows[-1]["atlas_linked_value_million_2011_int_dollars"]
for r in read_csv(HIST / "insee_real_gdp_growth_2023_2025.csv"):
    growth = float(r["real_gdp_volume_growth_percent"])
    last *= 1.0 + growth / 100.0
    rows.append({
        "year": int(r["year"]), "gdp_per_capita_2011_int_dollars": "",
        "population_thousands": "", "population_status": "not_extended",
        "mpd_real_gdp_million_2011_int_dollars": "",
        "atlas_linked_value_million_2011_int_dollars": last,
        "atlas_status": "insee_official_real_gdp_growth_linked",
        "source": "INSEE national accounts in 2025", "growth_percent": growth
    })

OUT.parent.mkdir(parents=True, exist_ok=True)
fields = list(rows[0])
with OUT.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
print(f"Wrote {len(rows)} annual observations: {rows[0]['year']}–{rows[-1]['year']}")
