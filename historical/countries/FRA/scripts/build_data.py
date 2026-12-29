#!/usr/bin/env python3
"""Rebuild France's annual long-run GDP index from archived source extracts."""
from __future__ import annotations
import csv, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
HIST=ROOT/"data"/"historical"
OUT=ROOT/"data"/"derived"/"france_long_run_annual.csv"
def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
mpd=read(HIST/"mpd2023_france.csv")
imf=read(HIST/"imf_real_gdp_1950_2025.csv")
insee=read(HIST/"insee_real_gdp_growth_2023_2025.csv")
by_year={int(r["year"]):r for r in mpd}
population={int(r["year"]):float(r["population_thousands"]) for r in mpd if r["population_thousands"].strip() and (int(r["year"]) in {1000,1500,1600,1700} or int(r["year"])>=1820)}
pop_years=sorted(population)
def pop_at(y):
    if y in population:return population[y],"mpd_population_observation"
    left=max(z for z in pop_years if z<y);right=min(z for z in pop_years if z>y)
    t=(y-left)/(right-left)
    return math.exp(math.log(population[left])+(math.log(population[right])-math.log(population[left]))*t),"log_interpolated_population_between_mpd_benchmarks"
imf_by_year={int(r["year"]):float(r["real_gdp_million_domestic_currency"]) for r in imf}
rows=[];mpd_levels={}
for y in range(1276,1951):
    r=by_year[y];pc=float(r["gdp_per_capita_2011_international_dollars"]);pop,pstatus=pop_at(y)
    gdp=pc*pop/1000.0;mpd_levels[y]=gdp
    status=("mpd_gdp_per_capita_x_log_interpolated_population" if pstatus.startswith("log_") else ("mpd_gdp_per_capita_x_mpd_smoothed_population" if 1825<=y<=1860 else "mpd2023_gdp_per_capita_x_population"))
    rows.append({"year":y,"gdp_per_capita_2011_int_dollars":pc,"population_thousands":pop,"population_status":pstatus,"mpd_real_gdp_million_2011_int_dollars":gdp,"atlas_linked_value_million_2011_int_dollars":gdp,"atlas_status":status,"source":"Maddison Project Database 2023","growth_percent":""})
linked=mpd_levels[1950]
for y in range(1951,2023):
    linked*=imf_by_year[y]/imf_by_year[y-1]
    r=by_year[y];pop,pstatus=pop_at(y);pc=float(r["gdp_per_capita_2011_international_dollars"])
    rows.append({"year":y,"gdp_per_capita_2011_int_dollars":pc,"population_thousands":pop,"population_status":pstatus,"mpd_real_gdp_million_2011_int_dollars":pc*pop/1000.0,"atlas_linked_value_million_2011_int_dollars":linked,"atlas_status":"imf_ifs_real_gdp_growth_linked","source":"IMF IFS real GDP growth chained from MPD 1950","growth_percent":(imf_by_year[y]/imf_by_year[y-1]-1)*100})
for r in insee:
    g=float(r["real_gdp_volume_growth_percent"]);linked*=1+g/100
    rows.append({"year":int(r["year"]),"gdp_per_capita_2011_int_dollars":"","population_thousands":"","population_status":"not_extended","mpd_real_gdp_million_2011_int_dollars":"","atlas_linked_value_million_2011_int_dollars":linked,"atlas_status":"insee_official_real_gdp_growth_linked","source":"INSEE national accounts in 2025","growth_percent":g})
OUT.parent.mkdir(parents=True,exist_ok=True)
with OUT.open("w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(f"Wrote {len(rows)} observations, {rows[0]['year']}–{rows[-1]['year']}")
