#!/usr/bin/env python3
"""Build transparent colonial benchmark panels and update modern FRED observations."""
from __future__ import annotations
import csv
import io
import json
from datetime import datetime, timezone
from pathlib import Path
import requests
from colonial_integrated_model import main as build_integrated_colonial_model
from build_virginia_tithables import build as build_virginia_tithable_observations
from build_archival_microdata import main as build_archival_microdata

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SERIES = ["GDPC1", "CPIAUCSL", "UNRATE", "FEDFUNDS", "POPTHM"]
BASE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"

def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)

def build_colonial_population_regions() -> int:
    """Aggregate the transcribed colony rows without double-counting historical mergers."""
    source = read_csv(DATA / "colonial_population_by_colony.csv")
    groups = {
        "New England": {"Maine", "New Hampshire", "Plymouth", "Massachusetts", "Rhode Island", "Connecticut"},
        "Middle Colonies": {"New York", "New Jersey", "Pennsylvania", "Delaware"},
        "Upper South": {"Maryland", "Virginia"},
        "Lower South": {"North Carolina", "South Carolina", "Georgia"},
    }
    years = sorted({r["year"] for r in source}, key=int)
    output = []
    for year in years:
        for region, colonies in groups.items():
            observations = [
                int(r["population_estimate_persons"])
                for r in source
                if r["year"] == year and r["colony_or_historical_unit"] in colonies
                and r["population_estimate_persons"].strip()
            ]
            output.append({
                "year": year,
                "region": region,
                "population_estimate_persons": sum(observations) if observations else "",
                "data_class": "historical_estimate" if observations else "not_available",
                "source_id": "HSUS_Z1_19",
                "notes": "Regional sum of transcribed colony rows. Vermont Kentucky and Tennessee excluded. Maine and Plymouth are handled according to source merger notes. Native American populations are not represented."
            })
    write_csv(DATA / "colonial_population_by_region.csv", output, list(output[0].keys()))
    return len(output)

def build_colonial_panel() -> int:
    """Join only exact matching historical benchmark years; never interpolate."""
    population = read_csv(DATA / "colonial_population_by_region.csv")
    income = read_csv(DATA / "colonial_income_per_capita.csv")
    pop_index = {(r["year"], r["region"]): r for r in population}
    output = []
    for inc in income:
        key = (inc["year"], inc["region"])
        pop = pop_index.get(key)
        population_value = None
        aggregate_income = None
        if pop and pop["population_estimate_persons"].strip():
            population_value = int(pop["population_estimate_persons"])
            aggregate_income = round(float(inc["value"]) * population_value, 2)
        output.append({
            "year": inc["year"],
            "region": inc["region"],
            "population_persons": population_value if population_value is not None else "",
            "nominal_income_per_capita_gbp": inc["value"],
            "derived_nominal_personal_income_million_gbp": round(aggregate_income / 1_000_000, 6) if aggregate_income is not None else "",
            "population_data_class": pop["data_class"] if pop else "not_available_at_matching_year",
            "income_data_class": inc["data_class"],
            "derivation": "per_capita_income_times_population" if aggregate_income is not None else "not_calculated_no_same_year_population",
            "source_population": pop["source_id"] if pop else "",
            "source_income": inc["source_id"],
            "notes": "Benchmark period estimates; aggregate income is a derived approximation and is not GDP. No interpolation is applied."
        })
    write_csv(DATA / "colonial_regional_panel.csv", output, list(output[0].keys()))
    return len(output)

def fetch_series(series: str) -> list[dict[str, str]]:
    response = requests.get(BASE.format(series=series), timeout=45)
    response.raise_for_status()
    reader = csv.DictReader(io.StringIO(response.text))
    rows = []
    for row in reader:
        date = row.get("observation_date") or row.get("DATE")
        value = row.get(series)
        if not date or not value or value in (".", ""):
            continue
        try:
            float(value)
        except ValueError:
            continue
        rows.append({"date": date, "series": series, "value": value})
    if not rows:
        raise RuntimeError(f"No observations returned for {series}")
    return rows

def main() -> None:
    population_region_count = build_colonial_population_regions()
    colonial_count = build_colonial_panel()
    from build_historical_evidence import build_colonial_gdp
    colonial_gdp_count = build_colonial_gdp()
    virginia_tithable_count = build_virginia_tithable_observations()
    archival_microdata_counts = build_archival_microdata()
    integrated_counts = build_integrated_colonial_model()
    labor_model_count = integrated_counts["labor"]
    colonial_gdp_count = integrated_counts["national_gdp"]
    all_rows = []
    failures = []
    for series in SERIES:
        try:
            all_rows.extend(fetch_series(series))
            print(f"{series}: downloaded")
        except Exception as exc:
            failures.append(f"{series}: {exc}")
    if failures:
        raise RuntimeError("FRED update aborted; existing panel was not replaced. " + "; ".join(failures))
    all_rows.sort(key=lambda x: (x["date"], x["series"]))
    write_csv(DATA / "fred_observations.csv", all_rows, ["date", "series", "value"])
    metadata_path = DATA / "series_metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["generated_at_utc"] = datetime.now(timezone.utc).isoformat()
    metadata["observation_count"] = len(all_rows)
    metadata["colonial_population_region_rows"] = population_region_count
    metadata["colonial_benchmark_rows"] = colonial_count
    metadata["colonial_labor_model_rows"] = labor_model_count
    metadata["colonial_gdp_reconstruction_rows"] = colonial_gdp_count
    metadata["colonial_gdp_labor_model_rows"] = integrated_counts["gdp"]
    metadata["colonial_method"] = "Integrated 1650-1774 population and legal-status evidence feed labor supply; GDP is reconstructed from annual 13-colony gross output less intermediate consumption in agriculture, manufacturing, trade, and other services. Population informs labor supply only. Colony-sector shares, productivity and input ratios remain explicit calibration assumptions pending archival production and price series."
    metadata["colonial_integrated_model"] = integrated_counts
    metadata["virginia_tithable_validation_rows"] = virginia_tithable_count
    metadata["archival_microdata"] = archival_microdata_counts
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {population_region_count} regional population rows, {colonial_count} colonial income rows, {labor_model_count} labor model rows, {colonial_gdp_count} colonial GDP reconstruction rows, {virginia_tithable_count} Virginia tithable validation rows, and {len(all_rows)} FRED observations.")

if __name__ == "__main__":
    main()
