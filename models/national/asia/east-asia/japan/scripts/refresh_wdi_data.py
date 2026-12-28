"""Refresh annual World Bank GDP and population observations.

The refresh is fail-closed: it requires a common, continuous year range beginning
in 1970 and refuses to replace a newer committed dataset with an older response.
"""
from __future__ import annotations
import csv
import json
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "historical" / "gdp_wdi_link.csv"
# Explicit source refresh trigger: [refresh-wdi] [refresh-ltes].
BASE_YEAR = 1970

def fetch_indicator(code: str) -> dict[int, float]:
    url = (
        "https://api.worldbank.org/v2/country/JPN/indicator/"
        f"{code}?date={BASE_YEAR}:2035&format=json&per_page=100"
    )
    request = Request(url, headers={"User-Agent": "QurhtDvf-economics-model/1.0"})
    with urlopen(request, timeout=45) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, list) or len(payload) < 2 or payload[1] is None:
        raise RuntimeError(f"World Bank API returned no observations for {code}")
    result = {}
    for item in payload[1]:
        if item.get("value") is None:
            continue
        year = int(item["date"])
        value = float(item["value"])
        if value > 0:
            result[year] = value
    return result

def main() -> None:
    gdp = fetch_indicator("NY.GDP.MKTP.KD")
    population = fetch_indicator("SP.POP.TOTL")
    years = sorted(set(gdp).intersection(population))
    if BASE_YEAR not in years:
        raise RuntimeError("World Bank GDP/population series has no common 1970 anchor")
    years = [year for year in years if year >= BASE_YEAR]
    if not years or years != list(range(BASE_YEAR, years[-1] + 1)):
        raise RuntimeError("World Bank common GDP/population years contain a gap")
    if years[-1] < 2025:
        raise RuntimeError(f"World Bank data ends at {years[-1]}, older than committed coverage")
    if OUTPUT.exists():
        with OUTPUT.open(encoding="utf-8-sig", newline="") as f:
            old = list(csv.DictReader(f))
        old_latest = max(int(row["year"]) for row in old)
        if years[-1] < old_latest:
            raise RuntimeError(f"Refusing to roll back WDI data from {old_latest} to {years[-1]}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["year", "gdp_constant_2015_usd", "population_million", "source_id", "quality_flag"])
        for year in years:
            writer.writerow([
                year,
                f"{gdp[year]:.2f}",
                f"{population[year] / 1_000_000:.6f}",
                "world_bank_wdi_ny_gdp_mktp_kd_sp_pop_totl",
                "observed_annual_growth" if year > BASE_YEAR else "anchor",
            ])
    print(f"Refreshed World Bank GDP/population observations: {years[0]}-{years[-1]} ({len(years)} years)")

if __name__ == "__main__":
    main()
