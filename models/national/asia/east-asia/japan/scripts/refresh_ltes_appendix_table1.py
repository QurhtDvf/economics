"""Import the full 1874-1940 Appendix Table 1 from Fukao, Makino and Settsu (2019).

The raw table is preserved cell-for-cell (including source dashes and percentages).
A separate numeric factor panel is derived only where every required macro input is
published. No missing historical observations are interpolated by this importer.
"""
from __future__ import annotations

import csv
import re
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "historical"
URL = "https://www.ier.hit-u.ac.jp/Common/publication/DP/DPS-A692.pdf"
SOURCE = "fukao_makino_settsu_2019_appendix_table1"

COLUMNS = [
    "year", "gdp_per_capita_1990_intl_usd",
    "nominal_gdp_total_million_yen", "nominal_gdp_primary_million_yen",
    "nominal_gdp_mining_manufacturing_million_yen", "nominal_gdp_construction_million_yen",
    "nominal_gdp_commerce_services_million_yen", "nominal_gdp_transport_communications_utilities_million_yen",
    "real_gdp_fixed_total_million_yen_1934_36", "real_gdp_fixed_primary_million_yen_1934_36",
    "real_gdp_fixed_mining_manufacturing_million_yen_1934_36", "real_gdp_fixed_construction_million_yen_1934_36",
    "real_gdp_fixed_commerce_services_million_yen_1934_36", "real_gdp_fixed_transport_communications_utilities_million_yen_1934_36",
    "population_thousand", "population_age10_plus_thousand", "population_age15_plus_thousand",
    "employed_total_thousand", "employed_primary_thousand", "employed_secondary_thousand",
    "employed_tertiary_thousand", "capital_stock_total_million_yen_1934_36",
    "capital_stock_primary_million_yen_1934_36", "capital_stock_nonprimary_million_yen_1934_36",
    "arable_land_thousand_ha", "macro_labour_share_pct", "macro_capital_share_pct",
    "macro_land_share_pct", "primary_labour_share_pct", "primary_capital_share_pct",
    "primary_land_share_pct", "nonprimary_labour_share_pct", "nonprimary_capital_share_pct",
    "tfp_macro_1935_1", "tfp_primary_1935_1", "tfp_nonprimary_1935_1",
    "real_gdp_chain_million_yen_1934_36", "capital_goods_price_index_1934_36_1",
]

def clean_cell(value: object) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()

def number(value: str) -> float | None:
    value = value.strip().replace(",", "").replace("%", "")
    if value in ("", "—", "-", "–", "―"):
        return None
    try:
        return float(value)
    except ValueError:
        return None

def extract_rows(payload: bytes) -> dict[int, list[str]]:
    found: dict[int, list[str]] = {}
    diagnostics = []
    with pdfplumber.open(BytesIO(payload)) as pdf:
        for page_no, page in enumerate(pdf.pages, start=1):
            page_text = page.extract_text(layout=False) or ""
            if "付表1" not in page_text and not re.search(r"\b18(?:7[4-9]|8\d|9\d)\b", page_text):
                continue
            for settings in (
                {"vertical_strategy": "text", "horizontal_strategy": "text",
                 "snap_tolerance": 3, "join_tolerance": 3, "intersection_tolerance": 5},
                {},
            ):
                try:
                    tables = page.extract_tables(table_settings=settings)
                except Exception:
                    tables = []
                for table in tables:
                    for raw in table:
                        cells = [clean_cell(x) for x in raw]
                        if not cells:
                            continue
                        # pdfplumber can return leading empty cells for a borderless table.
                        while cells and not cells[0]:
                            cells.pop(0)
                        if not cells or not re.fullmatch(r"18(?:7[4-9]|8\d|9\d)|19(?:0\d|[1-3]\d|40)", cells[0]):
                            continue
                        year = int(cells[0])
                        if not 1874 <= year <= 1940:
                            continue
                        if len(cells) != 38:
                            diagnostics.append((page_no, year, len(cells), cells[:5]))
                            continue
                        if year in found and found[year] != cells:
                            raise RuntimeError(f"Conflicting duplicate row for {year}")
                        found[year] = cells
                if len(found) == 67:
                    break
    if len(found) != 67:
        missing = sorted(set(range(1874, 1941)) - set(found))
        raise RuntimeError(
            "Appendix Table 1 extraction is incomplete: "
            f"{len(found)}/67 annual rows; missing={missing}; "
            f"non-38-column candidates={diagnostics[:12]}"
        )
    return found

def main() -> None:
    request = Request(URL, headers={"User-Agent": "QurhtDvf-economics-model/1.0"})
    with urlopen(request, timeout=120) as response:
        payload = response.read()
    rows = extract_rows(payload)
    DATA.mkdir(parents=True, exist_ok=True)

    raw_path = DATA / "ltes_appendix_table1_1874_1940.csv"
    with raw_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for year in range(1874, 1941):
            cells = rows[year]
            writer.writerow(dict(zip(COLUMNS, cells)))

    # Appendix Table 1 macro series: col. (17), (21), (24)-(27), (33), (36).
    # Shares are converted from percent to fractions; original values remain in raw CSV.
    factor_fields = [
        "year", "real_gdp_chain_million_yen_1934_36", "employed_thousand",
        "capital_stock_million_yen_1934_36", "arable_land_thousand_ha",
        "labour_share", "capital_share", "land_share", "tfp_index",
        "gdp_per_capita_1990_intl_usd", "population_thousand",
        "source_id", "quality_flag",
    ]
    factor_path = DATA / "factor_panel_1885_1940.csv"
    factor_rows = []
    for year in range(1885, 1941):
        row = dict(zip(COLUMNS, rows[year]))
        required = [
            number(row["real_gdp_chain_million_yen_1934_36"]),
            number(row["employed_total_thousand"]),
            number(row["capital_stock_total_million_yen_1934_36"]),
            number(row["arable_land_thousand_ha"]),
            number(row["macro_labour_share_pct"]),
            number(row["macro_capital_share_pct"]),
            number(row["macro_land_share_pct"]),
            number(row["tfp_macro_1935_1"]),
        ]
        if any(value is None for value in required):
            continue
        gdp, employed, capital, land, labour_share, capital_share, land_share, tfp = required
        factor_rows.append({
            "year": year,
            "real_gdp_chain_million_yen_1934_36": gdp,
            "employed_thousand": employed,
            "capital_stock_million_yen_1934_36": capital,
            "arable_land_thousand_ha": land,
            "labour_share": labour_share / 100,
            "capital_share": capital_share / 100,
            "land_share": land_share / 100,
            "tfp_index": tfp,
            "gdp_per_capita_1990_intl_usd": number(row["gdp_per_capita_1990_intl_usd"]),
            "population_thousand": number(row["population_thousand"]),
            "source_id": SOURCE,
            "quality_flag": "observed_published_appendix_table1",
        })
    if len(factor_rows) < 50:
        raise RuntimeError(f"Too few complete annual factor rows: {len(factor_rows)}")
    with factor_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=factor_fields)
        writer.writeheader()
        writer.writerows(factor_rows)

    print(f"Imported Appendix Table 1: {len(rows)} rows, {len(COLUMNS)-1} data columns")
    print(f"Created annual macro factor panel: {factor_rows[0]['year']}-{factor_rows[-1]['year']} ({len(factor_rows)} complete rows)")
    print(f"Source PDF: {URL}")

if __name__ == "__main__":
    main()
