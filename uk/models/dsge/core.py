"""Deterministic annual UK DSGE/RBC transition-path core (standard library only)."""
def clamp(x,lo,hi): return max(lo,min(hi,x))
def simulate(cal,sc,years=40):
    if years<1 or years>500: raise ValueError("years must be 1..500")
    pr,hh,fi,mo,ex=(cal[k] for k in ("production","households","fiscal","monetary","external"))
    a,nu=pr["capital_share"],pr["energy_share"]; b=1-a-nu
    if min(a,nu,b)<=0: raise ValueError("Invalid production shares")
    y=cal["normalization"]["real_gdp_index"]; pop=cal["normalization"]["population_index"]
    k=y*pr.get("capital_output_ratio",a/(1/hh["discount_factor"]-1+pr["depreciation"])) if pr.get("capital_output_ratio") else y*a/(1/hh["discount_factor"]-1+pr["depreciation"]); energy=.2*y
    debt=y*fi["debt_to_gdp"]; rate=mo["policy_rate"]; inflation=mo["inflation_target"]
    tfp_index=pr["tfp"]; eff=pr["energy_efficiency"]
    hours_index=hh.get("hours_per_worker",37.5)/37.5
    labour_trend=pop*hh["participation"]*hours_index; base_wage=b*y/labour_trend
    # Normalize the initial production function to the 2025 real-GDP index anchor.
    tfp_scale=y/(tfp_index*k**a*labour_trend**b*(energy*eff)**nu)
    out=[]
    for t in range(years+1):
        if t:
            pop*=1+sc["population_growth"]
            labour_trend*=1+sc["population_growth"]+sc["labour_growth"]
            tfp_index*=1+sc["tfp_growth"]; eff*=1+sc["energy_efficiency_growth"]
            energy=max(1,energy*(1+sc["energy_efficiency_growth"]*.25))
        wage0=max(.05,b*y/max(1,labour_trend))
        # Wage response is measured against the initial wage, not compounded each year.
        labour=max(1,labour_trend*clamp((wage0/base_wage)**hh["labour_elasticity"],.85,1.15))
        yprod=max(1,tfp_scale*tfp_index*k**a*labour**b*(energy*eff)**nu)
        gshare=clamp(fi["government_share"]+sc["government_shock"],.05,.4)
        g=yprod*gshare
        nx=y*(ex["net_exports_share"]+sc["trade_shock"]*(1+ex["trade_elasticity"]))
        inv=max(0,pr.get("gross_investment_share",.18)*yprod+sc["investment_shock"]*yprod)
        c=max(0,yprod-inv-g-nx)
        gap=yprod/max(1,y)-1
        inflation=clamp(mo["inflation_target"]+.12*gap,-.02,.15)
        target=max(0,mo["policy_rate"]+sc["policy_rate_shock"]+mo["taylor_inflation"]*(inflation-mo["inflation_target"])+mo["taylor_output"]*gap)
        rate=mo["smoothing"]*rate+(1-mo["smoothing"])*target
        taxes=fi["tax_rate"]*yprod; interest=rate*debt; deficit=g+interest-taxes
        debt=max(0,debt+deficit); kn=max(1,(1-pr["depreciation"])*k+inv)
        sectors={name:yprod*share for name,share in cal["sectors"].items()}
        residual=yprod-c-inv-g-nx
        out.append({"year":cal["base_year"]+t,"gdp_index":round(yprod,6),"consumption":round(c,6),"investment":round(inv,6),"investment_share":round(inv/max(yprod,1e-12),8),"government":round(g,6),"net_exports":round(nx,6),"capital":round(k,6),"labour":round(labour,6),"population_index":round(pop,6),"tfp":round(tfp_index,6),"energy_efficiency":round(eff,6),"wage_index":round(b*yprod/labour,6),"inflation":round(inflation,6),"policy_rate":round(rate,6),"debt_to_gdp":round(debt/yprod,6),"fiscal_balance":round(-deficit,6),"sectoral_output":{z:round(v,6) for z,v in sectors.items()},"resource_residual":round(residual,10)})
        y,k=yprod,kn
    return out
