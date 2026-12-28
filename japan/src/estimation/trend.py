"""HP-filter trend and AR(1) output-gap model."""
from __future__ import annotations
import csv, math
from pathlib import Path
import numpy as np

def hp_filter(log_gdp, smoothing=1600.0):
    y=np.asarray(log_gdp,dtype=float); n=len(y)
    if n<8 or smoothing<=0: raise ValueError("Need >=8 observations and positive smoothing")
    d=np.zeros((n-2,n))
    for i in range(n-2): d[i,i:i+3]=(1.,-2.,1.)
    return np.linalg.solve(np.eye(n)+smoothing*d.T@d,y)

def estimate_ar1(gap):
    x,y=gap[:-1],gap[1:]; den=float(x@x)
    rho=float(x@y/den) if den>1e-12 else 0.
    rho=min(.98,max(-.2,rho)); err=y-rho*x
    return rho,float(np.std(err,ddof=1)) if len(err)>2 else 0.

def run(csv_path,horizon=8,smoothing=1600.,productivity_shift_annual=0.,persistence=None):
    rows=list(csv.DictReader(Path(csv_path).open(encoding="utf-8-sig")))
    rates=[(r["quarter"],float(r["gdp_qoq_sa_percent"])) for r in rows]
    level=100.; levels=[]
    for _,rate in rates: level*=1+rate/100.; levels.append(level)
    log_y=np.log(levels); trend=hp_filter(log_y,smoothing); gap=log_y-trend
    rho0,sigma=estimate_ar1(gap); rho=rho0 if persistence is None else persistence
    trend_q=float(np.mean(np.diff(trend)[-12:]))+productivity_shift_annual/400.
    hist=[{"quarter":q,"gdp_index":v,"trend_index":math.exp(t),"output_gap_percent":(math.exp(g)-1)*100}
          for (q,_),v,t,g in zip(rates,levels,trend,gap)]
    f=[]; ly,lt,lg=log_y[-1],trend[-1],gap[-1]
    for step in range(1,horizon+1):
        lt+=trend_q; lg*=rho; ly=lt+lg
        f.append({"step":step,"gdp_index":math.exp(ly),"potential_index":math.exp(lt),
          "output_gap_percent":(math.exp(lg)-1)*100,"qoq_growth_percent":(math.exp(ly-(log_y[-1] if step==1 else prev))-1)*100,
          "lower_95":math.exp(ly-1.96*sigma*math.sqrt(step)),"upper_95":math.exp(ly+1.96*sigma*math.sqrt(step))})
        prev=ly
    return {"history":hist,"forecast":f,"rho_estimated":rho0,"innovation_sigma":sigma,
            "trend_growth_annual_percent":trend_q*400}
