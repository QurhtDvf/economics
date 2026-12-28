#!/usr/bin/env python3
"""Annual colony-by-colony sectoral output and value-added model, 1650-1774.

All 13 colonies are explicit. Population is used only to distribute regional
labor supply and legal-status estimates; it is not multiplied by GDP per capita
to generate annual GDP. 1774 benchmark levels calibrate sector productivity.
"""
import csv
from pathlib import Path
DATA=Path(__file__).resolve().parents[1]/"data"
COLONIES={"Connecticut","Delaware","Georgia","Maryland","Massachusetts","New Hampshire","New Jersey","New York","North Carolina","Pennsylvania","Rhode Island","South Carolina","Virginia"}
SECTORS=("agriculture","manufacturing","trade","other_services")
def read(n):
    with (DATA/n).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def write(n,rows):
    with (DATA/n).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    pop=read("colonial_annual_population_by_colony.csv")
    status=read("colonial_colony_legal_status_reconstruction.csv")
    regional=read("colonial_labor_force_reconstruction.csv")
    ass={r["colony"]:r for r in read("colonial_colony_sector_assumptions.csv")}
    commodity=read("colonial_commodity_export_observations.csv")
    evidence={}
    for e in commodity:
        y=int(e["year"]); c=e["commodity"]
        if c=="rice" and e["geography"] in ("Carolinas/Georgia","South Carolina ports"):
            evidence.setdefault((y,"South Carolina"),{})["rice_exports_regional_carolinas_georgia_lb"]=e["quantity_primary"]
            evidence[(y,"South Carolina")]["rice_export_source_id"]=e["source_id"]
        elif c=="indigo":
            evidence.setdefault((y,"South Carolina"),{})["indigo_exports_lb"]=e["quantity_primary"]
            evidence[(y,"South Carolina")]["indigo_export_source_id"]=e["source_id"]
            if e["quantity_secondary"]:
                evidence.setdefault((y,"Georgia"),{})["indigo_exports_lb"]=e["quantity_secondary"]
                evidence[(y,"Georgia")]["indigo_export_source_id"]=e["source_id"]
        elif c=="tobacco" and e["geography"]=="Virginia":
            evidence.setdefault((y,"Virginia"),{})["tobacco_exports_virginia_lb"]=e["quantity_primary"]
            evidence[(y,"Virginia")]["tobacco_export_source_id"]=e["source_id"]
    # Maine and Plymouth are historical units in the source table but belong within Massachusetts
    # for the original-thirteen geography. Preserve its population while keeping its
    # colony-specific legal-status count unobserved (the source placeholder is not evidence).
    p={}
    for r in pop:
        c="Massachusetts" if r["colony_or_historical_unit"] in ("Maine","Plymouth") else r["colony_or_historical_unit"]
        if c not in COLONIES: continue
        key=(int(r["year"]),c)
        if key not in p:
            p[key]=dict(r); p[key]["colony_or_historical_unit"]=c
        else:
            p[key]["population_persons"]=str(int(p[key]["population_persons"])+int(r["population_persons"]))
            p[key]["population_source_id"]=p[key]["population_source_id"]+";"+r["population_source_id"]
    st={}
    for r in status:
        c="Massachusetts" if r["colony"] in ("Maine","Plymouth") else r["colony"]
        if c not in COLONIES: continue
        key=(int(r["year"]),c,r["scenario"])
        if key not in st:
            st[key]=dict(r); st[key]["colony"]=c
            if r["colony"] in ("Maine","Plymouth"): st[key]["legal_status_note"]="Maine/Plymouth legal-status split unavailable; retained as unallocated within Massachusetts."
        else:
            x=st[key]
            for field in ("population_persons","enslaved_population_persons_model","nonenslaved_population_persons_model"):
                x[field]=str(int(x[field])+int(r[field]))
            x["status_anchor_source_ids"]=x.get("status_anchor_source_ids","")+";"+r.get("status_anchor_source_ids","")
            x["legal_status_note"]="Maine/Plymouth populations are included in Massachusetts; separate legal-status observations are unavailable."
    reg={(int(r["year"]),r["region"],r["scenario"]):r for r in regional}
    # Calibrate regional-sector productivity to the published 1774 income benchmarks.
    # The 1,430 2003-dollar national level remains an explicit scale normalization,
    # while regional income-per-person differences come from Lindert-Williamson Table 1.
    # This avoids imposing the same per-capita income on all three regions.
    income_rows={r["region"]:r for r in read("colonial_labor_income_1774.csv")
                 if r["region"] in ("New England","Middle Colonies","South Atlantic")}
    benchmark_income=sum(float(r["gross_total_income_million_usd_1774"])*1_000_000
                         for r in income_rows.values())
    benchmark_population=sum(int(r["population_total_persons"]) for r in income_rows.values())
    national_income_per_person=benchmark_income/benchmark_population
    regional_income_per_person={
        region: float(row["gross_total_income_million_usd_1774"])*1_000_000
                / int(row["population_total_persons"])
        for region,row in income_rows.items()
    }
    reg_prod={}
    for region in ("New England","Middle Colonies","South Atlantic"):
        members=[c for c,a in ass.items() if a["region"]==region]
        anchor_rows=[st[(1774,c,"base")] for c in members]
        total_pop=sum(int(x["population_persons"]) for x in anchor_rows)
        regional_relative_income=regional_income_per_person[region]/national_income_per_person
        target_gdp=total_pop*1430.0*regional_relative_income
        for sector in SECTORS:
            va_share=sum(int(x["population_persons"])*float(ass[c][sector+"_va_share_1774"]) for c,x in zip(members,anchor_rows))/max(1,total_pop)
            workers=0.0
            regional_anchor=reg[(1774,region,"base")]
            free_rate=int(regional_anchor["nonenslaved_labor_force_persons"])/max(1,int(regional_anchor["nonenslaved_population_persons_model"]))
            ens_rate=int(regional_anchor["enslaved_labor_force_persons"])/max(1,int(regional_anchor["enslaved_population_persons_model"]))
            for c,x in zip(members,anchor_rows):
                a=ass[c]
                free=int(x["population_persons"])-int(x["enslaved_population_persons_model"])
                lf=free*free_rate+int(x["enslaved_population_persons_model"])*ens_rate
                workers += lf*float(a[sector+"_labor_share"])
            reg_prod[(region,sector)]=target_gdp*va_share/max(1,workers)
    out=[]
    for year in range(1650,1775):
      for colony in sorted(COLONIES):
        pr=p.get((year,colony))
        a=ass[colony]; region=a["region"]
        for scenario,mult in (("low",0.75),("base",1.0),("high",1.25)):
          x=st.get((year,colony,scenario))
          if not pr or not x:
            blank={"year":year,"colony":colony,"region":region,"scenario":scenario,
                   "population_context_persons":"","enslaved_population_model_persons":"",
                   "total_labor_input_model_persons":"",
                   "regional_income_benchmark_1774_usd_per_person":round(regional_income_per_person[region],4),
                   "regional_income_relative_to_national_benchmark":round(regional_income_per_person[region]/national_income_per_person,6),
                   "gdp_calibration_basis":"1774 Lindert-Williamson regional income ratios; national 1,430 2003-USD/person scale normalization"}
            for sec in SECTORS:
              for suffix in ("labor_input","gross_output_2003_usd","intermediate_consumption_2003_usd","value_added_2003_usd","va_share","productivity_2003_usd_per_worker"):
                blank[sec+"_"+suffix]=""
            blank.update({"total_gross_output_2003_usd":"","total_intermediate_consumption_2003_usd":"",
              "gdp_value_added_2003_usd":"","gdp_identity_check":"","data_class":"not_separately_observed_or_not_yet_established",
              "assumption_class":a["source_class"],"labor_input_class":"","population_role":"not allocated; historical boundary or population observation unavailable",
              "source_ids":pr["population_source_id"] if pr else "","rice_exports_regional_carolinas_georgia_lb":"","rice_export_source_id":"",
              "indigo_exports_lb":"","indigo_export_source_id":"","tobacco_exports_virginia_lb":"","tobacco_export_source_id":"",
              "commodity_export_use":"validation_only_not_added_to_GDP","method_note":"Blank is not zero; output is not imputed."})
            out.append(blank)
            continue
          rr=reg[(year,region,scenario)]
          popn=int(x["population_persons"]); ens=int(x["enslaved_population_persons_model"]); free=popn-ens
          free_rate=int(rr["nonenslaved_labor_force_persons"])/max(1,int(rr["nonenslaved_population_persons_model"]))
          ens_rate=int(rr["enslaved_labor_force_persons"])/max(1,int(rr["enslaved_population_persons_model"]))
          labor=free*free_rate+ens*ens_rate
          sector_labor={s:labor*float(a[s+"_labor_share"]) for s in SECTORS}
          vas={}; outputs={}; inputs={}
          for s in SECTORS:
            growth=float(a[s+"_productivity_growth_pct"])/100*mult
            prod=reg_prod[(region,s)]*(1+growth)**(year-1774)
            va=sector_labor[s]*prod
            ir=float(a[s+"_intermediate_input_ratio"])
            vas[s]=va; outputs[s]=va/max(0.01,1-ir); inputs[s]=outputs[s]-va
          total_va=sum(vas.values()); total_output=sum(outputs.values()); total_inputs=sum(inputs.values())
          row={"year":year,"colony":colony,"region":region,"scenario":scenario,
               "population_context_persons":popn,"enslaved_population_model_persons":ens,
               "total_labor_input_model_persons":round(labor),
               "regional_income_benchmark_1774_usd_per_person":round(regional_income_per_person[region],4),
               "regional_income_relative_to_national_benchmark":round(regional_income_per_person[region]/national_income_per_person,6),
               "gdp_calibration_basis":"1774 Lindert-Williamson regional income ratios; national 1,430 2003-USD/person scale normalization"}
          for s in SECTORS:
            row[s+"_labor_input"]=round(sector_labor[s])
            row[s+"_gross_output_2003_usd"]=round(outputs[s])
            row[s+"_intermediate_consumption_2003_usd"]=round(inputs[s])
            row[s+"_value_added_2003_usd"]=round(vas[s])
            row[s+"_va_share"]=round(vas[s]/total_va,6) if total_va else 0
            row[s+"_productivity_2003_usd_per_worker"]=round(vas[s]/max(1,sector_labor[s]),4)
          row.update({"total_gross_output_2003_usd":round(total_output),"total_intermediate_consumption_2003_usd":round(total_inputs),
             "gdp_value_added_2003_usd":round(total_va),"gdp_identity_check":round(total_output-total_inputs),
             "data_class":"colony_sectoral_model_estimate","assumption_class":a["source_class"],
             "labor_input_class":rr["labor_input_class"],
             "population_role":"labor supply and colony allocation only; not a GDP multiplier",
             "source_ids":pr["population_source_id"]+";"+x["status_anchor_source_ids"],
             "rice_exports_regional_carolinas_georgia_lb":evidence.get((year,colony),{}).get("rice_exports_regional_carolinas_georgia_lb",""),
             "rice_export_source_id":evidence.get((year,colony),{}).get("rice_export_source_id",""),
             "indigo_exports_lb":evidence.get((year,colony),{}).get("indigo_exports_lb",""),
             "indigo_export_source_id":evidence.get((year,colony),{}).get("indigo_export_source_id",""),
             "tobacco_exports_virginia_lb":evidence.get((year,colony),{}).get("tobacco_exports_virginia_lb",""),
             "tobacco_export_source_id":evidence.get((year,colony),{}).get("tobacco_export_source_id",""),
             "commodity_export_use":"validation_only_not_added_to_GDP",
             "method_note":"Value added is labor input times assumed sector productivity; gross output is back-calculated as value added divided by one minus the assumed intermediate-input ratio. Neither is yet a direct colony-wide commodity-output observation. Export quantities are attached as validation evidence only and are not added to GDP."})
          out.append(row)
    write("colonial_13_colony_sectoral_accounts.csv",out)
    national=[]
    for year in range(1650,1775):
      for scenario in ("low","base","high"):
        rows=[r for r in out if r["year"]==year and r["scenario"]==scenario]
        observed=[r for r in rows if r["gdp_value_added_2003_usd"]!=""]
        rec={"year":year,"scenario":scenario,"colonies_listed":len(rows),"colonies_with_estimates":len(observed),"colonies_without_separate_estimates":len(rows)-len(observed)}
        for s in SECTORS:
          rec[s+"_gross_output_2003_usd"]=sum(int(r[s+"_gross_output_2003_usd"]) for r in observed)
          rec[s+"_intermediate_consumption_2003_usd"]=sum(int(r[s+"_intermediate_consumption_2003_usd"]) for r in observed)
          rec[s+"_value_added_2003_usd"]=sum(int(r[s+"_value_added_2003_usd"]) for r in observed)
        rec["total_gross_output_2003_usd"]=sum(int(r["total_gross_output_2003_usd"]) for r in observed)
        rec["total_intermediate_consumption_2003_usd"]=sum(int(r["total_intermediate_consumption_2003_usd"]) for r in observed)
        rec["gdp_2003_usd"]=sum(int(r["gdp_value_added_2003_usd"]) for r in observed)
        rec["accounting_residual_2003_usd"]=rec["total_gross_output_2003_usd"]-rec["total_intermediate_consumption_2003_usd"]-rec["gdp_2003_usd"]
        rec["data_class"]="13_colony_sectoral_model_estimate"
        rec["method_note"]="GDP is the sum of four sector value-added accounts. Regional 1774 productivity levels use Lindert-Williamson published regional gross-income-per-person ratios, normalized to the explicitly assumed national 1,430 2003-USD/person scale; colony-sector shares, productivity growth and intermediate-input ratios remain assumptions. Early years omit unsupported colony allocations; blanks are not zero."
        national.append(rec)
    write("colonial_13_colony_national_gdp.csv",national)
    return {"colony_sector_year_scenario_rows":len(out),"national_year_scenario_rows":len(national)}
if __name__=="__main__": print(main())
