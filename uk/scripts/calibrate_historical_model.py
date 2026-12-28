#!/usr/bin/env python3
"""Estimate auditable DSGE calibration anchors from the historical observation ledger."""
import csv, json, math, statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"historical"
BASE=ROOT/"data"/"parameters"/"calibration.json"
def read_rows():
    path=DATA/"historical_observations_long.csv"
    with path.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def annual_series(rows,source,variable):
    out={}
    for r in rows:
        if r["source_id"]!=source or r["variable_id"]!=variable or r["frequency"]!="annual":continue
        try:out[int(r["year"])]=float(r["value"])
        except (ValueError,TypeError):pass
    return out
def growth_rates(series,first=None,last=None):
    years=sorted(series)
    out={}
    for y0,y1 in zip(years,years[1:]):
        if y1!=y0+1:continue
        if first and y1<first:continue
        if last and y1>last:continue
        a,b=series[y0],series[y1]
        if a>0 and b>0:out[y1]=math.log(b/a)
    return out
def mean_or_none(values):
    return statistics.mean(values) if values else None
def median_or_none(values):
    return statistics.median(values) if values else None
def latest(series,year):
    return series.get(year)
def main():
    rows=read_rows()
    base=json.loads(BASE.read_text(encoding="utf-8"))
    # Modern official ONS anchor series: annual rows only, not mixed with quarters.
    gdp=annual_series(rows,"ons_abmi","gdp_cvm_sa")
    gfcf=annual_series(rows,"ons_npqt","gfcf_cvm_sa")
    population=annual_series(rows,"ons_ukpop","population_uk")
    gva=annual_series(rows,"ons_abmm","gva_total_cvm_sa")
    capital_stock=annual_series(rows,"ons_mlr2","gross_capital_stock_cvm")
    sector_series={
      "agriculture":annual_series(rows,"ons_kl8s","gva_agriculture_cvm"),
      "manufacturing":annual_series(rows,"ons_kl8v","gva_manufacturing_cvm"),
      "construction":annual_series(rows,"ons_kl9d","gva_construction_cvm")
    }
    base_year=2025
    common_capital_years=sorted(set(capital_stock)&set(gdp))
    capital_ratio_year=common_capital_years[-1] if common_capital_years else None
    capital_output_ratio=(capital_stock[capital_ratio_year]*1000/gdp[capital_ratio_year]) if capital_ratio_year and gdp[capital_ratio_year]>0 else None
    anchors={
      "year":base_year,
      "capital_output_ratio_year":capital_ratio_year,
      "capital_output_ratio":capital_output_ratio,
      "real_gdp_cvm_million_gbp":latest(gdp,base_year),
      "gross_fixed_capital_formation_cvm_million_gbp":latest(gfcf,base_year),
      "gross_value_added_cvm_million_gbp":latest(gva,base_year),
      "population_persons":latest(population,base_year),
      "gross_capital_stock_cvm_billion_gbp":latest(capital_stock,base_year),
      "real_gdp_per_capita_gbp":(latest(gdp,base_year)*1_000_000/latest(population,base_year)) if latest(gdp,base_year) and latest(population,base_year) else None,
      "gfcf_to_gdp_ratio":(latest(gfcf,base_year)/latest(gdp,base_year)) if latest(gfcf,base_year) and latest(gdp,base_year) else None,
      "gva_to_gdp_ratio":(latest(gva,base_year)/latest(gdp,base_year)) if latest(gva,base_year) and latest(gdp,base_year) else None,
      "industry_gva_cvm_million_gbp":{k:latest(v,base_year) for k,v in sector_series.items()}
    }
    # Factor-income shares: split mixed self-employment income 50/50.
    emp=annual_series(rows,"feinstein","feinstein_employment_income")
    mixed=annual_series(rows,"feinstein","feinstein_self_employment_income")
    gdp_fc=annual_series(rows,"feinstein","feinstein_gdp_factor_cost")
    profits=annual_series(rows,"feinstein","feinstein_private_trading_profits")
    public_corp=annual_series(rows,"feinstein","feinstein_public_corporation_surplus")
    public_enterprise=annual_series(rows,"feinstein","feinstein_public_enterprise_surplus")
    rents=annual_series(rows,"feinstein","feinstein_rent_income")
    labour_shares=[];capital_shares=[]
    for y in sorted(set(emp)&set(mixed)&set(gdp_fc)):
        if gdp_fc[y]<=0:continue
        labour_shares.append((emp[y]+0.5*mixed[y])/gdp_fc[y])
        cap_income=(profits.get(y,0)+public_corp.get(y,0)+public_enterprise.get(y,0)+rents.get(y,0)+0.5*mixed[y])
        capital_shares.append(cap_income/gdp_fc[y])
    energy_share=float(base["production"]["energy_share"])
    alpha_income=median_or_none(capital_shares)
    # Use direct capital-income share as a check; energy share remains an explicit prior.
    alpha=alpha_income if alpha_income is not None else float(base["production"]["capital_share"])
    alpha=max(0.10,min(0.65,alpha))
    beta=1-alpha-energy_share
    # Depreciation: annual UK rows in Feinstein/Pollard, depreciation / gross capital stock.
    dep=annual_series(rows,"capital","feinstein_depreciation_united_kingdom")
    gross=annual_series(rows,"capital","feinstein_gross_capital_stock_united_kingdom")
    dep_rates=[dep[y]/gross[y] for y in set(dep)&set(gross) if y>=1851 and gross[y]>0 and dep[y]>=0]
    depreciation=median_or_none(dep_rates)
    if depreciation is None:depreciation=float(base["production"]["depreciation"])
    depreciation=max(0.005,min(0.15,depreciation))
    # Solow residual from source-consistent real GDP, capital services and employment.
    y_real=annual_series(rows,"boe_millennium_v3_1","real-uk-gdp-at-factor-cost-geographically-consistent")
    k_services=annual_series(rows,"boe_millennium_v3_1","capital-services-whole-economy")
    labour=annual_series(rows,"boe_millennium_v3_1","employment")
    labour_hours=annual_series(rows,"ons_ybus","actual_weekly_hours_total")
    labour_input=labour_hours if labour_hours else labour
    common=sorted(set(y_real)&set(k_services)&set(labour_input))
    tfp_residual=[]
    for y0,y1 in zip(common,common[1:]):
        if y1!=y0+1 or y1<1855:continue
        vals=[y_real[y0],y_real[y1],k_services[y0],k_services[y1],labour_input[y0],labour_input[y1]]
        if min(vals)<=0:continue
        dy=math.log(y_real[y1]/y_real[y0])
        dk=math.log(k_services[y1]/k_services[y0])
        dl=math.log(labour_input[y1]/labour_input[y0])
        tfp_residual.append({"year":y1,"growth":dy-alpha*dk-beta*dl})
    tfp_long=median_or_none([x["growth"] for x in tfp_residual])
    tfp_recent=median_or_none([x["growth"] for x in tfp_residual if x["year"]>=1990])
    employment_ons=annual_series(rows,"ons_mgrz","employment_level")
    employment_growth=growth_rates(employment_ons if employment_ons else labour,1990,2025 if employment_ons else 2016)
    pop_growth=growth_rates(population,2000,2025)
    real_gdp_growth=growth_rates(gdp,1995,2025)
    employment_anchor=employment_ons.get(base_year)
    population_anchor=population.get(base_year)
    employment_population_ratio=(employment_anchor*1000/population_anchor) if employment_anchor and population_anchor else None
    average_hours=annual_series(rows,"ons_ybuv","actual_weekly_hours_average")
    total_hours=annual_series(rows,"ons_ybus","actual_weekly_hours_total")
    hours_per_worker=average_hours.get(base_year)
    if hours_per_worker is None and employment_anchor and total_hours.get(base_year):
        hours_per_worker=total_hours[base_year]/employment_anchor*1000
    employment_rate=annual_series(rows,"ons_lf24","employment_rate_16_64").get(base_year)
    total_hours_growth=growth_rates(total_hours,1990,2025)
    if total_hours_growth and pop_growth:
        labour_growth_log=mean_or_none(total_hours_growth.values())-mean_or_none(pop_growth.values())
    elif employment_growth and pop_growth:
        labour_growth_log=mean_or_none(employment_growth.values())-mean_or_none(pop_growth.values())
    else:
        labour_growth_log=mean_or_none(employment_growth.values()) if employment_growth else None
    gross_investment_share=anchors["gfcf_to_gdp_ratio"]
    net_investment_share=(gross_investment_share-depreciation*capital_output_ratio) if gross_investment_share is not None and capital_output_ratio is not None else None
    report={
      "status":"historical_data_calibration_estimate",
      "base_year":base_year,
      "normalization":{"real_gdp_index":100,"population_index":100},
      "anchors":anchors,
      "estimated_parameters":{
        "capital_share":{"value":alpha,"method":"Median capital-income share from Feinstein Table 1; mixed self-employment income split 50/50.","observations":len(capital_shares),"range":[min(capital_shares),max(capital_shares)] if capital_shares else None},
        "energy_share":{"value":energy_share,"method":"Retained prior from the structural model; not separately identified in these accounts."},
        "depreciation":{"value":depreciation,"method":"Median annual depreciation / gross capital stock from Feinstein/Pollard UK capital accounts, 1851-1920.","observations":len(dep_rates),"range":[min(dep_rates),max(dep_rates)] if dep_rates else None},
        "capital_output_ratio":{"value":capital_output_ratio,"method":"ONS gross capital stock (billion GBP CVM) converted to million GBP and divided by ONS real GDP at the latest common annual observation.","year":capital_ratio_year},
        "net_investment_share":{"value":net_investment_share,"method":"ONS gross fixed capital formation / GDP less depreciation times observed capital-output ratio."},
        "participation":{"value":employment_population_ratio,"method":"2025 ONS employment level (thousand persons) divided by 2025 ONS UK population (persons)."},
        "labour_share":{"value":median_or_none(labour_shares),"method":"Median employment income plus half of mixed self-employment income divided by GDP at factor cost.","observations":len(labour_shares)},
        "tfp_growth_long_run":{"value":tfp_long,"method":"Median annual Solow residual using geographically consistent real UK GDP, real capital services and ONS total actual weekly hours where available; otherwise Bank of England employment; alpha above; energy efficiency held constant.","observations":len(tfp_residual)},
        "tfp_growth_since_1990":{"value":tfp_recent,"method":"Same residual restricted to 1990 onward."},
        "population_growth_2000_2025":{"value":mean_or_none(pop_growth.values()),"method":"Mean annual log growth in ONS mid-year UK population estimates.","observations":len(pop_growth)},
        "employment_growth_1990_2025":{"value":mean_or_none(employment_growth.values()),"method":"Mean annual log growth in ONS employment level; Bank of England employment used only if ONS series is unavailable.","observations":len(employment_growth)},
        "total_hours_growth_1990_2025":{"value":mean_or_none(total_hours_growth.values()),"method":"Mean annual log growth in ONS total actual weekly hours worked.","observations":len(total_hours_growth)},
        "labour_input_growth_net_of_population":{"value":labour_growth_log,"method":"Total actual weekly hours growth less population growth; this is the growth rate applied to the model's employment-to-population ratio."},
        "real_gdp_growth_1995_2025":{"value":mean_or_none(real_gdp_growth.values()),"method":"Mean annual log growth in ONS annual GDP CVM series.","observations":len(real_gdp_growth)},
        "employment_to_population_ratio_2025":{"value":employment_population_ratio,"method":"ONS employment level (thousand persons) divided by ONS UK population (persons), 2025."},
        "employment_rate_16_64_2025":{"value":employment_rate/100 if employment_rate is not None else None,"method":"ONS Labour Force Survey employment rate for ages 16-64, 2025."},
        "hours_per_worker_2025":{"value":hours_per_worker,"method":"ONS average actual weekly hours worked per worker, 2025."},
        "gross_investment_share_2025":{"value":gross_investment_share,"method":"ONS gross fixed capital formation CVM divided by real GDP CVM, 2025."},
        "net_investment_share_2025":{"value":net_investment_share,"method":"Gross investment share less estimated depreciation times observed capital-output ratio."}
      },
      "calibration_parameters":{"production":{"capital_share":alpha,"depreciation":depreciation,"capital_output_ratio":capital_output_ratio,"net_investment_share":net_investment_share},"households":{"participation":employment_population_ratio,"hours_per_worker":hours_per_worker}},
      "scenario_growth_inputs":{
        "population_growth":(math.exp(mean_or_none(pop_growth.values()))-1) if pop_growth else None,
        "labour_growth":(math.exp(labour_growth_log)-1) if labour_growth_log is not None else None,
        "tfp_growth":(math.exp(tfp_recent if tfp_recent is not None else tfp_long)-1) if (tfp_recent is not None or tfp_long is not None) else None
      },
      "source_selection":{
        "modern_anchor":"ONS annual series; annual observations selected separately from quarterly rows.",
        "income_shares":"Feinstein (1972), Table 1, 1855-1965.",
        "depreciation":"Feinstein/Pollard, Studies in Capital Formation, annual UK observations 1851-1920.",
        "tfp":"Bank of England Millennium annual geographically consistent real GDP, capital services and employment."
      },
      "limitations":[
        "CVM industry components are not additive; sector GVA values are retained as separate observed series and are not normalized into shares. Sector weights remain baseline priors until a consistent current-price industry breakdown is mapped.",
        "The 1841 input-output matrix is retained as a separate structural benchmark; it is not mechanically imposed on modern production coefficients.",
        "Energy share remains an explicit prior, not an identified historical estimate.",
        "Capital share depends on the 50/50 allocation of mixed self-employment income; the full empirical range is reported.",
        "Historical source series retain their own territorial, price and accounting definitions; no automatic level splicing is performed.",
        "Population and GDP anchors use 2025 annual observations; quarterly 2026 values remain available separately."
      ]
    }
    (DATA/"historical_calibration.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (DATA/"tfp_residual_history.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["year","tfp_growth"]);w.writeheader();w.writerows({"year":x["year"],"tfp_growth":x["growth"]} for x in tfp_residual)
    print("Historical calibration anchors:",json.dumps(anchors,ensure_ascii=False))
    print("Estimated parameters:",json.dumps(report["estimated_parameters"],ensure_ascii=False))
    if anchors["real_gdp_cvm_million_gbp"] is None or anchors["population_persons"] is None:
        print("WARNING: current ONS GDP/population anchor incomplete; historical calibration remains provisional.")
if __name__=="__main__":main()
