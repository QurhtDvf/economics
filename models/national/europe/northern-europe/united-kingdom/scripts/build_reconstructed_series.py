#!/usr/bin/env python3
"""Map audited historical workbook tables into source-labelled observations.

The mapping is explicit by workbook, sheet and column. It does not splice
territories, prices, accounting systems or source vintages.
"""
import csv, json, re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"historical"
TABLES=DATA/"research_tables"
OUT_FIELDS=["period","year","frequency","variable_id","variable","value","unit","territory","price_basis","status","source_id","source_url","method"]
SOURCES={
 "broadberry":"https://www.escoe.ac.uk/research/historical-data/national-accounts-2/",
 "feinstein":"https://www.escoe.ac.uk/research/historical-data/national-accounts-2/",
 "capital":"https://www.escoe.ac.uk/research/historical-data/capital-and-productivity/",
 "sefton":"https://www.escoe.ac.uk/research/historical-data/national-accounts-2/",
 "ons_population":"https://www.ons.gov.uk/peoplepopulationandcommunity/populationandmigration/populationestimates/datasets/populationestimatesforukenglandandwalesscotlandandnorthernireland",
 "ons_bluebook":"https://www.escoe.ac.uk/research/historical-data/national-accounts-2/",
 "ons_bluebook_current_price":"https://www.ons.gov.uk/economy/grossdomesticproductgdp",
 "horrell":"https://www.escoe.ac.uk/research/historical-data/industry-and-the-supply-side/"
}
def read_sheet(rel):
    path=TABLES/rel
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def number(value):
    if value is None:return None
    x=str(value).strip().replace(",","")
    if not x or x.lower() in {"missing data","n/a","na","-","..",":"}:return None
    try:return float(x)
    except ValueError:return None
def year_value(value):
    m=re.search(r"(1[0-9]|20)\d{2}",str(value or ""))
    return int(m.group(0)) if m else None
def add(out,period,year,freq,vid,label,value,unit,territory,status,source,price="",method="Explicit workbook table/column mapping; original source values preserved."):
    v=number(value)
    if v is None:return
    out.append({"period":str(period),"year":int(year),"frequency":freq,"variable_id":vid,"variable":label,"value":v,"unit":unit,"territory":territory,"price_basis":price,"status":status,"source_id":source,"source_url":SOURCES.get(source,SOURCES.get(source.split("_")[0],"")),"method":method})

def build_broadberry(out):
    src="broadberry_1270_1870"
    rows=read_sheet("broadberry_1270_1870/A2._Pop_of_Eng_GB_1086-1870.csv")
    for r in rows:
        y=year_value(r["col_1"])
        if y is None:continue
        add(out,y,y,"annual","bb_population_england","Population, England",r["col_2"],"million persons","England","reconstructed", "broadberry")
        add(out,y,y,"annual","bb_population_great_britain","Population, Great Britain",r["col_3"],"million persons","Great Britain (as defined by source)","reconstructed","broadberry")
    for file,territory,suffix in [
      ("A6._English_GDP_O_1270-1700.csv","England","england_1270_1700"),
      ("A7._GB_GDP_O_1700-1870.csv","Great Britain (as defined by source)","great_britain_1700_1870")]:
        rows=read_sheet("broadberry_1270_1870/"+file)
        for r in rows:
            y=year_value(r["col_1"])
            if y is None:continue
            for col,sector in [("col_2","agriculture"),("col_3","industry"),("col_4","services"),("col_5","total")]:
                add(out,y,y,"annual",f"bb_real_output_index_{sector}_{suffix}",f"Real output index, {sector}",r[col],"index (1700=100)",territory,"reconstructed","broadberry","1700=100","Broadberry GDP(O) table; index series, not monetary GVA.")
            add(out,y,y,"annual",f"bb_nominal_gdp_{suffix}","Nominal GDP, output approach",r["col_7"],"£ million, current prices",territory,"reconstructed","broadberry","current prices","Broadberry GDP(O) table; nominal aggregate column.")

def build_feinstein(out):
    rows=read_sheet("feinstein_1855_1965/Table_1.csv")
    for r in rows:
        y=year_value(r["col_1"])
        if y is None:continue
        for col,vid,label in [
          ("col_2","feinstein_employment_income","Income from employment"),
          ("col_3","feinstein_self_employment_income","Income from self-employment"),
          ("col_4","feinstein_private_trading_profits","Trading profits of companies"),
          ("col_5","feinstein_public_corporation_surplus","Trading surplus of public corporations"),
          ("col_6","feinstein_public_enterprise_surplus","Trading surplus of other public enterprises"),
          ("col_7","feinstein_rent_income","Rent income"),
          ("col_8","feinstein_total_domestic_income","Total domestic income"),
          ("col_10","feinstein_gdp_factor_cost","GDP at factor cost"),
          ("col_12","feinstein_gnp_market_prices","Gross national product at market prices"),
          ("col_14","feinstein_nnp_factor_cost","Net national product at factor cost")]:
            add(out,y,y,"annual",vid,label,r[col],"£ million, current prices","United Kingdom (source-specific historical definition)","reconstructed","feinstein","current prices","Feinstein (1972), Table 1; factor-income account.")
def build_capital(out):
    rows=read_sheet("feinstein_capital_1750_1920/Table_I.csv")
    territory="Great Britain"
    cols=[("col_2","gross_fixed_capital_formation","Gross fixed capital formation","£ million per annum, current prices","flow"),("col_3","capital_retirements","Capital retirements","£ million per annum, current prices","flow"),("col_4","net_new_fixed_capital_formation","Net new fixed capital formation","£ million per annum, current prices","flow"),("col_5","gross_capital_stock","Gross capital stock","£ million, current prices","stock"),("col_6","depreciation","Depreciation","£ million per annum, current prices","flow"),("col_7","net_fixed_capital_formation","Net fixed capital formation","£ million per annum, current prices","flow"),("col_8","net_capital_stock","Net capital stock","£ million, current prices","stock")]
    for r in rows:
        label=(r.get("col_1") or "").strip()
        if label in {"Great Britain","United Kingdom"}:
            territory=label
            continue
        m=re.fullmatch(r"(\d{4})-(\d{4})",label)
        if m:
            start,end=map(int,m.groups()); year=(start+end)//2; period=label; freq="decadal_average"
        else:
            year=year_value(label)
            if year is None:continue
            period=str(year);freq="annual"
        for col,vid,name,unit,kind in cols:
            add(out,period,year,freq,f"feinstein_{vid}_{territory.lower().replace(' ','_')}",name,r.get(col),unit,territory,"reconstructed","capital","current prices",f"Feinstein/Pollard capital formation table; {kind}; decade rows retained as decade averages.")

def build_sefton(out):
    rows=read_sheet("sefton_weale_balanced_accounts_1920_1990/GDP.csv")
    for r in rows:
        y=year_value(r.get("col_1"))
        if y is None:continue
        for col,vid,label in [("col_2","personal_consumption","Personal consumption"),("col_3","gross_fixed_capital_formation","Gross fixed capital formation"),("col_4","change_in_inventories","Change in inventories"),("col_5","government_consumption","Government consumption"),("col_6","exports","Exports"),("col_7","imports","Imports"),("col_8","gdp_market_prices","GDP at market prices")]:
            add(out,y,y,"annual",f"sefton_{vid}",label,r[col],"£ million, current prices","United Kingdom (Sefton-Weale definition)","reconstructed","sefton","current prices","Sefton and Weale balanced national accounts, expenditure table.")
    rows=read_sheet("sefton_weale_balanced_accounts_1920_1990/Value_Added_by_Industry.csv")
    sectors=[("col_4","agriculture"),("col_7","mining_quarrying"),("col_10","oil_gas"),("col_13","manufacturing"),("col_16","construction"),("col_19","utilities"),("col_22","transport_communications"),("col_25","distribution"),("col_30","financial_services"),("col_31","ownership_dwellings"),("col_34","public_administration_defence"),("col_37","education_health"),("col_40","other_services"),("col_43","total_gdp_factor_cost")]
    for r in rows:
        y=year_value(r.get("col_1"))
        if y is None:continue
        for col,sector in sectors:
            add(out,y,y,"annual",f"sefton_gva_{sector}",f"Gross value added, {sector.replace('_',' ')}",r[col],"£ million, current prices","United Kingdom (Sefton-Weale definition)","reconstructed","sefton","current prices","Sefton and Weale value-added-by-industry table; source SIC/accounting definition.")

def build_bluebook(out):
    rows=read_sheet("ons_pre_esa95_bluebook_1948_1997/Table_1.1.csv")
    series=[("col_9","ons_old_gdp_market_current","GDP at market prices, current prices","£ million, current prices","current prices"),("col_11","ons_old_gnp_market_current","GNP at market prices, current prices","£ million, current prices","current prices"),("col_16","ons_old_gdp_market_kp90","GDP at market prices, constant prices","£ million, 1990 prices","1990 prices"),("col_18","ons_old_gdp_factor_kp90","GDP at factor cost, constant prices","£ million, 1990 prices","1990 prices"),("col_21","ons_old_gnp_factor_kp90","GNP at factor cost, constant prices","£ million, 1990 prices","1990 prices"),("col_24","ons_old_nnp_factor_kp90","NNP at factor cost, constant prices","£ million, 1990 prices","1990 prices")]
    for r in rows:
        y=year_value(r.get("col_1"))
        if y is None:continue
        for col,vid,label,unit,price in series:
            add(out,y,y,"annual",vid,label,r.get(col),unit,"United Kingdom (historical Blue Book definition)","observed","ons_bluebook",price,"Official Blue Book 1997 vintage; pre-ESA95 concepts, retained separately from current ONS series.")

def build_population_ons(out):
    base="ons_population_1838_2025/"
    for file,territory,columns in [
      ("Table_1.csv","United Kingdom (ONS mid-year estimates)",[("col_2","persons","Total population")]),
      ("Table_7.csv","England and Wales (ONS mid-year estimates)",[("col_2","persons","Total population"),("col_3","males","Male population"),("col_4","females","Female population")]),
      ("Table_4.csv","Great Britain (ONS mid-year estimates)",[("col_2","persons","Total population"),("col_3","males","Male population"),("col_4","females","Female population")])]:
        for r in read_sheet(base+file):
            y=year_value(r.get("col_1"))
            if y is None:continue
            for col,sex,label in columns:
                add(out,r["col_1"],y,"annual",f"ons_population_{territory.split()[0].lower()}_{sex}",label,r.get(col),"persons",territory,"observed","ons_population","mid-year population estimate","ONS historical population workbook; mid-year estimate.")
    # Age/sex matrices: columns are mid-year vintages, rows are age x sex.
    for file,territory,scale,age_group in [
      ("Table_2.csv","United Kingdom",1000,"quinary_age"),
      ("Table_3.csv","United Kingdom",1,"single_year_age"),
      ("Table_5.csv","Great Britain",1000,"quinary_age"),
      ("Table_6.csv","Great Britain",1,"single_year_age")]:
        rows=read_sheet(base+file)
        header=next((r for r in rows if (r.get("col_1") or "").strip()=="Age" and (r.get("col_2") or "").strip()=="Sex"),None)
        if not header:continue
        year_cols=[(k,year_value(v)) for k,v in header.items() if k.startswith("col_") and year_value(v)]
        for r in rows:
            age=(r.get("col_1") or "").strip();sex=(r.get("col_2") or "").strip()
            if not age or age=="Age" or not sex:continue
            for col,y in year_cols:
                value=number(r.get(col))
                if value is None:continue
                add(out,f"Mid-{y}",y,"annual",f"ons_population_{territory.lower().replace(' ','_')}_{age_group}",f"Population by age {age}, sex {sex}",value*scale,"persons",territory,"observed","ons_population","mid-year population estimate",f"ONS Table {file.split('_')[1].split('.')[0]}; age group {age}; sex {sex}; original table units scaled to persons.")


def build_ons_current_price_sector_gva(out):
    path=DATA/"raw"/"ons_bluebook_current_price_sector_gva_1990_2025.csv"
    method=("ONS UK National Accounts, Blue Book 2026 annual current-price GVA time-series tables; "
            "directly transcribed from the official ONS series tables. Aggregate ABML validation values "
            "are from the 22 December 2026 Quarterly National Accounts.")
    with path.open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            y=year_value(r.get("year"))
            if y is None:continue
            cdid=(r.get("cdid") or "").lower()
            vid=f"ons_gva_current_price_{cdid}"
            add(out,y,y,"annual",vid,r.get("variable"),r.get("value"),"£ million, current prices",
                r.get("territory") or "United Kingdom","observed","ons_bluebook_current_price",
                "current prices",method)
            out[-1]["source_url"]=r.get("source_url") or out[-1]["source_url"]

def build_horrell_io():
    rows=read_sheet("horrell_humphries_weale_io_1841/Sheet1.csv")
    header=next(r for r in rows if (r.get("col_1") or "").strip()=="" and (r.get("col_2") or "").strip()=="" and (r.get("col_3") or "").strip()=="Agriculture")
    industry_cols=[f"col_{i}" for i in range(3,20)]
    industry_names=[header[c].strip() for c in industry_cols]
    output=[]
    for r in rows:
        idx=number(r.get("col_1"));name=(r.get("col_2") or "").strip()
        if idx is None or not name or idx<1 or idx>17:continue
        for c,dest in zip(industry_cols,industry_names):
            v=number(r.get(c))
            # Blank cells in the published 1841 transaction matrix denote zero flows.
            output.append({"year":1841,"source_industry":name,"destination_industry":dest,"value":0.0 if v is None else v,"unit":"£ million, current prices","source_id":"horrell_humphries_weale_io_1841","status":"reconstructed"})
        for c,dest in [("col_21","Consumption"),("col_22","Investment"),("col_23","Exports")]:
            v=number(r.get(c))
            output.append({"year":1841,"source_industry":name,"destination_industry":dest,"value":0.0 if v is None else v,"unit":"£ million, current prices","source_id":"horrell_humphries_weale_io_1841","status":"reconstructed"})
    account=[]
    for rownum,field,unit in [(24,"value_added","£ million"),(27,"employment","thousand persons"),(28,"capital_stock","£ million")]:
        r=next((x for x in rows if int(x.get("_source_row") or 0)==rownum),None)
        if not r:continue
        for c,name in zip(industry_cols,industry_names):
            v=number(r.get(c))
            account.append({"year":1841,"industry":name,"variable":field,"value":0.0 if v is None else v,"unit":unit,"source_id":"horrell_humphries_weale_io_1841","status":"reconstructed"})
    return output,account


def build_io_coefficients(io,accounts):
    industries=list(dict.fromkeys(r["source_industry"] for r in io if r["destination_industry"] not in ("Consumption","Investment","Exports")))
    flows={(r["source_industry"],r["destination_industry"]):float(r["value"]) for r in io if r["destination_industry"] in industries}
    va={r["industry"]:float(r["value"]) for r in accounts if r["variable"]=="value_added"}
    gross_output={}
    for destination in industries:
        intermediate=sum(flows.get((supplier,destination),0.0) for supplier in industries)
        gross_output[destination]=intermediate+va.get(destination,0.0)
    coeff=[]
    for supplier in industries:
        for destination in industries:
            denominator=gross_output[destination]
            flow=flows.get((supplier,destination),0.0)
            coeff.append({"year":1841,"source_industry":supplier,"destination_industry":destination,
                "intermediate_input_million_gbp":flow,"destination_gross_output_million_gbp":denominator,
                "technical_coefficient":flow/denominator if denominator>0 else None,
                "value_added_share":va.get(destination,0.0)/denominator if denominator>0 else None,
                "source_id":"horrell_humphries_weale_io_1841"})
    groups={
        "Agriculture":["Agriculture"],
        "Industry":["Mining and Quarrying","Food, drink and tobacco","Metal Manufacture","Soap, candles and dyes","Textiles, clothing and leather goods","Metal goods","Bricks, pottery and glass","Other manufacturing","Gas and water"],
        "Construction":["Construction"],
        "Services":["Transport","Distribution","Domestic service","Other service","Public, administration and defence","Housing services"]
    }
    grouped_output={g:sum(gross_output.get(name,0.0) for name in members) for g,members in groups.items()}
    grouped_va={g:sum(va.get(name,0.0) for name in members) for g,members in groups.items()}
    coeff4=[]
    for supplier_group,suppliers in groups.items():
        for destination_group,destinations in groups.items():
            flow=sum(flows.get((supplier,destination),0.0) for supplier in suppliers for destination in destinations)
            denominator=grouped_output[destination_group]
            coeff4.append({"year":1841,"source_sector":supplier_group,"destination_sector":destination_group,
                "intermediate_input_million_gbp":flow,"destination_gross_output_million_gbp":denominator,
                "technical_coefficient":flow/denominator if denominator>0 else None,
                "value_added_share":grouped_va[destination_group]/denominator if denominator>0 else None,
                "source_id":"horrell_humphries_weale_io_1841"})
    return coeff,coeff4

def main():
    out=[]
    build_broadberry(out);build_feinstein(out);build_capital(out);build_sefton(out);build_bluebook(out);build_population_ons(out);build_ons_current_price_sector_gva(out)
    io,accounts=build_horrell_io()
    io_coeff,io_coeff4=build_io_coefficients(io,accounts)
    for account in accounts:
        var=account["variable"]
        label=f"{var.replace('_',' ').title()}, {account['industry']}"
        industry_slug=re.sub(r"[^a-z0-9]+","_",account["industry"].lower()).strip("_")
        add(out,"1841",1841,"benchmark",f"horrell_1841_{var}_{industry_slug}",label,account["value"],account["unit"],"United Kingdom of Great Britain and Ireland","reconstructed","horrell","1841 current-price benchmark","Horrell, Humphries and Weale 1841 input-output table; sector-level benchmark.")
    with (DATA/"reconstructed_observations.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=OUT_FIELDS);w.writeheader();w.writerows(out)
    for name,rows,fields in [
      ("input_output_1841.csv",io,["year","source_industry","destination_industry","value","unit","source_id","status"]),
      ("industry_accounts_1841.csv",accounts,["year","industry","variable","value","unit","source_id","status"]),
      ("input_output_coefficients_1841.csv",io_coeff,["year","source_industry","destination_industry","intermediate_input_million_gbp","destination_gross_output_million_gbp","technical_coefficient","value_added_share","source_id"]),
      ("input_output_coefficients_1841_4sector.csv",io_coeff4,["year","source_sector","destination_sector","intermediate_input_million_gbp","destination_gross_output_million_gbp","technical_coefficient","value_added_share","source_id"])]:
        with (DATA/name).open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    base=DATA/"observations_long.csv"
    combined=DATA/"historical_observations_long.csv"
    with combined.open("w",encoding="utf-8-sig",newline="") as out_f:
        writer=csv.DictWriter(out_f,fieldnames=OUT_FIELDS);writer.writeheader()
        with base.open(encoding="utf-8-sig",newline="") as in_f:
            for row in csv.DictReader(in_f):writer.writerow(row)
        with (DATA/"ons_series.csv").open(encoding="utf-8-sig",newline="") as in_f:
            for row in csv.DictReader(in_f):writer.writerow(row)
        writer.writerows(out)
    summary={"reconstructed_rows":len(out),"input_output_cells":len(io),"industry_account_rows":len(accounts),"input_output_coefficient_cells":len(io_coeff),"four_sector_io_cells":len(io_coeff4),"combined_rows":len(out)+sum(1 for _ in csv.DictReader(base.open(encoding="utf-8-sig",newline="")))+sum(1 for _ in csv.DictReader((DATA/"ons_series.csv").open(encoding="utf-8-sig",newline=""))),"sources":{"broadberry":sum(x["source_id"]=="broadberry" for x in out),"feinstein":sum(x["source_id"]=="feinstein" for x in out),"capital":sum(x["source_id"]=="capital" for x in out),"sefton":sum(x["source_id"]=="sefton" for x in out),"ons_bluebook":sum(x["source_id"]=="ons_bluebook" for x in out),"ons_population":sum(x["source_id"]=="ons_population" for x in out),"ons_bluebook_current_price":sum(x["source_id"]=="ons_bluebook_current_price" for x in out),"horrell":sum(x["source_id"]=="horrell" for x in out)}}
    (DATA/"reconstruction_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Historical workbook mappings:",json.dumps(summary,ensure_ascii=False))
    if summary["sources"]["broadberry"]<1000 or summary["sources"]["feinstein"]<100 or summary["sources"]["capital"]<100 or summary["sources"]["sefton"]<100 or summary["sources"]["ons_population"]<100:
        raise SystemExit("A required historical source mapping produced too few observations; inspect source sheets and mappings.")

if __name__=="__main__":main()
