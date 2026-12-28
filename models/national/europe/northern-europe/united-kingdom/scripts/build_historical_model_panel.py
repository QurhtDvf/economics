#!/usr/bin/env python3
"""Build an auditable historical model-input panel without splicing sources."""
import csv, json, re
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"historical"
PATTERNS={
 "gdp":r"\b(gdp|gross domestic product)\b",
 "aggregate_gva":r"\b(total gva|gross value added at basic prices|total gross value added)\b",
 "population":r"\b(population|total population)\b",
 "employment":r"\b(employment|employed persons|persons in employment|civilian employment)\b",
 "labour_force":r"\b(labour force|labor force|economically active)\b",
 "hours_worked":r"\b(hours worked|working hours|hours of work)\b",
 "wages":r"\b(wage|earnings|labour income|labor income|pay)\b",
 "capital_formation":r"\b(gross fixed capital formation|gross domestic fixed capital formation|capital formation|investment)\b",
 "capital_stock":r"\b(gross capital stock|net capital stock|capital stock)\b",
 "capital_services":r"\bcapital services\b",
 "gdp_deflator":r"\b(gdp deflator|deflator at market prices)\b",
 "agriculture":r"\b(agriculture|agricultural|forestry|fishing)\b",
 "manufacturing":r"\b(manufacturing|manufactured)\b",
 "construction":r"\b(construction)\b",
 "services":r"\b(services|service industries|tertiary)\b",
 "industry":r"\b(industry|industrial production|production industries)\b"
}
def main():
    source=DATA/"historical_observations_long.csv"
    if not source.exists(): source=DATA/"observations_long.csv"
    if not source.exists():
        raise SystemExit("observations_long.csv missing; run ingestion first")
    rows=list(csv.DictReader(source.open(encoding="utf-8-sig",newline="")))
    candidates=defaultdict(dict)
    panel=[]
    for row in rows:
        label=(row.get("variable","")+" "+row.get("variable_id","")).lower()
        groups=[g for g,p in PATTERNS.items() if re.search(p,label)]
        if "gdp_deflator" in groups: groups=[g for g in groups if g!="gdp"]
        if "capital_services" in groups: groups=[g for g in groups if g!="services"]
        if not groups: continue
        try: value=float(row["value"])
        except (ValueError,TypeError): continue
        for group in groups:
            key=(row["source_id"],row["variable_id"],row["frequency"])
            item=candidates[group].setdefault(key,{"source_id":row["source_id"],"variable_id":row["variable_id"],"variable":row["variable"],"unit":row["unit"],"frequency":row["frequency"],"first_year":int(row["year"]),"last_year":int(row["year"]),"observations":0,"status":row["status"]})
            item["first_year"]=min(item["first_year"],int(row["year"]))
            item["last_year"]=max(item["last_year"],int(row["year"]))
            item["observations"]+=1
            panel.append({"group":group,"period":row["period"],"year":row["year"],"frequency":row["frequency"],"source_id":row["source_id"],"variable_id":row["variable_id"],"variable":row["variable"],"value":value,"unit":row["unit"],"territory":row["territory"],"price_basis":row["price_basis"],"status":row["status"],"source_url":row["source_url"]})
    fields=list(panel[0].keys()) if panel else ["group","period","year","frequency","source_id","variable_id","variable","value","unit","territory","price_basis","status","source_url"]
    panel.sort(key=lambda x:(int(x["year"]),x["group"],x["source_id"],x["variable_id"]))
    with (DATA/"historical_model_panel.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(panel)
    catalog={g:sorted(v.values(),key=lambda x:(x["first_year"],x["source_id"],x["variable_id"])) for g,v in sorted(candidates.items())}
    payload={"generated_from":"historical_observations_long.csv","rows":len(panel),"groups":{g:len(v) for g,v in catalog.items()},"series_candidates":catalog,"policy":"Candidates remain source-separated. No automatic splicing, interpolation, unit conversion or calibration is performed."}
    (DATA/"historical_model_panel.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Built {len(panel)} source-preserving model-panel rows across {sum(map(len,catalog.values()))} candidate series.")
if __name__=="__main__": main()
