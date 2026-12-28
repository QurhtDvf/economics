#!/usr/bin/env python3
"""Build a chart-ready UK long-run GDP series without silently splicing unlike concepts.

Real GDP: Bank of England historical composite (1270-2016), extended with ONS
annual chained-volume GDP (2017-2025), linked at the 2016 overlap and rebased
to 2025=100. Nominal English GDP is retained as a separate series from 1086;
it is never presented as real GDP.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "historical"


def read_series(path, source_id, variable_id):
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if (row.get("source_id") != source_id
                    or row.get("variable_id") != variable_id
                    or row.get("frequency") != "annual"):
                continue
            try:
                year = int(row["year"])
                value = float(row["value"])
            except (TypeError, ValueError, KeyError):
                continue
            if value > 0:
                result[year] = value
    return result


def main():
    source = DATA / "historical_observations_long.csv"
    if not source.exists():
        raise FileNotFoundError(f"Missing {source}; run build_reconstructed_series.py first.")

    nominal = read_series(
        source, "boe_millennium_v3_1",
        "nominal-gdp-of-england-at-market-prices"
    )
    composite = read_series(
        source, "boe_millennium_v3_1",
        "composite-estimate-of-english-and-geographically-consistent"
    )
    ons_real = read_series(source, "ons_abmi", "gdp_cvm_sa")

    if min(nominal, default=9999) > 1086 or max(nominal, default=0) < 2016:
        raise RuntimeError("The 1086-2016 nominal English GDP source series is incomplete.")
    if min(composite, default=9999) > 1270 or max(composite, default=0) < 2016:
        raise RuntimeError("The 1270-2016 historical real-GDP composite is incomplete.")
    if not {2016, 2025}.issubset(ons_real):
        raise RuntimeError("ONS real GDP needs annual overlap observations for 2016 and 2025.")

    # Keep the historical source through its last year; extend only after 2016.
    real_level = dict(composite)
    link = composite[2016] / ons_real[2016]
    for year, value in ons_real.items():
        if year > 2016 and year <= 2025:
            real_level[year] = value * link

    base = real_level[2025]
    real_index = [
        {"year": year, "value": round(value / base * 100, 6),
         "status": "reconstructed" if year <= 2016 else "observed",
         "source": "Bank of England historical composite" if year <= 2016 else "ONS annual GDP CVM"}
        for year, value in sorted(real_level.items()) if 1270 <= year <= 2025
    ]
    nominal_series = [
        {"year": year, "value": round(value, 6), "status": "reconstructed"}
        for year, value in sorted(nominal.items()) if 1086 <= year <= 2016
    ]

    payload = {
        "generated_from": "historical_observations_long.csv",
        "base_year": 2025,
        "real_gdp_index": real_index,
        "nominal_english_gdp_million_gbp": nominal_series,
        "coverage": {
            "nominal_english_gdp": [nominal_series[0]["year"], nominal_series[-1]["year"]],
            "real_gdp_index": [real_index[0]["year"], real_index[-1]["year"]],
            "ons_extension": [2017, 2025]
        },
        "methodology": {
            "real_gdp": "Bank of England composite real-GDP index, 1270-2016, linked to ONS annual GDP chained-volume measure at the 2016 overlap and rebased to 2025=100.",
            "nominal_gdp": "Bank of England historical nominal GDP of England, current £ million, shown separately and not interpreted as a real-volume series.",
            "pre_1270": "The available nominal GDP source begins in 1086, but a consistent real-GDP deflator is not available for the full 1086-1269 interval. Therefore no synthetic real-GDP values are fabricated for those years."
        }
    }
    output = DATA / "historical_gdp_series.json"
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {output}: nominal {len(nominal_series)} years; real index {len(real_index)} years.")
    print(f"Real GDP index coverage: {real_index[0]['year']}-{real_index[-1]['year']}; base=2025.")


if __name__ == "__main__":
    main()
