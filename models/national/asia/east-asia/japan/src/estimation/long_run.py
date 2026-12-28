"""Long-run supply-side GDP model with explicit missing-data handling."""
from __future__ import annotations
import csv, json, math
from pathlib import Path

def num(v):
    return None if v is None or v == "" else float(v)

def load_panel(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        rows=list(csv.DictReader(f))
    out=[]
    for r in rows:
        d={k:num(r.get(k)) for k in ("population_thousand","employed_thousand",
            "real_gdp_million_yen_1934_36","capital_stock_million_yen_1934_36",
            "gross_fixed_capital_formation_million_yen_1934_36","capital_share",
            "labour_share","land_share","tfp_index")}
        d.update(year=int(r["year"]),source_id=r.get("source_id",""),
                 quality_flag=r.get("quality_flag",""))
        out.append(d)
    return sorted(out,key=lambda x:x["year"])

def estimate_tfp(r, alpha_default=.35):
    y,l,k=(r.get("real_gdp_million_yen_1934_36"),r.get("employed_thousand"),
           r.get("capital_stock_million_yen_1934_36"))
    a=r.get("capital_share") or alpha_default
    if any(v is None or v<=0 for v in (y,l,k)) or not 0<a<1:
        return None
    return math.exp(math.log(y)-a*math.log(k)-(1-a)*math.log(l))

def pct_log(a,b):
    if a is None or b is None or a<=0 or b<=0: return None
    return math.log(b/a)*100

def run(panel_path,horizon=10,alpha_default=.35,depreciation=.05,
        investment_growth_pct=2.,labour_participation=.62,tfp_growth_override=None):
    rows=load_panel(panel_path)
    hist=[]
    for r in rows:
        alpha=r["capital_share"] or alpha_default
        hist.append({**r,"tfp_reconstructed":estimate_tfp(r,alpha),
          "labour_productivity":(r["real_gdp_million_yen_1934_36"]/r["employed_thousand"]
             if r["real_gdp_million_yen_1934_36"] and r["employed_thousand"] else None)})
    valid=[r for r in hist if r["tfp_reconstructed"] is not None]
    if len(valid)<2:
        return {"status":"insufficient_factor_history","usable_factor_rows":len(valid),
          "required":"At least two annual observations with real GDP, employment, capital stock and capital share.",
          "history":hist,"forecast":[]}
    rates=[pct_log(a["tfp_reconstructed"],b["tfp_reconstructed"]) for a,b in zip(valid[:-1],valid[1:])]
    rates=[x for x in rates if x is not None]
    tfpg=(sum(rates[-10:])/len(rates[-10:])) if rates else 0.
    if tfp_growth_override is not None: tfpg=float(tfp_growth_override)
    pg=pct_log(valid[-2]["population_thousand"],valid[-1]["population_thousand"]) or 0.
    last=valid[-1]; pop=last["population_thousand"]; emp=last["employed_thousand"]
    cap=last["capital_stock_million_yen_1934_36"]; tfp=last["tfp_reconstructed"]
    inv=last["gross_fixed_capital_formation_million_yen_1934_36"]
    if inv is None: inv=depreciation*cap
    alpha=last["capital_share"] or alpha_default; forecast=[]
    for i in range(1,int(horizon)+1):
        pop*=math.exp(pg/100); emp=pop*labour_participation
        inv=max(0.,inv*(1+investment_growth_pct/100))
        cap=(1-depreciation)*cap+inv
        tfp*=math.exp(tfpg/100)
        y=tfp*(cap**alpha)*(emp**(1-alpha))
        forecast.append({"year":last["year"]+i,"population_thousand":pop,
          "employment_thousand":emp,"capital_stock_million_yen_1934_36":cap,
          "investment_million_yen_1934_36":inv,"tfp_index":tfp,
          "real_gdp_million_yen_1934_36":y,"real_gdp_per_capita":y/pop,
          "scenario":"conditional"})
    return {"status":"ok","last_observation_year":last["year"],"capital_share":alpha,
      "assumptions":{"depreciation":depreciation,"investment_growth_percent":investment_growth_pct,
      "labour_participation":labour_participation,"tfp_growth_percent":tfpg,
      "population_growth_percent":pg},"history":hist,"forecast":forecast}

def write_result(result,path):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
