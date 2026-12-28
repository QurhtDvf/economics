#!/usr/bin/env python3
"""Integrated colonial population, labor, and GDP reconstruction, 1650-1774."""
from __future__ import annotations
import csv, math
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
REGIONS = {
 "New England": {"colonies":{"Maine","New Hampshire","Plymouth","Massachusetts","Rhode Island","Connecticut"},"ens0":.005,"age0":.52,"sector0":(.78,.12,.10),"age1774":.46},
 "Middle Colonies": {"colonies":{"New York","New Jersey","Pennsylvania","Delaware"},"ens0":.005,"age0":.52,"sector0":(.75,.14,.11),"age1774":.50},
 "South Atlantic": {"colonies":{"Maryland","Virginia","North Carolina","South Carolina","Georgia"},"ens0":.02,"age0":.52,"sector0":(.86,.075,.065),"age1774":.52},
}
def read(name):
 with (DATA/name).open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
def write(name, rows):
 with (DATA/name).open("w",encoding="utf-8",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def interpolate(points, year, logarithmic=False):
 points=sorted(points)
 if not points or year<points[0][0] or year>points[-1][0]: return None
 for i,(y,v) in enumerate(points):
  if y==year:return v
  if i and year<y:
   y0,v0=points[i-1]; weight=(year-y0)/(y-y0)
   if logarithmic and v0>0 and v>0:return math.exp(math.log(v0)+(math.log(v)-math.log(v0))*weight)
   return v0+(v-v0)*weight
 return points[-1][1]
def trend_value(points, year):
 points=sorted((int(y),float(v)) for y,v in points if v is not None and float(v)>0)
 if not points:return None
 if len(points)==1:return points[0][1]
 if year<points[0][0]:
  (y0,v0),(y1,v1)=points[0],points[1]
  rate=math.log(v1/v0)/(y1-y0) if v0>0 and v1>0 else 0
  return max(0,v0*math.exp(rate*(year-y0)))
 if year>points[-1][0]:
  (y0,v0),(y1,v1)=points[-2],points[-1]
  rate=math.log(v1/v0)/(y1-y0) if v0>0 and v1>0 else 0
  return max(0,v1*math.exp(rate*(year-y1)))
 return interpolate(points,year,True)
def region_of(colony):
 for region, spec in REGIONS.items():
  if colony in spec["colonies"]: return region
 return None
def main():
 colony_rows=read("colonial_population_by_colony.csv")
 race_rows=read("colonial_population_by_race.csv")
 labor_anchor=read("colonial_labor_income_1774.csv")
 occupation_rows=read("colonial_occupation_mix_1774.csv")
 evidence_rows=read("colonial_colony_legal_status_evidence.csv")
 colony_population_observations=read("colonial_colony_population_observations.csv")
 age_rows=read("colonial_age_structure.csv")
 trade_flow_rows=read("colonial_new_york_slave_trade_flows.csv")
 ny_trade_by_year={int(r["year"]):r for r in trade_flow_rows}
 sex_rows=read("colonial_age_sex_observations.csv")
 # Annual colony population and race panel. Race is only filled within actual benchmark coverage.
 colony_out=[]
 for colony in sorted({r["colony_or_historical_unit"] for r in colony_rows if region_of(r["colony_or_historical_unit"])}):
  point_map={int(r["year"]):int(r["population_estimate_persons"]) for r in colony_rows if r["colony_or_historical_unit"]==colony and r["population_estimate_persons"].strip() and int(r["year"])<=1770}
  for obs in colony_population_observations:
   if obs["colony"]==colony and int(obs["year"])<=1770: point_map[int(obs["year"])]=int(obs["population_persons"])
  points=sorted(point_map.items())
  race_points=[(int(r["year"]),int(r["black_population_persons"])/int(r["total_population_persons"])) for r in race_rows if r["colony"]==colony]
  for year in range(1650,1771):
   pop=interpolate(points,year,True)
   if pop is None: continue
   share=interpolate(race_points,year) if 1680<=year<=1770 else None
   colony_out.append({"year":year,"colony_or_historical_unit":colony,"region":region_of(colony),"population_persons":round(pop),
    "black_population_persons_if_supported":round(pop*share) if share is not None else "",
    "black_share_pct_if_supported":round(share*100,4) if share is not None else "",
    "population_data_class":next((r["data_class"] for r in colony_population_observations if int(r["year"])==year and r["colony"]==colony),"historical_decennial_colony_estimate" if any(y==year for y,_ in [(int(r["year"]),int(r["population_estimate_persons"])) for r in colony_rows if r["colony_or_historical_unit"]==colony and r["population_estimate_persons"].strip()]) else "annual_log_interpolation"),
    "race_data_class":"published_or_interpolated_race_benchmark" if share is not None else "not_available_outside_race_benchmark",
    "method_note":"No legal status inferred from race. Historical colony mergers follow HSUS Z 1-19."})
 write("colonial_annual_population_by_colony.csv",colony_out)
 # Region population and race shares.
 pop_points={}; race_points={}
 for region,spec in REGIONS.items():
  by_year={}
  for r in colony_rows:
   if r["colony_or_historical_unit"] in spec["colonies"] and int(r["year"])<=1770 and r["population_estimate_persons"].strip():
    by_year[int(r["year"])]=by_year.get(int(r["year"]),0)+int(r["population_estimate_persons"])
  for obs in colony_population_observations:
   if obs["colony"] in spec["colonies"] and int(obs["year"]) in by_year:
    original=next((r for r in colony_rows if r["colony_or_historical_unit"]==obs["colony"] and int(r["year"])==int(obs["year"]) and r["population_estimate_persons"].strip()),None)
    if original: by_year[int(obs["year"])]+=int(obs["population_persons"])-int(original["population_estimate_persons"])
  anchor=next(x for x in labor_anchor if x["region"]==region)
  by_year[1774]=int(anchor["population_total_persons"])
  pop_points[region]=list(by_year.items())
  race_points[region]=[]
  for year in (1680,1720,1740,1750,1770):
   rows=[r for r in race_rows if int(r["year"])==year and r["colony"] in spec["colonies"]]
   if rows:
    race_points[region].append((year,sum(int(x["black_population_persons"]) for x in rows)/sum(int(x["total_population_persons"]) for x in rows)))
 colony_pop_points={}
 for colony in sorted({r["colony_or_historical_unit"] for r in colony_rows if region_of(r["colony_or_historical_unit"])}):
  point_map={int(r["year"]):int(r["population_estimate_persons"]) for r in colony_rows if r["colony_or_historical_unit"]==colony and r["population_estimate_persons"].strip() and int(r["year"])<=1770}
  for obs in colony_population_observations:
   if obs["colony"]==colony: point_map[int(obs["year"])]=int(obs["population_persons"])
  colony_pop_points[colony]=sorted(point_map.items())
 pop1774_by_colony={}
 for region,spec in REGIONS.items():
  anchor=next(x for x in labor_anchor if x["region"]==region)
  members=[c for c in colony_pop_points if c in spec["colonies"] and interpolate(colony_pop_points[c],1770,True) is not None]
  weights={c:interpolate(colony_pop_points[c],1770,True) for c in members}
  total=sum(weights.values())
  for c,w in weights.items():
   pop1774_by_colony[c]=int(int(anchor["population_total_persons"])*w/total) if total else 0
 # Legal-status evidence and race-only population weights are kept separate.
 legal_status_anchors={}
 adult_enslaved_lower_bounds={}
 for r in evidence_rows:
  if r["geography"]!="colony" or not r["count_estimate_persons"].strip():
   continue
  if r["count_type"]=="enslaved_population":
   legal_status_anchors.setdefault(r["colony"],[]).append((int(r["year"]),int(r["count_estimate_persons"]),r["estimate_type"],r["source_id"]))
  elif r["count_type"]=="enslaved_adults_16_plus":
   adult_enslaved_lower_bounds.setdefault(r["colony"],[]).append((int(r["year"]),int(r["count_estimate_persons"]),r["estimate_type"],r["source_id"]))
 black_points_by_colony={}
 for colony in colony_pop_points:
  black_points_by_colony[colony]=sorted((int(r["year"]),int(r["black_population_persons"])) for r in race_rows if r["colony"]==colony and r["black_population_persons"].strip() and int(r["black_population_persons"])>0)
 colony_legal_out=[]; colony_status_index={}
 # Allocate each 1774 regional enslaved-population benchmark across colonies by their estimated Black population.
 black1774_by_colony={}; enslaved1774_by_colony={}; regional_black1774={}; regional_status_ratio={}
 for region,spec in REGIONS.items():
  anchor=next(x for x in labor_anchor if x["region"]==region)
  members=[c for c in colony_pop_points if c in spec["colonies"] and black_points_by_colony.get(c)]
  black_weights={}
  for c in members:
   bp=trend_value(black_points_by_colony[c],1774)
   cp=pop1774_by_colony.get(c)
   if c=="Georgia" and cp is not None: bp=cp*.45
   if bp is not None and cp is not None: black_weights[c]=min(bp,cp)
  total_black=sum(black_weights.values())
  enslaved_anchor=int(anchor["enslaved_population_persons"])
  ratio=min(1.0,enslaved_anchor/total_black) if total_black>0 else 0.0
  regional_black1774[region]=round(total_black)
  regional_status_ratio[region]=ratio
  allocated=0
  ordered=list(black_weights)
  for i,c in enumerate(ordered):
   count=enslaved_anchor-allocated if i==len(ordered)-1 else round(enslaved_anchor*black_weights[c]/total_black)
   allocated+=count
   black1774_by_colony[c]=black_weights[c]
   enslaved1774_by_colony[c]=count
 # Direct colony observations override a conflicting regional allocation.
 direct_1774={}
 for colony,anchors in legal_status_anchors.items():
  direct=[a for a in anchors if a[0]==1774 and a[2] in ("direct_colonial_census","direct_colonial_census_transcription","direct_colonial_census_interpreted_as_enslaved")]
  if direct:
   direct_1774[colony]=direct[-1]
   enslaved1774_by_colony[colony]=direct[-1][1]
 # The Massachusetts 1754 return counts only enslaved adults aged 16+ and is incomplete.
 # Treat it as a conservative lower bound, not as a complete population total.
 adult_floor_1754={}
 for colony,anchors in adult_enslaved_lower_bounds.items():
  eligible=[a for a in anchors if a[0]==1754]
  if eligible:
   adult_floor_1754[colony]=eligible[-1]
   if colony in enslaved1774_by_colony:
    enslaved1774_by_colony[colony]=max(enslaved1774_by_colony[colony],eligible[-1][1])
 colony_status_ratio_1774={
  c:(enslaved1774_by_colony[c]/black1774_by_colony[c])
  for c in enslaved1774_by_colony if black1774_by_colony.get(c,0)>0
 }
 # Build annual colony status estimates. Direct colony census counts supersede regional allocations;
 # adult-only returns are carried as explicit minimum bounds, not mislabeled as complete censuses.
 for colony,points in colony_pop_points.items():
  region=region_of(colony)
  if not region: continue
  legal_anchors=sorted(legal_status_anchors.get(colony,[]),key=lambda x:x[0])
  black_points=black_points_by_colony.get(colony,[])
  for year in range(1650,1775):
   if year<=1770: cpop=interpolate(points,year,True)
   else:
    p1770=interpolate(points,1770,True); p1774=pop1774_by_colony.get(colony)
    cpop=(p1770+(p1774-p1770)*(year-1770)/4) if p1770 is not None and p1774 is not None else None
   if cpop is None or cpop<=0: continue
   blackpop=trend_value(black_points,year)
   if colony=="Georgia" and year>=1770: blackpop=cpop*.45
   if blackpop is not None and colony!="Maryland": blackpop=min(blackpop,cpop)
   if colony in direct_1774 and colony!="Maryland":
    direct_year,direct_count,direct_kind,direct_source=direct_1774[colony]
    direct_black=black1774_by_colony.get(colony,0)
    if year==direct_year:
     ens_base=float(direct_count); status_class="colony_census_interpreted_as_enslaved"
    elif blackpop is not None and direct_black>0:
     ens_base=blackpop*direct_count/direct_black
     status_class="colony_specific_black_population_backcast_from_direct_census"
    else:
     ens_base=float(direct_count); status_class="direct_census_anchor_carried_without_backcast"
    source_ids=direct_source+";"+ ";".join(sorted({r["black_source_id"] for r in race_rows if r["colony"]==colony and r["black_source_id"]}))
   elif colony=="Maryland" and legal_anchors:
    md_points=[(y,n) for y,n,kind,sid in legal_anchors]
    md_points.append((1774,enslaved1774_by_colony.get(colony,0)))
    md_points=sorted({y:n for y,n in md_points}.items())
    if year in (1704,1755):
     ens_base=float(next(n for y,n in md_points if y==year))
     status_class="published_colonial_census_anchor" if year==1704 else "direct_colonial_census"
    elif year<md_points[0][0]:
     ens_base=trend_value(md_points[:2],year); status_class="Maryland_colony_status_backcast_from_census_anchors"
    else:
     ens_base=interpolate(md_points,year,True)
     status_class="Maryland_status_interpolated_to_1774_regional_anchor" if year>1755 else "Maryland_status_interpolated_between_census_anchors"
    source_ids="NPS_MARYLAND_CENSUS_1700_1712;HSUS_Z24_132;LINDERT_WILLIAMSON_2014_TABLE1"
   elif blackpop is not None and colony in enslaved1774_by_colony:
    ratio=regional_status_ratio[region]
    ens_base=enslaved1774_by_colony[colony] if year==1774 else blackpop*ratio
    status_class="1774_regional_status_anchor_allocated_by_black_population" if year==1774 else "black_population_weighted_allocation_to_1774_regional_status_anchor"
    source_ids=";".join(sorted({r["black_source_id"] for r in race_rows if r["colony"]==colony and r["black_source_id"]}))+";LINDERT_WILLIAMSON_2014_TABLE1"
   else:
    ens_base=0.0; status_class="no_colony_black_population_anchor"
    source_ids=""
   adult_floor=adult_floor_1754.get(colony)
   adult_floor_applied=bool(adult_floor and year>=adult_floor[0])
   if adult_floor_applied and colony!="Maryland":
    ens_base=max(float(ens_base or 0),float(adult_floor[1]))
    status_class="direct_adult_enslaved_lower_bound_carried_forward"
    source_ids=(source_ids+";" if source_ids else "")+adult_floor[3]
   ens_base=max(0,min(cpop*.95,ens_base or 0))
   for scenario,mult in (("low",.85),("base",1.0),("high",1.15)):
    if year==1774 and colony in direct_1774: mult=1.0
    elif adult_floor_applied: mult=1.0 if scenario in ("low","base") else 1.15
    elif year==1774: mult=1.0
    ens=round(min(cpop*.95,ens_base*mult)); totalpop=round(cpop)
    row={"year":year,"colony":colony,"region":region,"scenario":scenario,"population_persons":totalpop,
     "enslaved_population_persons_model":ens,"nonenslaved_population_persons_model":totalpop-ens,
     "enslaved_share_model":round(ens/totalpop,6),"status_data_class":status_class,
     "status_anchor_source_ids":source_ids,
     "direct_colony_status_observation":"true" if status_class=="direct_colonial_census" else "false",
     "colony_census_population_anchor":"true" if colony in direct_1774 and year==1774 else "false",
     "observed_enslaved_adults_16_plus_lower_bound":adult_floor[1] if adult_floor_applied else "",
     "black_population_persons_weight":round(blackpop) if blackpop is not None else "",
     "regional_enslaved_to_black_ratio_1774":round(colony_status_ratio_1774.get(colony,regional_status_ratio.get(region,0)),6),
     "method_note":("No colony Black-population series is available for this historical unit. Zero is a calculation placeholder, not evidence that no enslaved people lived there." if status_class=="no_colony_black_population_anchor" else "Massachusetts 1754 preserved returns from 119 towns report 2,720 enslaved persons aged 16+. The model carries 2,720 as an incomplete adult lower bound under an explicit no-decline floor assumption. Bowditch offers an alternative 2,570 adult count and derives 3,623 total using the 1654 age structure; an 1890 history reports 4,489 for 1754, conflicting with the preserved returns and also matching Bowditch's 1654 total. These alternatives are retained as source conflicts, not silently reconciled." if status_class=="direct_adult_enslaved_lower_bound_carried_forward" else "CT Mirror interprets the 1774 Connecticut census as 5,098 enslaved people; HSUS Series Z 24-62 records 5,101 in the Negro race category. The three-person difference is retained; the census is not a full legal-status cross-tab. Earlier years are backcast using Connecticut's own Black-population trajectory." if colony in direct_1774 else "Maryland uses the 1704 published census reconstruction and 1755 direct legal-status cross-tab, then interpolates to its 1774 regional allocation." if colony=="Maryland" else "Black population is a race-only weighting proxy, not legal status. Where no colony-specific legal-status count is available, estimates allocate the regional benchmark by colony Black-population weights. These remain proxy estimates, not direct legal-status counts.")}
    colony_legal_out.append(row); colony_status_index[(year,colony,scenario)]=row
 # Reconcile colony population allocations to regional totals. Preserve Maryland's direct 1755 census denominator.
 for region,spec in REGIONS.items():
  for year in range(1650,1775):
   members=[c for c in colony_pop_points if c in spec["colonies"] and (year,c,"base") in colony_status_index]
   regional_pop=interpolate(pop_points[region],year,True)
   if not members or not regional_pop: continue
   maryland_pop_anchors={1700:34172,1704:36128,1710:43683,1712:45784,1755:153505}
   direct_md=(year in maryland_pop_anchors and region=="South Atlantic" and "Maryland" in members)
   fixed_md=maryland_pop_anchors.get(year,0) if direct_md else 0
   other=[c for c in members if not (direct_md and c=="Maryland")]
   raw_other=sum(colony_status_index[(year,c,"base")]["population_persons"] for c in other)
   target_other=max(0,round(regional_pop)-fixed_md)
   for scenario in ("low","base","high"):
    allocated_other=0
    for c in members:
     old=colony_status_index[(year,c,scenario)]
     if direct_md and c=="Maryland": new_pop=fixed_md
     elif raw_other>0:
      if c==other[-1]: new_pop=target_other-allocated_other
      else:
       new_pop=round(target_other*old["population_persons"]/raw_other)
       allocated_other+=new_pop
     else: new_pop=old["population_persons"]
     old["population_persons"]=new_pop
     old["enslaved_population_persons_model"]=min(new_pop,old["enslaved_population_persons_model"])
     old["nonenslaved_population_persons_model"]=new_pop-old["enslaved_population_persons_model"]
     old["enslaved_share_model"]=round(old["enslaved_population_persons_model"]/new_pop,6) if new_pop else 0
 colony_population_reconciled=[]
 for r in colony_legal_out:
  if r["scenario"]=="base":
   obs=next((x for x in colony_population_observations if x["colony"]==r["colony"] and int(x["year"])==r["year"]),None)
   source_points=[int(x["year"]) for x in colony_rows if x["colony_or_historical_unit"]==r["colony"] and x["population_estimate_persons"].strip()]
   colony_population_reconciled.append({"year":r["year"],"colony_or_historical_unit":r["colony"],"region":r["region"],
    "population_persons":r["population_persons"],
    "black_population_persons_if_supported":r["black_population_persons_weight"],
    "black_share_pct_if_supported":round(int(r["black_population_persons_weight"])/int(r["population_persons"])*100,4) if r["black_population_persons_weight"]!="" and int(r["population_persons"])>0 else "",
    "population_data_class":obs["data_class"] if obs else "historical_decennial_colony_estimate" if r["year"] in source_points else "regional_reconciled_annual_estimate",
    "population_source_id":"LINDERT_WILLIAMSON_2014_TABLE1;HSUS_Z1_19" if r["year"]==1774 else obs["source_id"] if obs else "HSUS_Z1_19",
    "race_data_class":"published_or_interpolated_race_only_weight" if r["black_population_persons_weight"]!="" else "not_available",
    "method_note":"Colony allocation reconciled to regional annual population totals; Maryland census population anchors are preserved. Black population is race-only and must not be read as enslaved population."})
 for row in colony_population_reconciled:
  flow=ny_trade_by_year.get(row["year"]) if row["colony_or_historical_unit"]=="New York" else None
  row["enslaved_persons_imported_port_flow_observed"]=flow["enslaved_persons_imported_total"] if flow else ""
  row["enslaved_persons_exported_port_flow_observed"]=flow["enslaved_persons_exported_from_new_york"] if flow else ""
  row["port_flow_data_class"]="published_aggregate_not_original_manifest" if flow else "not_available"
  row["port_flow_source_id"]=flow["source_id"] if flow else ""
 write("colonial_annual_population_by_colony.csv",colony_population_reconciled)
 write("colonial_colony_legal_status_reconstruction.csv",colony_legal_out)
 legal_reconciliation=[]
 for region,spec in REGIONS.items():
  anchor=next(x for x in labor_anchor if x["region"]==region)
  model_ens=sum(r["enslaved_population_persons_model"] for r in colony_legal_out if r["year"]==1774 and r["region"]==region and r["scenario"]=="base")
  lw_residual=int(anchor["enslaved_population_persons"])
  black_total=regional_black1774.get(region,0); status_ratio=model_ens/black_total if black_total else 0
  conflict=model_ens!=lw_residual
  reconciliation_note=("The Lindert-Williamson regional figure is retained as a comparison benchmark, not imposed over direct colony evidence. Connecticut's 1774 census count and Massachusetts's 1754 adult-only slave return override lower proxy allocations; the resulting regional residual is a documented source conflict. Other colony estimates remain Black-population-weighted proxies where direct legal-status counts are absent." if conflict else "No direct colony-level legal-status anchor overrides the regional benchmark in this region. The regional figure is allocated across colonies by Black-population weights; these are model allocations, not independent colony censuses.")
  legal_reconciliation.append({"year":1774,"region":region,"colony_estimate_enslaved_population":model_ens,
   "lindert_williamson_implied_enslaved_population":lw_residual,"difference_persons":model_ens-lw_residual,
   "regional_black_population_1774":black_total,"enslaved_to_black_population_ratio":round(status_ratio,6),
   "colony_estimate_share_pct":round(model_ens/int(anchor["population_total_persons"])*100,3),
   "lw_implied_share_pct":round(lw_residual/int(anchor["population_total_persons"])*100,3),
   "regional_benchmark_conflict":"true" if conflict else "false",
   "method_note":reconciliation_note})
 write("colonial_legal_status_reconciliation.csv",legal_reconciliation)
 pop_out=[]; status_out=[]; labor_out=[]; gdp_out=[]; occupation_out=[]
 for region,spec in REGIONS.items():
  anchor=next(x for x in labor_anchor if x["region"]==region)
  pop1774=int(anchor["population_total_persons"]); non1774=int(anchor["population_free_persons"])
  ens1774=int(anchor["enslaved_population_persons"]); free_lf1774=int(anchor["free_labor_force_persons"])
  ens_lf1774=int(anchor["enslaved_labor_force_persons"]); total_lf1774=int(anchor["total_labor_force_persons"])
  ens1774_model=sum(r["enslaved_population_persons_model"] for r in colony_legal_out if r["year"]==1774 and r["region"]==region and r["scenario"]=="base")
  non1774_model=pop1774-ens1774_model
  free_rate=free_lf1774/max(1,non1774_model); enslaved_rate=ens_lf1774/max(1,ens1774_model)
  ny_age=[(int(r["year"]),float(r["share_pct"])/100) for r in age_rows if r["geography"]=="colony" and r["region"]=="New York" and r["age_group"]=="under_16"]
  md_age=[(int(r["year"]),float(r["share_pct"])/100) for r in age_rows if r["geography"]=="colony" and r["region"]=="Maryland" and r["age_group"]=="under_16"]
  ny_sex_points=[]
  for sy in ("1703","1746","1749","1756","1771"):
   nr=[r for r in sex_rows if r["colony"]=="New York" and r["year"]==sy and r["age_category"]=="all_ages" and r["race_category"] in ("White","Black_historical_category")]
   nm=sum(int(r["persons"]) for r in nr if r["sex"]=="male"); nf=sum(int(r["persons"]) for r in nr if r["sex"]=="female")
   if nm+nf: ny_sex_points.append((int(sy),nm/(nm+nf)))
  ny_sex_points.append((1774,.5))
  ri_all=[r for r in sex_rows if r["colony"]=="Rhode Island" and r["year"]=="1755" and r["age_category"] in ("children","adults") and r["race_category"] in ("White","Black_historical_category")]
  ri_m=sum(int(r["persons"]) for r in ri_all if r["sex"]=="male"); ri_f=sum(int(r["persons"]) for r in ri_all if r["sex"]=="female")
  ma_all=[r for r in sex_rows if r["colony"]=="Massachusetts" and r["year"]=="1764-65" and r["age_category"]=="all_ages" and r["race_category"] in ("White","Negro_and_mulatto")]
  ma_m=sum(int(r["persons"]) for r in ma_all if r["sex"]=="male"); ma_f=sum(int(r["persons"]) for r in ma_all if r["sex"]=="female")
  ne_sex_points=[]
  if ri_m+ri_f: ne_sex_points.append((1755,ri_m/(ri_m+ri_f)))
  if ma_m+ma_f: ne_sex_points.append((1764,ma_m/(ma_m+ma_f)))
  ne_sex_points.append((1774,.5))
  occ_region="Southern Colonies" if region=="South Atlantic" else region
  occ=[r for r in occupation_rows if r["region"]==occ_region]
  get=lambda key: next(float(r["share_of_free_household_heads_pct"])/100 for r in occ if r["occupation_group"]==key)
  farm,prof,menial=get("farm_operators"),get("professions_commerce_crafts"),get("menial_laborers_and_no_wealth")
  sector_end=(farm+.5*menial,.5*prof,.5*prof); sector_sum=sum(sector_end)
  sector_end=tuple(x/sector_sum for x in sector_end)
  for year in range(1650,1775):
   population=interpolate(pop_points[region],year,True)
   if population is None: continue
   race_share=interpolate(race_points[region],year) if 1680<=year<=1770 else None
   pop_out.append({"year":year,"region":region,"total_population_persons":round(population),
    "black_population_persons_if_supported":round(population*race_share) if race_share is not None else "",
    "black_share_pct_if_supported":round(race_share*100,4) if race_share is not None else "",
    "population_source_class":"LINDERT_WILLIAMSON_2014_TABLE1" if year==1774 else "HSUS_Z1_19_annual_interpolation",
    "race_source_class":"published_or_interpolated_1680_1770" if race_share is not None else "not_available"})
   t=(year-1650)/124
   # Regional legal status is the sum of colony-specific direct anchors and race-weighted proxy allocations.
   ens_base=sum(colony_status_index[(year,c,"base")]["enslaved_population_persons_model"] for c in colony_pop_points if c in spec["colonies"] and (year,c,"base") in colony_status_index)
   ens_base=ens_base/max(1,population)
   under_base=spec["age0"]+(spec["age1774"]-spec["age0"])*t
   age_class="New_England_1774_regional_age_anchor" if region=="New England" else "Lower_South_proxy_for_South_Atlantic" if region=="South Atlantic" else "regional_prior"
   if region=="Middle Colonies" and ny_age:
    ny_share=interpolate(ny_age,year)
    if ny_share is not None:
     under_base=.5*under_base+.5*ny_share
     age_class="50pct_New_York_colony_age_observation_50pct_regional_prior"
   if region=="South Atlantic" and md_age:
    md_share=md_age[0][1]
    under_base=interpolate([(1650,spec["age0"]),(1755,md_share),(1774,spec["age1774"])],year)
    age_class="Maryland_1755_colony_under16_share_proxy_for_South_Atlantic"
   if year==1774: under_base=spec["age1774"]
   if region=="Middle Colonies":
    observed_male=interpolate(ny_sex_points,year)
    if observed_male is not None:
     male_share=.5+(observed_male-.5)*.5
     sex_class="New_York_multi_year_sex_ratio_proxy_blended_with_regional_prior"
    else:
     male_share=.5; sex_class="assumed_equal_sex_ratio_no_complete_regional_observation"
   elif region=="New England":
    observed_male=interpolate(ne_sex_points,year)
    if observed_male is not None:
     male_share=.5+(observed_male-.5)*.5
     sex_class="Rhode_Island_and_Massachusetts_local_sex_ratio_proxy"
    else:
     male_share=.5; sex_class="assumed_equal_sex_ratio_no_complete_regional_observation"
   else:
    male_share=.5; sex_class="assumed_equal_sex_ratio_no_complete_regional_observation"
   for scenario,sign,tfp_growth in (("low",-1,.001),("base",0,.0025),("high",1,.004)):
    distance=(1774-year)/124
    under=max(.35,min(.62,under_base-sign*.02*distance))
    colony_ens=sum(colony_status_index[(year,c,scenario)]["enslaved_population_persons_model"] for c in colony_pop_points if c in spec["colonies"] and (year,c,scenario) in colony_status_index)
    enslaved=min(round(population),colony_ens); nonenslaved=round(population)-enslaved
    enslaved_share=enslaved/max(1,round(population))
    if year==1774:
     free_lf=free_lf1774; enslaved_lf=ens_lf1774
    else:
     age_adjustment=(1-under-.04)/(1-spec["age1774"]-.04)
     free_lf=round(nonenslaved*max(.12,min(.55,free_rate+sign*.025*distance))*age_adjustment)
     enslaved_lf=round(enslaved*max(.25,min(.85,enslaved_rate+sign*.03*distance))*age_adjustment)
    total_lf=free_lf+enslaved_lf
    sex_weight=male_share*1.25+(1-male_share)*.75
    male_lf=round(total_lf*male_share*1.25/sex_weight); female_lf=total_lf-male_lf
    sector_start=spec["sector0"]
    shares=tuple(sector_start[i]+(sector_end[i]-sector_start[i])*t for i in range(3))
    norm=sum(shares); shares=tuple(x/norm for x in shares)
    ag_workers=round(total_lf*shares[0]); craft_workers=round(total_lf*shares[1]); trade_workers=total_lf-ag_workers-craft_workers
    status_out.append({"year":year,"region":region,"scenario":scenario,"total_population_persons":round(population),
     "black_population_persons_if_supported":round(population*race_share) if race_share is not None else "",
     "enslaved_population_persons_modeled":enslaved,"nonenslaved_population_persons_modeled":nonenslaved,
     "free_black_population_persons_observed":"","enslaved_share_model":round(enslaved_share,6),
     "legal_status_data_class":"colony_level_direct_and_proxy_estimates_aggregated" if year>=1704 else "colony_specific_black_population_proxy_backcast",
     "age_structure_data_class":"published_anchor_or_proxy","method_note":"Maryland uses 1704/1755 colony-level legal-status census anchors. Elsewhere, Black population is a race-only weighting proxy used to allocate the 1774 Lindert-Williamson regional enslaved-population benchmark across colonies; 1750/1770 Black counts are not enslaved counts. Earlier years are proxy backcasts; free Black counts remain missing unless directly enumerated."})
    labor_out.append({"year":year,"region":region,"scenario":scenario,"population_persons":round(population),
     "under16_share_model":round(under,5),"working_age_share_model":round(1-under-.04,5),"age65plus_share_assumed":.04,
     "enslaved_share_model":round(enslaved_share,6),"enslaved_population_persons_model":enslaved,
     "nonenslaved_population_persons_model":nonenslaved,"nonenslaved_labor_force_persons":free_lf,
     "enslaved_labor_force_persons":enslaved_lf,"total_labor_force_persons":total_lf,
     "nonenslaved_lfp_model":round(free_lf/nonenslaved,6),"enslaved_lfp_model":round(enslaved_lf/enslaved,6) if enslaved else 0,
     "agriculture_labor_share_model":round(shares[0],6),"craft_manufacturing_labor_share_model":round(shares[1],6),
     "trade_services_labor_share_model":round(shares[2],6),"agriculture_workers_model":ag_workers,
     "craft_manufacturing_workers_model":craft_workers,"trade_services_workers_model":trade_workers,
     "male_share_population_model":round(male_share,6),"male_labor_force_persons_model":male_lf,"female_labor_force_persons_model":female_lf,
     "male_participation_relative_weight":1.25,"female_participation_relative_weight":.75,
     "age_input_class":age_class,"sex_input_class":sex_class,"status_input_class":"colony_level_direct_and_proxy_estimate_aggregate" if year>=1704 else "colony_specific_black_population_proxy_backcast",
     "labor_input_class":"published_1774_labor_force" if year==1774 else "modeled_from_1774_rates_and_age"})
    effective_labor=ag_workers+1.20*craft_workers+1.35*trade_workers
    effective_anchor=total_lf1774*(sector_end[0]+1.20*sector_end[1]+1.35*sector_end[2])
    capital_proxy=(population/pop1774)**.85; alpha=.30
    tfp=(1+tfp_growth)**(year-1774)
    gdp=pop1774*1430 if year==1774 else pop1774*1430*tfp*(capital_proxy**alpha)*(max(.0001,effective_labor/effective_anchor)**(1-alpha))
    gdp_out.append({"year":year,"region":region,"scenario":scenario,"population_persons":round(population),
     "labor_force_persons_model_or_benchmark":total_lf,"effective_labor_index":round(effective_labor,2),
     "capital_land_capacity_proxy_index":round(capital_proxy,6),"tfp_index":round(tfp,6),"capital_exponent_alpha":alpha,
     "tfp_growth_assumption_pct":round(tfp_growth*100,2),"real_gdp_2003_usd_model":round(gdp),
     "real_gdp_per_capita_2003_usd_model":round(gdp/population,2),
     "1774_region_gdp_anchor_2003_usd":round(pop1774*1430),"price_basis":"2003_USD",
     "production_function_method":"Cobb-Douglas: Y=A*K^alpha*L_eff^(1-alpha); K proxy=(population/1774 population)^0.85; effective labor weights 1.00/1.20/1.35. TFP growth is scenario input."})
    occupation_out.append({"year":year,"region":region,"scenario":scenario,
     "agriculture_labor_share_proxy":round(shares[0],6),"craft_manufacturing_labor_share_proxy":round(shares[1],6),
     "trade_services_labor_share_proxy":round(shares[2],6),"mapped_1774_agriculture_share_pct":round(sector_end[0]*100,2),
     "mapped_1774_crafts_share_pct":round(sector_end[1]*100,2),"mapped_1774_trade_services_share_pct":round(sector_end[2]*100,2),
     "mapping_note":"1774 free household heads: farm operators + half of menial/no-wealth mapped to agriculture; professions-commerce-crafts split equally between crafts and trade. Proxy, not observed labor-force sector distribution."})
 write("colonial_population_by_region_annual.csv",pop_out)
 write("colonial_population_status_reconstruction.csv",status_out)
 write("colonial_labor_force_reconstruction.csv",labor_out)
 write("colonial_gdp_labor_model.csv",gdp_out)
 write("colonial_occupation_mix_recalibration.csv",occupation_out)
 # Base-scenario national aggregate for existing historical GDP chart.
 by_year={}
 for r in gdp_out:
  if r["scenario"]=="base":
   z=by_year.setdefault(r["year"],{"population":0,"gdp":0})
   z["population"]+=r["population_persons"];z["gdp"]+=r["real_gdp_2003_usd_model"]
 aggregate=[]
 for year,z in sorted(by_year.items()):
  aggregate.append({"year":year,"population_persons":z["population"],"real_gdp_per_capita_2003_usd":round(z["gdp"]/z["population"],2),
   "real_gdp_2003_usd":z["gdp"],"annual_pc_gdp_growth_assumption_pct":"","data_class":"integrated_cobb_douglas_base_scenario",
   "benchmark_source_id":"LINDERT_WILLIAMSON_2014_TABLE1","population_source_id":"HSUS_Z1_19",
   "is_direct_gdp_observation":"false","method_note":"Aggregated base scenario from regional Cobb-Douglas model; not a direct historical GDP observation."})
 write("colonial_gdp_reconstruction.csv",aggregate)
 # Replace the legacy population-scaled GDP path with sectoral value-added accounts.
 from colonial_sectoral_gdp import main as build_sectoral_gdp
 sectoral_counts=build_sectoral_gdp()
 from colonial_13_colony_accounts import main as build_13_colony_accounts
 colony_account_counts=build_13_colony_accounts()
 return {"population":len(pop_out),"status":len(status_out),"labor":len(labor_out),"gdp":len(gdp_out),"colony_population":len(colony_population_reconciled),"colony_legal_status":len(colony_legal_out),"national_gdp":sectoral_counts["national_rows"],"sectoral_gdp":sectoral_counts["sectoral_rows"],"colony_sector_accounts":colony_account_counts["colony_sector_year_scenario_rows"],"national_sector_accounts":colony_account_counts["national_year_scenario_rows"]}
if __name__=="__main__": print(main())
