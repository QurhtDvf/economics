#!/usr/bin/env python3
"""Build source-constrained colonial demographic and GDP evidence panels.

Race totals are transcribed from HSUS Series Z 1-19. They are NOT a proxy
for legal slave status. GDP per capita follows the published HSUS Cambridge
essay's 1774 benchmark and its stated 0.6% annual backward projection.
"""
from __future__ import annotations
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
YEARS_DESC = [1780,1770,1760,1750,1740,1730,1720,1710,1700,1690,1680,1670,1660,1650,1640,1630]
# Historical Statistics of the United States, Colonial Times to 1970,
# Series Z 1-19, separate NEGRO rows (persons). Blank source cells omitted.
BLACK = {
 "Maine": [458,475,300],
 "New Hampshire": [541,654,600,550,500,200,170,150,130,100,75,65,50,40,30],
 "Plymouth": [],
 "Massachusetts": [4822,4754,4566,4075,3035,2780,2150,1810,800,400,170,160,422,295,150],
 "Rhode Island": [2671,3761,3468,3347,2408,1648,543,375,300,250,175,115,65,25],
 "Connecticut": [8585,5698,3783,3010,2598,1490,1093,750,None,None,50,35,25,None,15],
 "New York": [21054,19112,16340,11014,8996,6966,5740,2811,2256,1670,1200,690,600,500,232,10],
 "New Jersey": [10460,8220,6567,5354,4366,3008,2385,1332,840,450,200,60],
 "Pennsylvania": [7855,5761,4409,2872,2055,1241,2000,1576,430,270,25],
 "Delaware": [2996,1836,1783,1496,1035,478,700,500,135,82,55,40,30,15],
 "Maryland": [80515,63818,49004,43450,24031,17220,12499,7944,3227,2162,1611,1190,758,300,20],
 "Virginia": [220582,187605,140570,101452,60000,30000,26559,23118,16390,9345,3000,2000,950,405,150,50],
 "North Carolina": [91000,69600,33554,19800,11000,6000,3000,900,415,300,210,150],
 "South Carolina": [97000,75178,57834,39000,30000,20000,12000,4100,2444,1500,200,80],
 "Georgia": [20831,10625,3578,1000],
}

def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write_csv(path: Path, rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def build_race_population():
    totals = {(int(r["year"]),r["colony_or_historical_unit"]): int(r["population_estimate_persons"])
              for r in read_csv(DATA/"colonial_population_by_colony.csv")
              if r["population_estimate_persons"].strip()}
    out=[]
    for colony, values in BLACK.items():
        for i, black in enumerate(values):
            year=YEARS_DESC[i]
            if black is None:
                continue
            # The source reports Maine separately only in 1760/1770/1780.
            # In years when Maine is folded into Massachusetts, no separate
            # Maine row is emitted and the Massachusetts row is already inclusive.
            total=totals.get((year,colony))
            if total is None:
                continue
            white=total-black
            if white < 0:
                raise ValueError(f"Black population exceeds total: {year} {colony}")
            out.append({
                "year":year,"colony_or_historical_unit":colony,
                "white_population_persons":white,"black_population_persons":black,
                "total_population_persons":total,
                "black_share_pct":round(100*black/total,4) if total else "",
                "data_class":"historical_estimate_transcribed_and_derived",
                "race_source_id":"HSUS_1975_Z1_19_NEGRO_ROWS",
                "total_source_id":"HSUS_1975_Z1_19_TOTAL_ROWS",
                "status_note":"Race classification is not legal status: Black population includes free and enslaved people; White population includes free and indentured people. Do not equate Black with enslaved.",
                "geography_note":"Preserve historical colony boundaries and source footnotes; blank source entries are not zero."
            })
    out.sort(key=lambda r:(r["year"],r["colony_or_historical_unit"]))
    write_csv(DATA/"colonial_population_by_race.csv",out)
    return len(out)

def build_gdp_backcast():
    # Published historical benchmark: c.1774 GDP per capita ≈ $1,430 in 2003
    # dollars; Cambridge HSUS essay states it is projected backward at 0.6% p.a.
    # Population observations are the model's decennial colonial series.
    pops={}
    for r in read_csv(DATA/"colonial_population_by_region.csv"):
        y=int(r["year"])
        if r["population_estimate_persons"].strip():
            pops[y]=pops.get(y,0)+int(r["population_estimate_persons"])
    # Region panel uses four non-overlapping regions. Use the all-colonies
    # published population anchor at 1774, not a decennial 1770 interpolation.
    anchor_year=1774
    anchor_pop=2376399
    anchor_pc=1430.0
    growth=0.006
    out=[]
    for year in sorted(y for y in pops if 1650 <= y <= 1770):
        pc=anchor_pc/((1+growth)**(anchor_year-year))
        out.append({
          "year":year,"population_persons":pops[year],
          "real_gdp_per_capita_2003_usd":round(pc,2),
          "real_gdp_2003_usd":round(pc*pops[year],0),
          "annual_pc_gdp_growth_assumption_pct":0.6,
          "data_class":"published_trend_backcast_plus_historical_population",
          "benchmark_source_id":"HSUS_MILLENNIAL_EG217_222_ESSAY",
          "population_source_id":"HSUS_1975_Z1_19",
          "is_direct_gdp_observation":"false",
          "method_note":"Per-capita GDP is mechanically backcast from the c.1774 published benchmark at 0.6% compound annual growth; aggregate GDP multiplies this by the decennial population estimate. This is a source-constrained reconstruction, not an independently observed annual GDP series."
        })
    out.append({
      "year":1774,"population_persons":anchor_pop,
      "real_gdp_per_capita_2003_usd":anchor_pc,
      "real_gdp_2003_usd":round(anchor_pc*anchor_pop,0),
      "annual_pc_gdp_growth_assumption_pct":"",
      "data_class":"published_historical_benchmark",
      "benchmark_source_id":"HSUS_MILLENNIAL_EG217_222",
      "population_source_id":"LINDERT_WILLIAMSON_2014_TABLE1",
      "is_direct_gdp_observation":"false",
      "method_note":"Published c.1774 real GDP-per-capita estimate in 2003 dollars multiplied by the paper's 1774 total population. Historical GDP benchmark; not a modern national-accounts observation."
    })
    write_csv(DATA/"colonial_gdp_reconstruction.csv",out)
    return len(out)

if __name__=="__main__":
    print("Race-population records:",build_race_population())
    print("Colonial GDP benchmark/backcast records:",build_gdp_backcast())
