#!/usr/bin/env python3
"""Estimate UK DSGE capital and investment parameters from annual ONS observations."""
import csv,json,math,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/"data"/"historical"; BASE=ROOT/"data"/"parameters"/"calibration.json"
def rows():
 p=DATA/"historical_observations_long.csv"
 if not p.exists(): p=DATA/"observations_long.csv"
 with p.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def series(rs,source,var):
 out={}
 for r in rs:
  if r.get("source_id")==source and r.get("variable_id")==var and r.get("frequency")=="annual":
   try:out[int(r["year"])]=float(r["value"])
   except (ValueError,TypeError):pass
 return out
def growth(s,lo,hi):
 ys=sorted(y for y in s if lo<=y<=hi);return {b:math.log(s[b]/s[a]) for a,b in zip(ys,ys[1:]) if b==a+1 and s[a]>0 and s[b]>0}
def mean(v):return statistics.mean(v) if v else None
def median(v):return statistics.median(v) if v else None
def main():
 rs=rows();base=json.loads(BASE.read_text())
 gdp=series(rs,"ons_abmi","gdp_cvm_sa"); inv=series(rs,"ons_npqt","gfcf_cvm_sa"); pop=series(rs,"ons_ukpop","population_uk")
 gross=series(rs,"ons_mlr2","gross_capital_stock_cvm"); net=series(rs,"ons_mlr3","net_capital_stock_cvm"); cfc=series(rs,"ons_ciha","capital_consumption_cvm")
 common=sorted(y for y in set(gdp)&set(inv)&set(pop)&set(net)&set(cfc) if y<=2025)
 if not common:raise RuntimeError("No common annual ONS GDP/GFCF/population/net-capital-stock/CFC observation.")
 year=common[-1]; ky=net[year]*1000/gdp[year]; iy=inv[year]/gdp[year]
 ds=[cfc[y]/1000/net[y] for y in sorted(set(cfc)&set(net)) if 1995<=y<=year and net[y]>0 and cfc[y]>=0]
 delta=median(ds)
 if delta is None:raise RuntimeError("ONS CFC and net capital stock are required to estimate depreciation.")
 # Historical factor-income shares; self-employment mixed income is split 50/50.
 emp=series(rs,"feinstein","feinstein_employment_income");mix=series(rs,"feinstein","feinstein_self_employment_income");yf=series(rs,"feinstein","feinstein_gdp_factor_cost")
 prof=series(rs,"feinstein","feinstein_private_trading_profits");corp=series(rs,"feinstein","feinstein_public_corporation_surplus");pub=series(rs,"feinstein","feinstein_public_enterprise_surplus");rent=series(rs,"feinstein","feinstein_rent_income")
 shares=[(prof.get(y,0)+corp.get(y,0)+pub.get(y,0)+rent.get(y,0)+.5*mix[y])/yf[y] for y in set(emp)&set(mix)&set(yf) if yf[y]>0]
 alpha=max(.10,min(.65,median(shares) if shares else base["production"]["capital_share"]))
 energy=base["production"]["energy_share"];beta=1-alpha-energy
 popg=growth(pop,2000,year);gdpg=growth(gdp,1995,year)
 emp_ons=series(rs,"ons_mgrz","employment_level");hours=series(rs,"ons_ybus","actual_weekly_hours_total");avg=series(rs,"ons_ybuv","actual_weekly_hours_average")
 employg=growth(emp_ons if emp_ons else series(rs,"boe_millennium_v3_1","employment"),1990,year)
 hourg=growth(hours,1990,year)
 labour_growth=(mean(hourg.values())-mean(popg.values())) if hourg and popg else (mean(employg.values())-mean(popg.values()) if employg and popg else mean(employg.values()))
 participation=emp_ons[year]*1000/pop[year] if year in emp_ons else None
 # Source-consistent annual TFP residual.
 yreal=series(rs,"boe_millennium_v3_1","real-uk-gdp-at-factor-cost-geographically-consistent");ks=series(rs,"boe_millennium_v3_1","capital-services-whole-economy");lab=hours if hours else series(rs,"boe_millennium_v3_1","employment")
 yrs=sorted(set(yreal)&set(ks)&set(lab));tr=[]
 for a,z in zip(yrs,yrs[1:]):
  if z!=a+1 or z<1855 or min(yreal[a],yreal[z],ks[a],ks[z],lab[a],lab[z])<=0:continue
  tr.append({"year":z,"growth":math.log(yreal[z]/yreal[a])-alpha*math.log(ks[z]/ks[a])-beta*math.log(lab[z]/lab[a])})
 tfp_recent=median([x["growth"] for x in tr if x["year"]>=1990]);tfp_long=median([x["growth"] for x in tr]);tfp=tfp_recent if tfp_recent is not None else tfp_long
 net_iy=iy-delta*ky
 sector_ids={"agriculture":"kkd5","mining":"kkd7","manufacturing":"kke3","electricity":"kkh7","water":"kkh9","construction":"kki3","services":"kkj7"}
 sector_detail={k:series(rs,"ons_bluebook_current_price",f"ons_gva_current_price_{v}").get(year) for k,v in sector_ids.items()}
 sector_groups={"agriculture":sector_detail.get("agriculture"),"industry":sum(sector_detail.get(k) or 0 for k in ("mining","manufacturing","electricity","water")),"construction":sector_detail.get("construction"),"services":sector_detail.get("services")}
 sector_sum=sum(sector_groups.values()) if all(v is not None for v in sector_groups.values()) else None
 sector_shares={k:v/sector_sum for k,v in sector_groups.items()} if sector_sum else {}
 aggregate_cp=series(rs,"ons_bluebook_current_price","ons_gva_current_price_abml").get(year)
 sector_coverage=sector_sum/aggregate_cp if sector_sum and aggregate_cp else None
 anchors={"year":year,"real_gdp_cvm_million_gbp":gdp[year],"gross_fixed_capital_formation_cvm_million_gbp":inv[year],"population_persons":pop[year],"gross_capital_stock_cvm_billion_gbp":gross.get(year),"net_capital_stock_cvm_billion_gbp":net[year],"consumption_of_fixed_capital_cvm_million_gbp":cfc[year],"capital_output_ratio":ky,"gfcf_to_gdp_ratio":iy,"net_investment_share":net_iy,"depreciation_rate_cfc_to_net_capital_stock":cfc[year]/1000/net[year],"real_gdp_per_capita_gbp":gdp[year]*1e6/pop[year]}
 report={"status":"historical_data_calibration_estimate","base_year":year,"normalization":{"real_gdp_index":100,"population_index":100},"anchors":anchors,
 "estimated_parameters":{"capital_share":{"value":alpha,"method":"Median historical capital-income share; mixed self-employment income split 50/50.","observations":len(shares)},"energy_share":{"value":energy,"method":"Explicit prior; not separately identified."},"depreciation":{"value":delta,"method":"Median annual ONS CIHA consumption of fixed capital / MLR3 net capital stock, 1995-base year.","observations":len(ds),"range":[min(ds),max(ds)]},"capital_output_ratio":{"value":ky,"method":"ONS MLR3 net capital stock / ABMI real GDP, common annual CVM."},"gross_investment_share":{"value":iy,"method":"ONS NPQT gross fixed capital formation / ABMI real GDP, annual CVM."},"net_investment_share":{"value":net_iy,"method":"Gross investment share less ONS depreciation rate times net capital-output ratio."},"sector_gva_current_prices":{"year":year,"values_million_gbp":sector_detail,"grouped_values_million_gbp":sector_groups,"shares":sector_shares,"mapped_sector_total_million_gbp":sector_sum,"ons_aggregate_gva_current_prices_million_gbp":aggregate_cp,"coverage_ratio":sector_coverage,"method":"ONS Blue Book 2026 current-price GVA series; mining, manufacturing, electricity and water are grouped as industry."},"tfp_growth_since_1990":{"value":tfp_recent,"observations":len(tr)}},
 "calibration_parameters":{"production":{"capital_share":alpha,"depreciation":delta,"capital_output_ratio":ky,"gross_investment_share":iy,"net_investment_share":net_iy},"households":{"participation":participation,"hours_per_worker":avg.get(year)},"sectors":sector_shares},
 "scenario_growth_inputs":{"population_growth":math.exp(mean(popg.values()))-1 if popg else None,"labour_growth":math.exp(labour_growth)-1 if labour_growth is not None else None,"tfp_growth":math.exp(tfp)-1 if tfp is not None else None},
 "limitations":["K is net productive capital; K(t+1)=(1-delta)K(t)+GFCF_t.","ONS CVM chain-linked levels are not additive; aggregate ratios are used as calibration anchors.","Energy share remains a prior; capital share depends on the 50/50 mixed-income allocation.","Historical territorial, price and accounting definitions are not automatically spliced.","The latest common annual observation is selected no later than 2025; incomplete 2026 observations are excluded.","The DSGE production block remains aggregate; current-price sector weights are stored as observed calibration data for a future multi-sector production-network extension."]}
 (DATA/"historical_calibration.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 with (DATA/"tfp_residual_history.csv").open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=["year","tfp_growth"]);w.writeheader();w.writerows({"year":x["year"],"tfp_growth":x["growth"]} for x in tr)
 print(json.dumps(anchors,ensure_ascii=False))
if __name__=="__main__":main()
