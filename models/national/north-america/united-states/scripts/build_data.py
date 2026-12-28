#!/usr/bin/env python3
"""Build transparent colonial benchmark panels and update modern FRED observations."""
from __future__ import annotations
import csv
import io
import json
import re
from html.parser import HTMLParser
from datetime import datetime, timezone
from pathlib import Path
import requests
from colonial_integrated_model import main as build_integrated_colonial_model
from build_virginia_tithables import build as build_virginia_tithable_observations
from build_archival_microdata import main as build_archival_microdata
from colonial_13_colony_accounts import main as build_13_colony_accounts
from build_revolutionary_era_scenarios import build as build_revolutionary_era_scenarios

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SERIES = ["GDPC1", "GDP", "GDPCA", "B230RC0A052NBEA", "CPIAUCSL", "UNRATE", "FEDFUNDS", "POPTHM"]
MEASURINGWORTH_NOMINAL_GDP_URL = "https://www.measuringworth.com/datasets/usgdp/result.php?use%5B%5D=NOMINALGDP&year_result=2020&year_source=1790"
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

class _TableRows(HTMLParser):
    """Collect HTML table rows without a third-party parser."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in {"td", "th"} and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in {"td", "th"} and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.row:
                self.rows.append(self.row)
            self.row = None


def parse_measuringworth_nominal_gdp(html):
    parser = _TableRows()
    parser.feed(html)
    observations = {}
    for cells in parser.rows:
        if len(cells) < 2 or not re.fullmatch(r"\d{4}", cells[0]):
            continue
        year = int(cells[0])
        if not 1790 <= year <= 2020:
            continue
        raw = cells[1].replace(",", "").replace("$", "").strip()
        try:
            observations[year] = float(raw)
        except ValueError:
            continue
    if len(observations) < 220 or min(observations, default=0) != 1790 or max(observations, default=0) != 2020:
        raise RuntimeError("MeasuringWorth nominal GDP table did not return expected 1790-2020 coverage.")
    return [
        {"year": year, "gdp_nominal_million_usd": observations[year],
         "gdp_nominal_billion_usd": round(observations[year] / 1000, 6),
         "source": "MeasuringWorth; Johnston and Williamson; BEA from 1929",
         "data_class": "historical_estimate_pre_1929_official_nipa_link_1929_2020",
         "method_note": "1790-1928 historical reconstruction with benchmark estimates and interpolated annual values; 1929-2020 linked BEA nominal GDP. Current dollars; not level-comparable with the colonial 2003-dollar model."}
        for year in sorted(observations)
    ]


def build_historical_nominal_gdp(fred_rows):
    """Build 1790-present nominal GDP; keep the colonial real-dollar model separate."""
    response = requests.get(MEASURINGWORTH_NOMINAL_GDP_URL, timeout=60)
    response.raise_for_status()
    rows = parse_measuringworth_nominal_gdp(response.text)
    by_year = {}
    for row in fred_rows:
        if row["series"] == "GDP":
            year = int(row["date"][:4])
            if year >= 2021:
                by_year.setdefault(year, []).append(float(row["value"]))
    for year, quarterly_saar in sorted(by_year.items()):
        if len(quarterly_saar) == 4:
            annual_billions = sum(quarterly_saar) / 4
            rows.append({
                "year": year,
                "gdp_nominal_million_usd": round(annual_billions * 1000, 3),
                "gdp_nominal_billion_usd": round(annual_billions, 6),
                "source": "FRED GDP; BEA NIPA quarterly nominal GDP",
                "data_class": "official_quarterly_series_annualized_to_calendar_year",
                "method_note": "Arithmetic mean of four quarterly GDP observations reported at seasonally adjusted annual rates; current dollars."
            })
    rows.sort(key=lambda row: int(row["year"]))
    if rows[-1]["year"] < 2021:
        raise RuntimeError("FRED did not return a complete post-2020 annual nominal GDP observation.")
    write_csv(DATA / "historical_gdp_nominal_1790_present.csv", rows, list(rows[0].keys()))
    return len(rows)


def build_annual_real_gdp_per_capita(fred_rows):
    """Join BEA annual real GDP to BEA's matching annual population denominator."""
    real_gdp = {}
    population = {}
    for row in fred_rows:
        year = int(row["date"][:4])
        if row["series"] == "GDPCA":
            real_gdp[year] = float(row["value"])
        elif row["series"] == "B230RC0A052NBEA":
            population[year] = float(row["value"])
    years = sorted(set(real_gdp) & set(population))
    if not years or years[0] > 1929 or years[-1] < 2024:
        raise RuntimeError("BEA annual real GDP and population do not have expected 1929-present overlap.")
    rows = []
    for year in years:
        # GDPCA is billions of chained 2017 dollars; BEA population is thousands.
        # Their ratio multiplied by 1,000 is thousands of chained dollars per person.
        per_capita = real_gdp[year] / population[year] * 1000
        rows.append({
            "year": year,
            "real_gdp_billions_chained_2017_usd": round(real_gdp[year], 3),
            "population_thousands_persons": round(population[year], 3),
            "real_gdp_per_capita_thousand_chained_2017_usd": round(per_capita, 6),
            "source": "BEA NIPA via FRED: GDPCA and B230RC0A052NBEA",
            "data_class": "official_annual_bea_series_derived_per_capita",
            "method_note": "Real GDP divided by BEA annual population (resident population plus armed forces overseas). GDP is billions of chained 2017 dollars; population is thousands; derived per-capita unit is thousands of chained 2017 dollars per person."
        })
    write_csv(DATA / "historical_real_gdp_per_capita_1929_present.csv", rows, list(rows[0].keys()))
    return rows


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
    colony_accounts_counts = build_13_colony_accounts()
    revolutionary_scenario_rows = build_revolutionary_era_scenarios()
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
    historical_gdp_rows = build_historical_nominal_gdp(all_rows)
    historical_rows = read_csv(DATA / "historical_gdp_nominal_1790_present.csv")
    all_rows.extend({"date": str(r["year"]) + "-01-01", "series": "GDPHIST",
                     "value": str(r["gdp_nominal_billion_usd"])} for r in historical_rows)
    real_pc_rows = build_annual_real_gdp_per_capita(all_rows)
    all_rows.extend({"date": str(r["year"]) + "-01-01", "series": "GDPPC_REAL",
                     "value": str(r["real_gdp_per_capita_thousand_chained_2017_usd"])} for r in real_pc_rows)
    all_rows.sort(key=lambda x: (x["date"], x["series"]))
    write_csv(DATA / "fred_observations.csv", all_rows, ["date", "series", "value"])
    metadata_path = DATA / "series_metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["generated_at_utc"] = datetime.now(timezone.utc).isoformat()
    metadata["observation_count"] = len(all_rows)
    metadata["historical_nominal_gdp_rows"] = historical_gdp_rows
    metadata["historical_real_gdp_per_capita_rows"] = len(real_pc_rows)
    metadata["series"]["GDP"] = {"label": "Gross Domestic Product", "frequency": "quarterly", "unit": "Billions of Dollars", "seasonal_adjustment": "Seasonally Adjusted Annual Rate", "role": "output"}
    metadata["series"]["GDPCA"] = {"label": "Real Gross Domestic Product", "frequency": "annual", "unit": "Billions of Chained 2017 Dollars", "seasonal_adjustment": "Not Seasonally Adjusted", "role": "real_output", "source": "BEA via FRED", "coverage": "1929-present"}
    metadata["series"]["B230RC0A052NBEA"] = {"label": "BEA Population", "frequency": "annual", "unit": "Thousands of Persons", "seasonal_adjustment": "Not Seasonally Adjusted", "role": "population", "source": "BEA via FRED", "definition": "Resident population plus armed forces overseas; annual average."}
    metadata["series"]["GDPPC_REAL"] = {"label": "Real GDP per Capita", "frequency": "annual", "unit": "Thousands of Chained 2017 Dollars per Person", "seasonal_adjustment": "Not Seasonally Adjusted", "role": "real_output_per_capita", "source": "Derived from BEA GDPCA and B230RC0A052NBEA", "coverage": "1929-present"}
    metadata["series"]["GDPHIST"] = {"label": "Historical Nominal GDP, 1790-present", "frequency": "annual", "unit": "Billions of Current Dollars", "seasonal_adjustment": "Annual historical estimates; post-2020 annual mean of quarterly SAAR", "role": "long_run_output", "sources": "MeasuringWorth / Johnston and Williamson / BEA; FRED GDP for complete years after 2020", "caveat": "1790-1928 is a historical reconstruction with benchmark interpolation; 1929-2020 is the linked BEA series; post-2020 uses four-quarter annual means. Not level-comparable to the colonial model in 2003 dollars."}
    metadata["colonial_population_region_rows"] = population_region_count
    metadata["colonial_benchmark_rows"] = colonial_count
    metadata["colonial_labor_model_rows"] = labor_model_count
    metadata["colonial_gdp_reconstruction_rows"] = colonial_gdp_count
    metadata["colonial_gdp_labor_model_rows"] = integrated_counts["gdp"]
    metadata["colonial_method"] = "Integrated 1650-1774 population and legal-status evidence feed labor supply; GDP is reconstructed from annual 13-colony gross output less intermediate consumption in agriculture, manufacturing, trade, and other services. 1774 regional income-per-person ratios use Lindert-Williamson Table 1; the national 1,430 2003-USD/person level is an explicit normalization. Colony-sector shares, productivity growth and input ratios remain assumptions pending archival production and price series."
    metadata["colonial_integrated_model"] = integrated_counts
    metadata["colonial_13_colony_accounts"] = {**colony_accounts_counts, "period": "1650-1774", "scenarios": ["low", "base", "high"], "regional_anchor_source": "Lindert-Williamson 2014 Table 1", "national_scale_normalization_2003_usd_per_person": 1430, "national_scale_is_direct_observation": False}
    metadata["revolutionary_era_income_scenario_rows"] = revolutionary_scenario_rows
    metadata["revolutionary_era_source_benchmark_rows"] = 2
    metadata["revolutionary_era_income_scenario"] = {"period": "1774-1790", "index_base": 1774, "endpoint_index_range_1790": [61, 72], "source": "Lindert-Williamson NBER WP 17211, revised 2013", "annual_values_are_observations": False, "measure": "real_per_capita_income_index_not_GDP_level"}
    metadata["virginia_tithable_validation_rows"] = virginia_tithable_count
    metadata["archival_microdata"] = archival_microdata_counts
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {population_region_count} regional population rows, {colonial_count} colonial income rows, {labor_model_count} labor model rows, {colonial_gdp_count} colonial GDP reconstruction rows, {virginia_tithable_count} Virginia tithable validation rows, and {len(all_rows)} combined FRED and historical GDP observations; {historical_gdp_rows} long-run nominal GDP rows.")

if __name__ == "__main__":
    main()
