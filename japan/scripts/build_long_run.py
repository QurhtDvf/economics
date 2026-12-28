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
    if v is None: return None
    value=str(v).strip().replace(",","").replace("%","")
    return None if value in ("","—","–","―","-") else float(value)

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

def growth_accounting_appendix1(rows):
    """Annual macro growth accounting from Appendix Table 1 (1934-36 price basis)."""
    out = []
    for a, b in zip(rows[:-1], rows[1:]):
        if int(b["year"]) != int(a["year"]) + 1:
            continue
        keys = ("real_gdp_chain_million_yen_1934_36", "capital_stock_million_yen_1934_36",
                "employed_thousand", "arable_land_thousand_ha", "tfp_index")
        values = {k: (fnum(a.get(k)), fnum(b.get(k))) for k in keys}
        if any(x is None or y is None or x <= 0 or y <= 0 for x, y in values.values()):
            continue
        alpha = (fnum(a["capital_share"]) + fnum(b["capital_share"])) / 2
        beta = (fnum(a["labour_share"]) + fnum(b["labour_share"])) / 2
        gamma = (fnum(a["land_share"]) + fnum(b["land_share"])) / 2
        growth = math.log(values[keys[0]][1] / values[keys[0]][0]) * 100
        capital = math.log(values[keys[1]][1] / values[keys[1]][0]) * 100
        labour = math.log(values[keys[2]][1] / values[keys[2]][0]) * 100
        land = math.log(values[keys[3]][1] / values[keys[3]][0]) * 100
        tfp = math.log(values[keys[4]][1] / values[keys[4]][0]) * 100
        out.append({"year": int(b["year"]), "gdp_growth_log_pct": growth,
            "capital_contribution_pp": alpha * capital, "labour_contribution_pp": beta * labour,
            "land_contribution_pp": gamma * land, "published_tfp_growth_pct": tfp,
            "accounting_gap_pp": growth - alpha * capital - beta * labour - gamma * land - tfp,
            "capital_share": alpha, "labour_share": beta, "land_share": gamma})
    return out

def quarterly_sna_bridge(history):
    """Link quarterly SNA growth to the 2025 annual historical index anchor.

    Quarterly QoQ seasonally-adjusted growth rates determine the path. The
    average of 2025 quarterly levels is normalized to the 2025 annual level.
    Levels are therefore growth-linked index equivalents, not SNA chain-volume
    levels converted into 1990 international dollars.
    """
    source = read_csv(ROOT / "data" / "processed" / "gdp_growth.csv")
    if not source:
        raise RuntimeError("Quarterly SNA growth series is empty")
    annual = next((r for r in history if int(r["year"]) == 2025), None)
    if annual is None:
        raise RuntimeError("Quarterly SNA bridge requires a 2025 annual anchor")
    relative = 1.0
    staged = []
    previous = None
    for row in source:
        quarter = row["quarter"]
        year = int(quarter[:4])
        q = int(quarter[-1])
        if previous is not None:
            py, pq = previous
            expected = (py + 1, 1) if pq == 4 else (py, pq + 1)
            if (year, q) != expected:
                raise RuntimeError(f"Quarterly SNA growth series has a gap before {quarter}")
        growth = fnum(row["gdp_qoq_sa_percent"])
        if growth is None or growth <= -100:
            raise RuntimeError(f"Invalid quarterly GDP growth in {quarter}")
        relative *= 1 + growth / 100
        staged.append({"quarter": quarter, "year": year, "quarter_number": q,
            "qoq_growth_pct": growth, "relative_level": relative})
        previous = (year, q)
    anchor_quarters = [r for r in staged if r["year"] == 2025]
    if len(anchor_quarters) != 4 or {r["quarter_number"] for r in anchor_quarters} != {1,2,3,4}:
        raise RuntimeError("Quarterly SNA bridge must contain all four quarters of 2025")
    anchor_level = float(annual["real_gdp_million_1990_intl_usd"])
    scale = anchor_level / (sum(r["relative_level"] for r in anchor_quarters) / 4)
    result = []
    for row in staged:
        result.append({"quarter": row["quarter"], "year": row["year"],
            "quarter_number": row["quarter_number"], "qoq_growth_pct": row["qoq_growth_pct"],
            "real_gdp_index_million_1990_intl_usd_equivalent": row["relative_level"] * scale,
            "data_class": "sna_quarterly_growth_linked",
            "source_id": "cabinet_office_sna_qoq_sa_growth"})
    return result

def growth_bridge_diagnostics(wdi_rows, jip2026_rows, jip2015_periods, quarterly_rows):
    """Compare overlapping GDP/value-added growth rates without level-splicing vintages."""
    wdi={int(r["year"]):float(r["gdp_constant_2015_usd"]) for r in wdi_rows}
    out=[]
    for row in jip2015_periods:
        start_text,end_text=row["period"].split("-")
        start=int(start_text); end=int(end_text)
        if len(end_text)==2:
            end=(start//100)*100+end
            if end<start: end+=100
        if start not in wdi or end not in wdi:
            continue
        annualized=((wdi[end]/wdi[start])**(1/(end-start))-1)*100
        reference=fnum(row["value_added_growth_pct"])
        out.append({"comparison":"JIP2015_period_vs_WDI","period":row["period"],
            "period_start":start,"period_end":end,"reference_growth_pct":reference,
            "wdi_growth_pct":annualized,"difference_pp":reference-annualized,
            "reference_source":"RIETI_JIP2015_macro_ex_housing_unclassified",
            "comparator_source":"World_Bank_total_economy_GDP"})
    for row in jip2026_rows:
        year=int(row["year"])
        reference=fnum(row.get("value_added_growth_pct"))
        if reference is None or year not in wdi or year-1 not in wdi:
            continue
        annualized=(wdi[year]/wdi[year-1]-1)*100
        out.append({"comparison":"JIP2026_annual_vs_WDI","period":str(year),
            "period_start":year-1,"period_end":year,"reference_growth_pct":reference,
            "wdi_growth_pct":annualized,"difference_pp":reference-annualized,
            "reference_source":"RIETI_JIP2026_macro_201_ex_housing_unclassified",
            "comparator_source":"World_Bank_total_economy_GDP"})
    by_year={}
    for row in quarterly_rows:
        by_year.setdefault(int(row["year"]),[]).append(float(row["real_gdp_index_million_1990_intl_usd_equivalent"]))
    annual_sna={year:sum(vals)/len(vals) for year,vals in by_year.items() if len(vals)==4}
    for year in sorted(annual_sna):
        if year<=min(annual_sna) or year not in wdi or year-1 not in wdi or year-1 not in annual_sna:
            continue
        sna_growth=(annual_sna[year]/annual_sna[year-1]-1)*100
        wdi_growth=(wdi[year]/wdi[year-1]-1)*100
        out.append({"comparison":"SNA_annual_vs_WDI","period":str(year),
            "period_start":year-1,"period_end":year,"reference_growth_pct":sna_growth,
            "wdi_growth_pct":wdi_growth,"difference_pp":sna_growth-wdi_growth,
            "reference_source":"Cabinet_Office_SNA_quarterly_growth_annual_average",
            "comparator_source":"World_Bank_total_economy_GDP"})
    return out

def forecast(population_base, horizon=30, base_year=2026, alpha=.35, depreciation=.05,
             investment_growth_pct=2.0, tfp_growth_pct=1.0,
             fertility_multiplier=None, net_migration_million=None,
             participation_hours_adjustment_pct=.2):
    """Five-year age-group/sex cohort-component scenario, interpolated to annual outputs.

    This is a transparent conditional projection, not the official IPSS projection.
    Fertility is age-specific; survival is sex/age-specific; migration is allocated
    by age and sex. The five-year cohort step avoids pretending 5-year bands are
    single-year ages.
    """
    import copy
    cohorts=copy.deepcopy(population_base.get("age_sex", []))
    if len(cohorts)<20:
        raise ValueError("Population base must contain all five-year age/sex cohorts")
    male=[float(x["male_million"]) for x in cohorts]
    female=[float(x["female_million"]) for x in cohorts]
    if any(x<0 for x in male+female) or sum(male+female)<=0:
        raise ValueError("Invalid age-sex population base")
    assumptions=population_base.get("assumptions",{})
    fertility=float(fertility_multiplier if fertility_multiplier is not None else assumptions.get("fertility_multiplier",1.0))
    migration=float(net_migration_million if net_migration_million is not None else assumptions.get("annual_net_migration_million",.30))
    if fertility<0 or abs(migration)>5: raise ValueError("Invalid fertility or migration assumption")
    # Approximate annual age-specific fertility rates, applied to female population.
    asfr=assumptions["age_specific_fertility_rates_per_woman_year"]
    # Survival and migration schedules are explicit, inspectable scenario parameters.
    surv_m=assumptions["male_five_year_survival"]
    surv_f=assumptions["female_five_year_survival"]
    mig_age=assumptions["net_migration_age_shares"]
    mig_sum=sum(mig_age)
    k=100.; inv=depreciation*k; tfp=100.
    def aggregates(m,f):
        total=sum(m)+sum(f)
        working=sum(m[3:13])+sum(f[3:13])
        children=sum(m[:3])+sum(f[:3])
        elderly=sum(m[13:])+sum(f[13:])
        return total,children,working,elderly
    base_total,base_child,base_work,base_old=aggregates(male,female)
    points=[(0,male[:],female[:])]
    years5=max(1,(int(horizon)+4)//5)
    for block in range(1,years5+1):
        births_per_year=sum(female[i]*asfr[i] for i in range(3,10))*fertility
        births5=births_per_year*5
        nm=[0.0]*len(male); nf=[0.0]*len(female)
        for i in range(len(male)):
            nm[i]+=male[i]*surv_m[i]
            nf[i]+=female[i]*surv_f[i]
        # Survivors age into the next five-year band; 100+ remains in the terminal band.
        aged_m=[0.0]*len(male); aged_f=[0.0]*len(female)
        aged_m[0]=births5*.512; aged_f[0]=births5*.488
        for i in range(1,len(male)):
            aged_m[i]=nm[i-1]; aged_f[i]=nf[i-1]
        aged_m[-1]+=nm[-1]; aged_f[-1]+=nf[-1]
        # Migration is split equally by sex and distributed over age groups.
        for i,w in enumerate(mig_age):
            aged_m[i]+=migration*5*w/mig_sum*.5
            aged_f[i]+=migration*5*w/mig_sum*.5
        male=[max(0,x) for x in aged_m]; female=[max(0,x) for x in aged_f]
        points.append((block*5,male[:],female[:]))
    # Annual interpolation of age-sex stocks between five-year cohort projections.
    annual_pop={}
    for yr in range(0,int(horizon)+1):
        lo=(yr//5); hi=min(lo+1,len(points)-1)
        t=(yr-lo*5)/5 if hi!=lo else 0
        if yr==int(horizon): hi=lo; t=0
        m=[points[lo][1][i]*(1-t)+points[hi][1][i]*t for i in range(len(male))]
        f=[points[lo][2][i]*(1-t)+points[hi][2][i]*t for i in range(len(female))]
        annual_pop[yr]=aggregates(m,f)
    rows=[{"year":base_year,"population_million":base_total,"children_million":base_child,
           "working_age_million":base_work,"elderly_million":base_old,
           "labour_input_index":100.,"capital_index":100.,"tfp_index":100.,
           "real_gdp_index_base_100":100.,"scenario":"conditional"}]
    labour_adj=math.exp(participation_hours_adjustment_pct/100)
    labour_base=base_work
    for year in range(1,int(horizon)+1):
        pop,children,working,elderly=annual_pop[year]
        labour_index=100*(working/labour_base)*(labour_adj**year)
        inv*=1+investment_growth_pct/100
        k=(1-depreciation)*k+inv
        tfp*=math.exp(tfp_growth_pct/100)
        y=100*(tfp/100)*(k/100)**alpha*(labour_index/100)**(1-alpha)
        rows.append({"year":base_year+year,"population_million":pop,"children_million":children,
            "working_age_million":working,"elderly_million":elderly,"labour_input_index":labour_index,
            "capital_index":k,"tfp_index":tfp,"real_gdp_index_base_100":y,"scenario":"conditional"})
    return rows[1:]

def run(horizon=20):
    benchmarks=read_csv(DATA/"gdp_per_capita_benchmarks.csv")
    history=interpolate_benchmarks(benchmarks,1721,2010)
    wdi_path=DATA/"gdp_wdi_link.csv"
    if not wdi_path.exists() or int(read_csv(wdi_path)[0]["year"])>1970:
        import refresh_wdi_data
        refresh_wdi_data.main()
    wdi=read_csv(wdi_path)
    appendix_path=DATA/"factor_panel_1885_1940.csv"
    if not appendix_path.exists():
        import refresh_ltes_appendix_table1
        refresh_ltes_appendix_table1.main()
    wdi_by_year={int(r["year"]):r for r in wdi}
    benchmark_by_year={int(r["year"]):r for r in benchmarks}
    # For 1971-2010, preserve the published historical benchmark levels while
    # distributing each inter-benchmark change using observed WDI annual growth.
    # GDP and population are separately constrained to both endpoint benchmarks.
    postwar_benchmarks=sorted(y for y in benchmark_by_year if 1970<=y<=2010)
    history_by_year={int(r["year"]):r for r in history}
    # Use published annual GDP-per-capita observations from Appendix Table 1
    # for 1885-1940, except at the benchmark years retained from Saito & Settsu.
    appendix_raw=read_csv(DATA/"ltes_appendix_table1_1874_1940.csv")
    for row in appendix_raw:
        year=int(row["year"])
        if not 1885<=year<=1940 or year in benchmark_by_year:
            continue
        gdp_pc=fnum(row["gdp_per_capita_1990_intl_usd"])
        population_thousand=fnum(row["population_thousand"])
        if gdp_pc is None or population_thousand is None or gdp_pc<=0 or population_thousand<=0:
            continue
        population=population_thousand/1000
        linked_gdp=gdp_pc*population
        history_by_year[year]={"year":year,"gdp_per_capita_1990_intl_usd":gdp_pc,
            "population_million":population,"real_gdp_million_1990_intl_usd":linked_gdp,
            "data_class":"appendix1_annual_estimate",
            "source_id":"fukao_makino_settsu_2019_appendix_table1"}
    for left_year,right_year in zip(postwar_benchmarks[:-1],postwar_benchmarks[1:]):
        if any(y not in wdi_by_year for y in range(left_year,right_year+1)):
            raise RuntimeError(f"WDI observations missing inside {left_year}-{right_year} benchmark interval")
        left=benchmark_by_year[left_year]; right=benchmark_by_year[right_year]
        g0=float(left["gdp_per_capita_1990_intl_usd"])*float(left["population_million"])
        g1=float(right["gdp_per_capita_1990_intl_usd"])*float(right["population_million"])
        p0=float(left["population_million"]); p1=float(right["population_million"])
        w0=float(wdi_by_year[left_year]["gdp_constant_2015_usd"])
        wp0=float(wdi_by_year[left_year]["population_million"])
        wdi_gdp_ratio=float(wdi_by_year[right_year]["gdp_constant_2015_usd"])/w0
        wdi_pop_ratio=float(wdi_by_year[right_year]["population_million"])/wp0
        periods=right_year-left_year
        gdp_scale=((g1/g0)/wdi_gdp_ratio)**(1/periods)
        pop_scale=((p1/p0)/wdi_pop_ratio)**(1/periods)
        cumulative_gdp=1.0; cumulative_pop=1.0
        for year in range(left_year+1,right_year):
            cumulative_gdp*=float(wdi_by_year[year]["gdp_constant_2015_usd"])/float(wdi_by_year[year-1]["gdp_constant_2015_usd"])
            cumulative_pop*=float(wdi_by_year[year]["population_million"])/float(wdi_by_year[year-1]["population_million"])
            linked_gdp=g0*cumulative_gdp*(gdp_scale**(year-left_year))
            population=p0*cumulative_pop*(pop_scale**(year-left_year))
            history_by_year[year]={"year":year,"gdp_per_capita_1990_intl_usd":linked_gdp/population,
                "population_million":population,"real_gdp_million_1990_intl_usd":linked_gdp,
                "data_class":"wdi_growth_benchmark_constrained",
                "source_id":"world_bank_wdi_growth_constrained_to_saito_settsu_2024_benchmarks"}
    history=[history_by_year[y] for y in sorted(history_by_year)]
    # Beyond the 2010 benchmark, chain WDI growth directly from the 2010 anchor.
    wdi_base=wdi_by_year[2010]
    gdp_base=history_by_year[2010]["real_gdp_million_1990_intl_usd"]
    for year in sorted(y for y in wdi_by_year if y>2010):
        r=wdi_by_year[year]
        linked_gdp=gdp_base*float(r["gdp_constant_2015_usd"])/float(wdi_base["gdp_constant_2015_usd"])
        population=float(history_by_year[2010]["population_million"])*float(r["population_million"])/float(wdi_base["population_million"])
        history.append({"year":year,"gdp_per_capita_1990_intl_usd":linked_gdp/population,
            "population_million":population,"real_gdp_million_1990_intl_usd":linked_gdp,
            "data_class":"wdi_growth_linked","source_id":"world_bank_wdi_ny_gdp_mktp_kd_sp_pop_totl"})
    appendix1=read_csv(appendix_path)
    appendix1_diagnostics=growth_accounting_appendix1(appendix1)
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
    quarterly=quarterly_sna_bridge(history)
    growth_bridge=growth_bridge_diagnostics(wdi,jip,jip2015_periods,quarterly)
    forecast_base_year=max(2026,history[-1]["year"])
    forecast_rows=forecast(popbase,horizon=horizon,base_year=forecast_base_year)
    return {"status":"ok","historical_period":[1721,history[-1]["year"]],
        "historical_method":"Published benchmarks are retained; 1885-1940 annual GDP-per-capita observations from Fukao et al. Appendix Table 1 replace interpolated values except at published benchmark years; log-linear interpolation is used for remaining pre-1971 gaps; 1971-2010 WDI growth is constrained to historical benchmark endpoints; post-2010 growth is linked directly to WDI; quarterly SNA growth is chained from the 2025 annual anchor.",
        "historical_unit":"million 1990 international dollars",
        "benchmark_count":len(benchmarks),"wdi_growth_linked_rows":sum(r["data_class"]=="wdi_growth_linked" for r in history),"annual_history_rows":len(history),
        "history":history,"quarterly_sna_bridge":quarterly,"growth_bridge_diagnostics":growth_bridge,"growth_bridge_diagnostic_rows":len(growth_bridge),"quarterly_sna_bridge_period":[quarterly[0]["quarter"],quarterly[-1]["quarter"]],"quarterly_sna_bridge_rows":len(quarterly),"quarterly_sna_anchor_year":2025,"quarterly_sna_anchor_annual_gdp_million_1990_intl_usd":next(r["real_gdp_million_1990_intl_usd"] for r in history if r["year"]==2025),"appendix1_factor_period":[int(appendix1[0]["year"]),int(appendix1[-1]["year"])],"appendix1_factor_diagnostics":appendix1_diagnostics,"appendix1_factor_diagnostic_rows":len(appendix1_diagnostics),"appendix1_annual_gdp":[{"year":int(r["year"]),"gdp_per_capita_1990_intl_usd":fnum(r["gdp_per_capita_1990_intl_usd"]),"population_thousand":fnum(r["population_thousand"]),"source_id":r["source_id"]} for r in appendix1],"factor_period":[1937,1970],
        "factor_diagnostics":diagnostics,"factor_diagnostic_rows":len(diagnostics),
        "jip_factor_period":[int(jip[0]["year"]),int(jip[-1]["year"])],"jip_factor_diagnostics":jip_diagnostics,"jip_factor_diagnostic_rows":len(jip_diagnostics),
        "jip2015_factor_period":[int(jip2015_indices[0]["year"]),int(jip2015_indices[-1]["year"])],"jip2015_factor_indices":jip2015_index_rows,"jip2015_factor_index_rows":len(jip2015_index_rows),"jip2015_growth_accounting_periods":jip2015_period_rows,"jip2015_growth_accounting_period_rows":len(jip2015_period_rows),
        "jip_latest_partial":{"year":int(jip[-1]["year"]),"real_value_added_million_yen_2015":fnum(jip[-1]["real_value_added_million_yen_2015"]),"labour_input_index_2015_1":fnum(jip[-1]["labour_input_index_2015_1"]),"capital_input_available":bool(jip[-1].get("capital_input_index_2015_1")),"tfp_growth_available":bool(jip[-1].get("tfp_growth_pct"))},
        "forecast_base_year":forecast_base_year,"forecast_population_base_million":sum(x["male_million"]+x["female_million"] for x in popbase["age_sex"]),"forecast":forecast_rows,
        "forecast_assumptions":{"capital_share":.35,"depreciation":.05,
            "investment_growth_pct":2.0,"tfp_growth_pct":1.0,
            "fertility_multiplier":1.0,"net_migration_million":.30,
            "participation_hours_adjustment_pct":.2,"labour_growth_pct":-.2,"initial_capital_index":100,
            "initial_tfp_index":100,"initial_labour_index":100,
            "population_base_source":popbase["source"]},
        "limitations":["Annual values between historical benchmarks are interpolations, not observed annual GDP.",
            "Historical GDP benchmarks use 1990 international dollars. Post-2010 levels are linked by World Bank real GDP growth rates, not independently observed in 1990 international dollars.",
            "The 1937-1970 factor panel is a separate published 1970-price yen dataset.",
            "The 2026 onward path is a conditional five-year age/sex cohort-component scenario, not an official IPSS forecast.",
            "The latest Cabinet Office SNA quarterly and fiscal-year observations are displayed separately from the historical 1990 international-dollar reconstruction; they are not mechanically spliced into that incompatible price basis."]}

def write_outputs(result):
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"long_run_model.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (OUT/"long_run_annual.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(result["history"][0].keys()))
        w.writeheader(); w.writerows(result["history"])
    with (OUT/"growth_bridge_diagnostics.csv").open("w",encoding="utf-8",newline="") as f:
        rows=result["growth_bridge_diagnostics"]
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    with (OUT/"quarterly_sna_bridge.csv").open("w",encoding="utf-8",newline="") as f:
        rows=result["quarterly_sna_bridge"]
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    with (OUT/"growth_accounting_1885_1940.csv").open("w",encoding="utf-8",newline="") as f:
        rows=result["appendix1_factor_diagnostics"]
        if rows:
            w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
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
