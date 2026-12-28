"""Build a transparent annual long-run GDP history and conditional forecast.

Historical GDP per capita is benchmarked in 1990 international dollars and
log-interpolated between published benchmark years. It is not presented as
annual observed national accounts. The 1937-1970 factor panel is retained in
its original 1970-price yen basis and used for growth-accounting diagnostics.
"""
from __future__ import annotations
import csv, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "historical"
OUT = ROOT / "data" / "estimated"

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def fnum(v):
    return None if v is None or str(v).strip() in ("", "—", "-") else float(v)

def interpolate_benchmarks(rows, first, last):
    rows = sorted(rows, key=lambda r: int(r["year"]))
    out = []
    for left, right in zip(rows[:-1], rows[1:]):
        y0, y1 = int(left["year"]), int(right["year"])
        p0, p1 = float(left["gdp_per_capita_1990_intl_usd"]), float(right["gdp_per_capita_1990_intl_usd"])
        n0, n1 = float(left["population_million"]), float(right["population_million"])
        for year in range(y0, y1):
            t = (year-y0)/(y1-y0)
            pc = math.exp(math.log(p0)+(math.log(p1)-math.log(p0))*t)
            pop = math.exp(math.log(n0)+(math.log(n1)-math.log(n0))*t)
            exact = year in (y0, y1)
            out.append({
                "year": year,
                "gdp_per_capita_1990_intl_usd": pc,
                "population_million": pop,
                "real_gdp_million_1990_intl_usd": pc*pop,
                "data_class": "benchmark" if exact else "log_interpolated",
                "source_id": left["source_id"] if exact else "interpolation_between_published_benchmarks",
            })
    tail = rows[-1]
    out.append({"year": int(tail["year"]),
        "gdp_per_capita_1990_intl_usd": float(tail["gdp_per_capita_1990_intl_usd"]),
        "population_million": float(tail["population_million"]),
        "real_gdp_million_1990_intl_usd": float(tail["gdp_per_capita_1990_intl_usd"])*float(tail["population_million"]),
        "data_class": "benchmark", "source_id": tail["source_id"]})
    return [r for r in out if first <= r["year"] <= last]

def growth_accounting(rows):
    out=[]
    for a,b in zip(rows[:-1], rows[1:]):
        if int(b["year"]) != int(a["year"])+1:
            continue
        fields=("real_gdp_chain_million_yen_1970","capital_stock_million_yen_1970",
                "employed_thousand","arable_land_thousand_ha","tfp_index")
        vals={k:(fnum(a.get(k)),fnum(b.get(k))) for k in fields}
        if any(x is None or y is None or x<=0 or y<=0 for x,y in vals.values()):
            continue
        alpha=(fnum(a["capital_share"])+fnum(b["capital_share"]))/2
        beta=(fnum(a["labour_share"])+fnum(b["labour_share"]))/2
        gamma=(fnum(a["land_share"])+fnum(b["land_share"]))/2
        dy=math.log(vals[fields[0]][1]/vals[fields[0]][0])*100
        dk=math.log(vals[fields[1]][1]/vals[fields[1]][0])*100
        dl=math.log(vals[fields[2]][1]/vals[fields[2]][0])*100
        dt=math.log(vals[fields[3]][1]/vals[fields[3]][0])*100
        da=math.log(vals[fields[4]][1]/vals[fields[4]][0])*100
        out.append({"year":int(b["year"]),"gdp_growth_log_pct":dy,
            "capital_contribution_pp":alpha*dk,"labour_contribution_pp":beta*dl,
            "land_contribution_pp":gamma*dt,"published_tfp_growth_pct":da,
            "accounting_gap_pp":dy-alpha*dk-beta*dl-gamma*dt-da,
            "capital_share":alpha,"labour_share":beta,"land_share":gamma})
    return out

def forecast(population_base, horizon=20, base_year=2026, alpha=.35, depreciation=.05,
             investment_growth_pct=2.0, tfp_growth_pct=1.0,
             population_growth_pct=None, participation_hours_adjustment_pct=0.2):
    """Cohort-consistent forecast: population is a state, not an imposed growth rate.

    The three broad age groups are advanced annually using transparent transition
    rates. This is a compact scenario engine, not an age-sex official projection.
    """
    groups = population_base.get("groups", {})
    children = float(groups.get("children_0_14", 0.0))
    working = float(groups.get("working_age_15_64", 0.0))
    elderly = float(groups.get("elderly_65_plus", 0.0))
    if min(children, working, elderly) < 0 or children + working + elderly <= 0:
        raise ValueError("Population base must contain positive 0-14, 15-64 and 65+ groups")
    assumptions = population_base.get("assumptions", {})
    births = float(assumptions.get("annual_births_million", 0.67))
    migration = float(assumptions.get("annual_net_migration_million", 0.30))
    mort_c = float(assumptions.get("child_mortality_rate", 0.0005))
    mort_w = float(assumptions.get("working_mortality_rate", 0.002))
    mort_e = float(assumptions.get("elderly_mortality_rate", 0.045))
    rates = (mort_c, mort_w, mort_e)
    if births < 0 or any(x < 0 or x > 1 for x in rates):
        raise ValueError("Invalid births or mortality assumption")
    k = 100.0
    inv = depreciation * k
    tfp = 100.0
    labour = 100.0
    result = []
    for step in range(1, int(horizon) + 1):
        # Approximate one-year cohort transitions over the 15-year and 50-year bands.
        c_to_w = children / 15.0
        w_to_e = working / 50.0
        children = children * (1.0 - mort_c) - c_to_w + births + migration * 0.10
        working = working * (1.0 - mort_w) - w_to_e + c_to_w + migration * 0.75
        elderly = elderly * (1.0 - mort_e) + w_to_e + migration * 0.15
        children, working, elderly = max(0.0, children), max(0.0, working), max(0.0, elderly)
        pop = children + working + elderly
        labour *= math.exp(participation_hours_adjustment_pct / 100.0)
        # Labour input follows working-age population and the participation/hours index.
        labour_index = 100.0 * (working / float(groups["working_age_15_64"])) * labour / 100.0
        inv *= 1.0 + investment_growth_pct / 100.0
        k = (1.0 - depreciation) * k + inv
        tfp *= math.exp(tfp_growth_pct / 100.0)
        y = 100.0 * (tfp / 100.0) * (k / 100.0) ** alpha * (labour_index / 100.0) ** (1.0 - alpha)
        result.append({
            "year": base_year + step,
            "population_million": pop,
            "children_million": children,
            "working_age_million": working,
            "elderly_million": elderly,
            "labour_input_index": labour_index,
            "capital_index": k,
            "tfp_index": tfp,
            "real_gdp_index_base_100": y,
            "scenario": "conditional"
        })
    return result

def run(horizon=20):
    benchmarks=read_csv(DATA/"gdp_per_capita_benchmarks.csv")
    history=interpolate_benchmarks(benchmarks,1721,2010)
    wdi=read_csv(DATA/"gdp_wdi_link.csv")
    wdi_base=next(r for r in wdi if int(r["year"])==2010)
    gdp_base=history[-1]["real_gdp_million_1990_intl_usd"]
    for r in wdi:
        year=int(r["year"])
        if year<=2010: continue
        linked_gdp=gdp_base*float(r["gdp_constant_2015_usd"])/float(wdi_base["gdp_constant_2015_usd"])
        population=float(r["population_million"])
        history.append({"year":year,
            "gdp_per_capita_1990_intl_usd":linked_gdp/population,
            "population_million":population,
            "real_gdp_million_1990_intl_usd":linked_gdp,
            "data_class":"wdi_growth_linked",
            "source_id":"world_bank_wdi_ny_gdp_mktp_kd_sp_pop_totl"})
    factors=read_csv(DATA/"factor_panel_1937_1970.csv")
    diagnostics=growth_accounting(factors)
    jip=read_csv(DATA/"factor_panel_jip.csv")
    jip_diagnostics=[]
    for r in jip:
        required=("value_added_growth_pct","labour_hours_contribution_pp","labour_quality_contribution_pp","capital_stock_contribution_pp","capital_quality_contribution_pp","tfp_growth_pct")
        if any(fnum(r.get(k)) is None for k in required): continue
        labour_hours=fnum(r["labour_hours_contribution_pp"])
        labour_quality=fnum(r["labour_quality_contribution_pp"])
        capital_stock=fnum(r["capital_stock_contribution_pp"])
        capital_quality=fnum(r["capital_quality_contribution_pp"])
        tfp=fnum(r["tfp_growth_pct"])
        growth=fnum(r["value_added_growth_pct"])
        residual=growth-labour_hours-labour_quality-capital_stock-capital_quality-tfp
        jip_diagnostics.append({"year":int(r["year"]),"value_added_growth_pct":growth,
            "labour_hours_contribution_pp":labour_hours,"labour_quality_contribution_pp":labour_quality,
            "labour_total_contribution_pp":labour_hours+labour_quality,
            "capital_stock_contribution_pp":capital_stock,"capital_quality_contribution_pp":capital_quality,
            "capital_total_contribution_pp":capital_stock+capital_quality,
            "tfp_growth_pct":tfp,"accounting_residual_pp":residual,
            "labour_input_index_2015_1":fnum(r["labour_input_index_2015_1"]),
            "capital_input_index_2015_1":fnum(r["capital_input_index_2015_1"]),
            "labour_share":fnum(r["labour_share"]),"capital_share":fnum(r["capital_share"])})
    popbase=json.loads((ROOT/"data"/"processed"/"population_base.json").read_text(encoding="utf-8"))
    jip2015_indices=read_csv(DATA/"factor_panel_jip2015_1970_2012.csv")
    jip2015_periods=read_csv(DATA/"jip2015_growth_accounting_periods.csv")
    jip2015_index_rows=[]
    for r in jip2015_indices:
        jip2015_index_rows.append({"year":int(r["year"]),"labour_input_index_2000_1":fnum(r["labour_input_index_2000_1"]),
            "manhours_index_2000_1":fnum(r["manhours_index_2000_1"]),"labour_quality_index_2000_1":fnum(r["labour_quality_index_2000_1"]),
            "capital_service_input_index_2000_1":fnum(r["capital_service_input_index_2000_1"]),"capital_stock_index_2000_1":fnum(r["capital_stock_index_2000_1"]),
            "capital_quality_index_2000_1":fnum(r["capital_quality_index_2000_1"])})
    jip2015_period_rows=[]
    for r in jip2015_periods:
        jip2015_period_rows.append({"period":r["period"],**{k:fnum(v) for k,v in r.items() if k not in ("period","source_id","quality_flag")}})
    forecast_base_year=max(2026,history[-1]["year"])
    forecast_rows=forecast(popbase,horizon=horizon,base_year=forecast_base_year)
    return {"status":"ok","historical_period":[1721,history[-1]["year"]],
        "historical_method":"Published GDP-per-capita benchmarks through 2010; log-linear interpolation between benchmarks; post-2010 years linked by World Bank real GDP growth rates with annual population observations through the latest common year.",
        "historical_unit":"million 1990 international dollars",
        "benchmark_count":len(benchmarks),"wdi_growth_linked_rows":sum(r["data_class"]=="wdi_growth_linked" for r in history),"annual_history_rows":len(history),
        "history":history,"factor_period":[1937,1970],
        "factor_diagnostics":diagnostics,"factor_diagnostic_rows":len(diagnostics),
        "jip_factor_period":[int(jip[0]["year"]),int(jip[-1]["year"])],"jip_factor_diagnostics":jip_diagnostics,"jip_factor_diagnostic_rows":len(jip_diagnostics),
        "jip2015_factor_period":[int(jip2015_indices[0]["year"]),int(jip2015_indices[-1]["year"])],"jip2015_factor_indices":jip2015_index_rows,"jip2015_factor_index_rows":len(jip2015_index_rows),"jip2015_growth_accounting_periods":jip2015_period_rows,"jip2015_growth_accounting_period_rows":len(jip2015_period_rows),
        "jip_latest_partial":{"year":int(jip[-1]["year"]),"real_value_added_million_yen_2015":fnum(jip[-1]["real_value_added_million_yen_2015"]),"labour_input_index_2015_1":fnum(jip[-1]["labour_input_index_2015_1"]),"capital_input_available":bool(jip[-1].get("capital_input_index_2015_1")),"tfp_growth_available":bool(jip[-1].get("tfp_growth_pct"))},
        "forecast_base_year":forecast_base_year,"forecast_population_base_million":sum(popbase["groups"].values()),"forecast":forecast_rows,
        "forecast_assumptions":{"capital_share":.35,"depreciation":.05,
            "investment_growth_pct":2.0,"tfp_growth_pct":1.0,
            "population_growth_pct":-.4,
            "participation_hours_adjustment_pct":.2,"labour_growth_pct":-.2,"initial_capital_index":100,
            "initial_tfp_index":100,"initial_labour_index":100,
            "population_base_source":popbase["source"]},
        "limitations":["Annual values between historical benchmarks are interpolations, not observed annual GDP.",
            "Historical GDP benchmarks use 1990 international dollars. Post-2010 levels are linked by World Bank real GDP growth rates, not independently observed in 1990 international dollars.",
            "The 1937-1970 factor panel is a separate published 1970-price yen dataset.",
            "The 2026 onward path is a conditional normalized scenario, not an official forecast.",
            "Quarterly GDP observations are maintained in the separate quarterly model and are not yet reconciled with the annual WDI series."]}

def write_outputs(result):
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"long_run_model.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (OUT/"long_run_annual.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(result["history"][0].keys()))
        w.writeheader(); w.writerows(result["history"])
    with (OUT/"growth_accounting_1937_1970.csv").open("w",encoding="utf-8",newline="") as f:
        rows=result["factor_diagnostics"]
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    with (OUT/"jip2015_growth_accounting_periods.csv").open("w",encoding="utf-8",newline="") as f:
        rows=result["jip2015_growth_accounting_periods"]
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    with (OUT/"jip_growth_accounting.csv").open("w",encoding="utf-8",newline="") as f:
        rows=result["jip_factor_diagnostics"]
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

if __name__=="__main__":
    result=run()
    write_outputs(result)
    print(json.dumps({k:v for k,v in result.items() if k not in ("history","forecast","factor_diagnostics")},ensure_ascii=False,indent=2))
