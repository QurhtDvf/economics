"""Fail-fast validation for the historical annual factor panel and population series."""
from pathlib import Path
import csv
ROOT=Path(__file__).resolve().parents[1]
panel=ROOT/"data/historical/annual_factor_panel.csv"
with panel.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
required={"year","real_gdp_million_yen_1934_36","population_thousand","employed_thousand",
"capital_stock_million_yen_1934_36","capital_share","source_id","quality_flag"}
if not rows or required-set(rows[0]): raise SystemExit("Factor panel schema missing required columns")
years=[int(r["year"]) for r in rows]
if years!=sorted(set(years)): raise SystemExit("Factor-panel years must be unique and ascending")
for r in rows:
 for k in ("population_thousand","employed_thousand","real_gdp_million_yen_1934_36","capital_stock_million_yen_1934_36"):
  if r[k] and float(r[k])<0: raise SystemExit(f"Negative {k} in {r['year']}")
 if r["capital_share"] and not 0<float(r["capital_share"])<1: raise SystemExit(f"Invalid capital share in {r['year']}")
pop_path=ROOT/"data/historical/population_benchmarks.csv"
with pop_path.open(encoding="utf-8-sig",newline="") as f: pop=list(csv.DictReader(f))
pop_years=[int(r["year"]) for r in pop]
if pop_years!=sorted(set(pop_years)): raise SystemExit("Population years must be unique and ascending")
if pop_years[0]>1721 or pop_years[-1]<1920: raise SystemExit("Population history must cover the current 1721-1920 benchmark range")
for r in pop:
 if float(r["population_thousand"])<=0: raise SystemExit(f"Invalid population in {r['year']}")
 if not r["source_id"] or not r["series_type"]: raise SystemExit(f"Missing provenance in {r['year']}")
print(f"Validated {len(rows)} factor-panel rows and {len(pop)} population benchmarks; missing values preserved.")
