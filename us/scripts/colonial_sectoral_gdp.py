#!/usr/bin/env python3
"""Sectoral value-added reconstruction for British mainland colonies, 1650-1774.

GDP is the sum of sector value added. Population is never multiplied by a
per-capita GDP path; it is used only upstream in the labor reconstruction.
"""
import csv
from pathlib import Path
DATA=Path(__file__).resolve().parents[1]/"data"
def read(name):
    with (DATA/name).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def write(name,rows):
    with (DATA/name).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    labor=read("colonial_labor_force_reconstruction.csv")
    assumptions={r["region"]:r for r in read("colonial_sectoral_gdp_assumptions.csv")}
    scenarios={"low":0.75,"base":1.0,"high":1.25}
    out=[]
    for region,a in assumptions.items():
        rows=[r for r in labor if r["region"]==region]
        for scenario in scenarios:
            rr=[r for r in rows if r["scenario"]==scenario]
            anchor=next(r for r in rr if int(r["year"])==1774)
            shares=[float(a[k]) for k in ("agriculture_va_share_1774","crafts_va_share_1774","trade_services_va_share_1774")]
            growth=[float(a[k])/100 for k in ("agriculture_productivity_growth_pct","crafts_productivity_growth_pct","trade_services_productivity_growth_pct")]
            anchor_l=[float(anchor[k]) for k in ("agriculture_workers_model","craft_manufacturing_workers_model","trade_services_workers_model")]
            anchor_gdp=float(anchor["total_population_persons"])*1430.0
            anchor_va=[anchor_gdp*x for x in shares]
            anchor_prod=[anchor_va[i]/max(1,anchor_l[i]) for i in range(3)]
            for r in rr:
                year=int(r["year"]); labor_vec=[float(r[k]) for k in ("agriculture_workers_model","craft_manufacturing_workers_model","trade_services_workers_model")]
                # Low/base/high vary sector productivity growth around the central calibration.
                mult=scenarios[scenario]
                prod=[anchor_prod[i]*(1+growth[i]*mult)**(year-1774) for i in range(3)]
                va=[labor_vec[i]*prod[i] for i in range(3)]
                total=sum(va)
                out.append({"year":year,"region":region,"scenario":scenario,
                    "agriculture_workers":round(labor_vec[0]),"craft_manufacturing_workers":round(labor_vec[1]),"trade_services_workers":round(labor_vec[2]),
                    "agriculture_value_added_2003_usd":round(va[0]),"craft_manufacturing_value_added_2003_usd":round(va[1]),"trade_services_value_added_2003_usd":round(va[2]),
                    "total_value_added_gdp_2003_usd":round(total),"agriculture_va_share":round(va[0]/total,6) if total else 0,
                    "crafts_va_share":round(va[1]/total,6) if total else 0,"trade_services_va_share":round(va[2]/total,6) if total else 0,
                    "sector_productivity_agriculture":round(prod[0],6),"sector_productivity_crafts":round(prod[1],6),"sector_productivity_trade_services":round(prod[2],6),
                    "population_persons_context_only":r["population_persons"],
                    "benchmark_calibration":"1774 regional GDP = population benchmark × $1,430 per capita; calibration only, not annual GDP conversion",
                    "data_class":"sectoral_model_estimate","assumption_class":a["source_class"],
                    "trade_accounting_note":"Trade-services value added is domestic transport, handling, storage and merchant services represented by trade-sector labor. Imports, exports and slave-trade headcounts are not added as GDP; commodity export quantities require price, re-export and intermediate-input reconciliation."})
    write("colonial_sectoral_gdp_model.csv",out)
    base=[r for r in out if r["scenario"]=="base"]
    national=[]
    for year in sorted({int(r["year"]) for r in base}):
        group=[r for r in base if int(r["year"])==year]
        pop=sum(int(r["population_persons_context_only"]) for r in group)
        gdp=sum(int(r["total_value_added_gdp_2003_usd"]) for r in group)
        national.append({"year":year,"population_persons":pop,"real_gdp_per_capita_2003_usd":round(gdp/pop,2) if pop else "",
            "real_gdp_2003_usd":gdp,"annual_pc_gdp_growth_assumption_pct":"","data_class":"sectoral_value_added_model_estimate",
            "benchmark_source_id":"LINDERT_WILLIAMSON_2014_TABLE1","population_source_id":"HSUS_Z1_19",
            "is_direct_gdp_observation":"false","method_note":"GDP is summed from agriculture, crafts/manufacturing, and trade-services value added; population is contextual and not the GDP multiplier."})
    write("colonial_gdp_reconstruction.csv",national)
    return {"sectoral_rows":len(out),"national_rows":len(national)}
if __name__=="__main__":print(main())
