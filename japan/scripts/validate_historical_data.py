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
gdp_path=ROOT/"data/historical/gdp_per_capita_benchmarks.csv"
with gdp_path.open(encoding="utf-8-sig",newline="") as f: gdp=list(csv.DictReader(f))
gdp_years=[int(r["year"]) for r in gdp]
if len(gdp)!=17 or gdp_years!=sorted(set(gdp_years)): raise SystemExit("GDP benchmark file must contain 17 unique ascending benchmark years")
for r in gdp:
 if float(r["gdp_per_capita_1990_intl_usd"])<=0 or float(r["population_million"])<=0: raise SystemExit(f"Invalid GDP benchmark in {r['year']}")
factor_path=ROOT/"data/historical/factor_panel_1937_1970.csv"
with factor_path.open(encoding="utf-8-sig",newline="") as f: factors=list(csv.DictReader(f))
factor_years=[int(r["year"]) for r in factors]
if factor_years!=list(range(1937,1971)): raise SystemExit("Published factor panel must cover every year 1937-1970 exactly once")
for r in factors:
 shares=[float(r[k]) for k in ("labour_share","capital_share","land_share")]
 if any(x<0 or x>1 for x in shares) or abs(sum(shares)-1)>.003: raise SystemExit(f"Factor shares do not sum to one in {r['year']}")
 if any(float(r[k])<=0 for k in ("real_gdp_chain_million_yen_1970","employed_thousand","capital_stock_million_yen_1970","arable_land_thousand_ha","tfp_index")): raise SystemExit(f"Non-positive factor value in {r['year']}")
appendix_path=ROOT/"data/historical/ltes_appendix_table1_1874_1940.csv"
with appendix_path.open(encoding="utf-8-sig",newline="") as f: appendix=list(csv.DictReader(f))
appendix_years=[int(r["year"]) for r in appendix]
if appendix_years!=list(range(1874,1941)): raise SystemExit("Fukao et al. Appendix Table 1 must contain all 67 years from 1874 through 1940")
if len(appendix[0])!=38: raise SystemExit("Appendix Table 1 must retain all 37 source columns plus year")
appendix_factor_path=ROOT/"data/historical/factor_panel_1885_1940.csv"
with appendix_factor_path.open(encoding="utf-8-sig",newline="") as f: appendix_factors=list(csv.DictReader(f))
appendix_factor_years=[int(r["year"]) for r in appendix_factors]
if appendix_factor_years!=sorted(set(appendix_factor_years)) or appendix_factor_years[0]<1885 or appendix_factor_years[-1]>1940:
 raise SystemExit("Appendix Table 1 derived factor years must be unique and within 1885-1940")
for r in appendix_factors:
 shares=[float(r[k]) for k in ("labour_share","capital_share","land_share")]
 if any(x<0 or x>1 for x in shares) or abs(sum(shares)-1)>.003:
  raise SystemExit(f"Appendix Table 1 factor shares do not sum to one in {r['year']}")
 for key in ("real_gdp_chain_million_yen_1934_36","employed_thousand","capital_stock_million_yen_1934_36","arable_land_thousand_ha","tfp_index"):
  if float(r[key])<=0: raise SystemExit(f"Invalid Appendix Table 1 factor {key} in {r['year']}")
wdi_path=ROOT/"data/historical/gdp_wdi_link.csv"
with wdi_path.open(encoding="utf-8-sig",newline="") as f: wdi=list(csv.DictReader(f))
wdi_years=[int(r["year"]) for r in wdi]
if not wdi_years or wdi_years[0]!=1970 or wdi_years[-1]<2025 or wdi_years!=list(range(2010,wdi_years[-1]+1)): raise SystemExit("WDI bridge must cover 1970 through its latest common year without gaps")
for r in wdi:
 if float(r["gdp_constant_2015_usd"])<=0 or float(r["population_million"])<=0: raise SystemExit(f"Invalid WDI bridge value in {r['year']}")
jip_path=ROOT/"data/historical/factor_panel_jip.csv"
with jip_path.open(encoding="utf-8-sig",newline="") as f: jip=list(csv.DictReader(f))
jip_years=[int(r["year"]) for r in jip]
if jip_years!=list(range(1994,2024)): raise SystemExit("JIP factor panel must cover 1994-2023 exactly once")
for r in jip:
 year=int(r["year"])
 labour=float(r["labour_share"])
 capital=float(r["capital_share"])
 if not (0.5<labour<0.9 and 0.1<capital<0.5):
  raise SystemExit(f"JIP factor shares appear reversed or invalid in {year}: labour={labour}, capital={capital}")
 for key in ("real_value_added_million_yen_2015","labour_input_index_2015_1"):
  if not r[key] or float(r[key])<=0: raise SystemExit(f"Non-positive JIP input {key} in {year}")
 if year<=2022:
  for key in ("capital_input_index_2015_1","capital_stock_index_2015_1","capital_quality_index_2015_1"):
   if not r[key] or float(r[key])<=0: raise SystemExit(f"Missing/non-positive JIP input {key} in {year}")
 if 1995<=year<=2022:
  parts=[float(r[k]) for k in ("labour_hours_contribution_pp","labour_quality_contribution_pp","capital_stock_contribution_pp","capital_quality_contribution_pp","tfp_growth_pct","value_added_growth_pct")]
  if abs(parts[-1]-sum(parts[:-1]))>.05: raise SystemExit(f"JIP growth accounting does not reconcile in {year}")
 if year>2022 and r["value_added_growth_pct"]:
  parts=[r[k] for k in ("labour_hours_contribution_pp","labour_quality_contribution_pp","capital_stock_contribution_pp","capital_quality_contribution_pp","tfp_growth_pct")]
  if all(parts):
   values=[float(x) for x in parts]
   if abs(float(r["value_added_growth_pct"])-sum(values))>.05: raise SystemExit(f"JIP growth accounting does not reconcile in {year}")
jip15_path=ROOT/"data/historical/factor_panel_jip2015_1970_2012.csv"
with jip15_path.open(encoding="utf-8-sig",newline="") as f: jip15=list(csv.DictReader(f))
jip15_years=[int(r["year"]) for r in jip15]
if jip15_years!=list(range(1970,2013)): raise SystemExit("JIP 2015 factor indices must cover 1970-2012")
for r in jip15:
 for key in ("labour_input_index_2000_1","manhours_index_2000_1","labour_quality_index_2000_1","capital_service_input_index_2000_1","capital_stock_index_2000_1","capital_quality_index_2000_1"):
  if float(r[key])<=0: raise SystemExit(f"Non-positive JIP 2015 index {key} in {r['year']}")
period_path=ROOT/"data/historical/jip2015_growth_accounting_periods.csv"
with period_path.open(encoding="utf-8-sig",newline="") as f: jip15_periods=list(csv.DictReader(f))
if len(jip15_periods)!=8 or jip15_periods[0]["period"]!="1970-75" or jip15_periods[4]["period"]!="1990-95": raise SystemExit("JIP 2015 growth accounting periods are incomplete")
for r in jip15_periods:
 if abs(float(r["accounting_residual_pp"]))>.05: raise SystemExit(f"JIP 2015 accounting identity does not reconcile in {r['period']}")
print(f"Validated Appendix Table 1 {len(appendix)} source rows and {len(appendix_factors)} complete factor rows; {len(rows)} legacy factor rows, {len(pop)} population observations, {len(gdp)} GDP benchmarks {len(factors)} published factor rows and {len(wdi)} WDI link rows; missing values preserved.")
