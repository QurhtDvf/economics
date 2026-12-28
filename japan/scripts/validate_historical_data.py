"""Fail-fast validation for the historical annual factor panel."""
from pathlib import Path
import csv
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/"data/historical/annual_factor_panel.csv"
with p.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
required={"year","real_gdp_million_yen_1934_36","population_thousand","employed_thousand",
"capital_stock_million_yen_1934_36","capital_share","source_id","quality_flag"}
if not rows or required-set(rows[0]): raise SystemExit("Panel schema missing required columns")
years=[int(r["year"]) for r in rows]
if years!=sorted(set(years)): raise SystemExit("Years must be unique and ascending")
for r in rows:
 for k in ("population_thousand","employed_thousand","real_gdp_million_yen_1934_36","capital_stock_million_yen_1934_36"):
  if r[k] and float(r[k])<0: raise SystemExit(f"Negative {k} in {r['year']}")
 if r["capital_share"] and not 0<float(r["capital_share"])<1: raise SystemExit(f"Invalid capital share in {r['year']}")
print(f"Validated {len(rows)} annual rows; missing values preserved.")
