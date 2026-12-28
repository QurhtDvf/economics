#!/usr/bin/env python3
"""Build Germany's historical macroeconomic archive from MPD 2023, PWT 11.0 and Destatis.

MPD and PWT price bases are intentionally kept separate. Sparse MPD estimates
are interpolated only between published anchors; no extrapolation is performed.
German territorial changes are a material limitation and are documented rather
than silently backcast as a constant modern territory.
"""
from __future__ import annotations
import csv, hashlib, json, math, shutil, urllib.error, urllib.request
from datetime import UTC, datetime
from pathlib import Path
from html.parser import HTMLParser
import re
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
DATA, RAW = ROOT / "data", ROOT / "data" / "raw"
UA = "economics-germany-historical-series/1.0"
SOURCES = {
    "mpd2023_web.xlsx": {"url":"https://dataverse.nl/api/access/datafile/421302","sheet":"Full data","sha1":"1480521f602fbd5df64e108867ac971caa00ed1a","name":"Maddison Project Database 2023"},
    "pwt110.xlsx": {"url":"https://dataverse.nl/api/access/datafile/554105","sheet":"Data","sha1":None,"name":"Penn World Table 11.0"},
}
PWT_COLUMNS = ["countrycode","country","year","rgdpna","rgdpo","rgdpe","rnna","rkna","pop","emp","avh","hc","delta","labsh","csh_i","rtfpna"]
# Destatis annual indicators, publication vintage 2026-09-30; monetary units are EUR bn.
OFFICIAL = [
 {"year":2023,"gdp_current_eur_bn":4254.930,"population_thousand":83287,"employment_thousand":45909,"gfcf_current_eur_bn":898.048,"gdp_chain_index_2020_100":104.83},
 {"year":2024,"gdp_current_eur_bn":4386.940,"population_thousand":83517,"employment_thousand":45960,"gfcf_current_eur_bn":898.273,"gdp_chain_index_2020_100":104.83},
 {"year":2025,"gdp_current_eur_bn":4529.710,"population_thousand":83513,"employment_thousand":45878,"gfcf_current_eur_bn":915.092,"gdp_chain_index_2020_100":105.07},
]
OFFICIAL_META = {"source":"German Federal Statistical Office (Destatis)","release_vintage":"2026-09-30","url":"https://www.destatis.de/EN/Themes/Economy/National-Accounts-Domestic-Product/Tables/domestic-product-important-economic-indicators.html","classification":"official_national_accounts","notes":"Annual values as published in the 30 September 2026 indicator table. EUR bn at current prices; population and employment in thousands; chain-linked GDP index 2020=100. Do not splice nominal EUR levels to MPD/PWT real USD series."}
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self, req, fp, code, msg, headers, newurl): return None
def digest(path, algo="sha256"):
 h=hashlib.new(algo)
 with path.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
 return h.hexdigest()
def download_sources():
 RAW.mkdir(parents=True,exist_ok=True); manifest={}
 for name,spec in SOURCES.items():
  p=RAW/name
  if not p.exists():
   shared=ROOT/"historical"/"countries"/"CHN"/"data"/"raw"/name
   if shared.exists():
    shutil.copy2(shared,p)
   else:
    opener=urllib.request.build_opener(NoRedirect)
    req=urllib.request.Request(spec["url"],method="HEAD",headers={"User-Agent":UA})
    try:
     with opener.open(req,timeout=90) as r: url=r.headers.get("Location") or spec["url"]
    except urllib.error.HTTPError as e:
     url=e.headers.get("Location")
     if not url: raise
    req=urllib.request.Request(url,headers={"User-Agent":UA})
    tmp=p.with_suffix(p.suffix+".part")
    with urllib.request.urlopen(req,timeout=600) as r,tmp.open("wb") as out: shutil.copyfileobj(r,out)
    if tmp.stat().st_size<100000: tmp.unlink(missing_ok=True); raise RuntimeError(f"{name}: suspiciously small download")
    tmp.replace(p)
  if p.read_bytes()[:2]!=b"PK": raise RuntimeError(f"{name}: not an XLSX workbook")
  sha1=digest(p,"sha1")
  if spec["sha1"] and sha1.lower()!=spec["sha1"].lower(): raise RuntimeError(f"{name}: SHA1 mismatch {sha1}")
  manifest[name]={"source":spec["name"],"url":spec["url"],"sheet":spec["sheet"],"bytes":p.stat().st_size,"sha256":digest(p),"sha1":sha1}
 return manifest
def txt(v):
 if v is None:return ""
 if isinstance(v,float) and v.is_integer():return str(int(v))
 return str(v).strip()
def number(v):
 try:
  x=float(v); return x if math.isfinite(x) else None
 except (TypeError,ValueError): return None
def write_csv(path,fields,rows):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)
def extract(path,sheet,code):
 wb=load_workbook(path,read_only=True,data_only=True); ws=wb[sheet]
 header_row=None; headers=[]
 for n,row in enumerate(ws.iter_rows(min_row=1,max_row=30,values_only=True),1):
  vals=[txt(x) for x in row]; norm=[x.lower().replace(" ","").replace("_","") for x in vals]
  if "countrycode" in norm and "year" in norm:
   header_row=n;headers=vals;break
 if not header_row: raise RuntimeError(f"{path.name}: countrycode/year header not found")
 cc=next(i for i,h in enumerate(headers) if h.lower().replace(" ","").replace("_","")=="countrycode")
 fields={h:i for i,h in enumerate(headers) if h}
 rows=[]
 for row in ws.iter_rows(min_row=header_row+1,values_only=True):
  vals=list(row)
  if cc>=len(vals) or txt(vals[cc]).upper()!=code:continue
  d={h:txt(vals[i]) if i<len(vals) else "" for h,i in fields.items()}
  if d.get("year"):rows.append(d)
 wb.close()
 rows.sort(key=lambda r:int(float(r["year"])))
 return headers,rows
def export_sources(path):
 wb=load_workbook(path,read_only=True,data_only=True)
 if "Sources" not in wb.sheetnames: raise RuntimeError("MPD Sources sheet missing")
 ws=wb["Sources"]; raw=list(ws.iter_rows(values_only=True)); idx=0
 for i,row in enumerate(raw[:20]):
  cells=[txt(v).lower().replace(" ","").replace("_","") for v in row]
  if any(v in cells for v in ("country","countrycode","source","reference","author")):idx=i;break
 hdr=[txt(v) or f"column_{j+1}" for j,v in enumerate(raw[idx])]
 rows=[{h:txt(row[j]) if j<len(row) else "" for j,h in enumerate(hdr)} for row in raw[idx+1:] if any(txt(v) for v in row)]
 wb.close();write_csv(DATA/"historical"/"mpd2023_sources.csv",hdr,rows);return len(rows)
def interp(anchors,y):
 for ay,av in anchors:
  if ay==y:return av,"published_estimate"
 left=next(((ay,av) for ay,av in reversed(anchors) if ay<y),None)
 right=next(((ay,av) for ay,av in anchors if ay>y),None)
 if not left or not right:return None,"outside_anchor_range"
 y0,v0=left;y1,v1=right
 if v0<=0 or v1<=0:return None,"nonpositive_anchor"
 f=(y-y0)/(y1-y0)
 return math.exp(math.log(v0)+f*(math.log(v1)-math.log(v0))),"log_linear_interpolation"
def fmt(v):return "" if v is None else f"{v:.10g}"
class TableHTMLParser(HTMLParser):
 def __init__(self):
  super().__init__(); self.tables=[]; self.table=None; self.row=None; self.cell=None
 def handle_starttag(self,tag,attrs):
  tag=tag.lower()
  if tag=="table": self.table=[]
  elif tag=="tr" and self.table is not None: self.row=[]
  elif tag in ("td","th") and self.row is not None: self.cell=[]
  elif tag=="br" and self.cell is not None: self.cell.append(" ")
 def handle_data(self,data):
  if self.cell is not None:self.cell.append(data)
 def handle_endtag(self,tag):
  tag=tag.lower()
  if tag in ("td","th") and self.cell is not None:
   value=" ".join("".join(self.cell).split()); self.row.append(value); self.cell=None
  elif tag=="tr" and self.row is not None:
   if self.table is not None and self.row:self.table.append(self.row)
   self.row=None
  elif tag=="table" and self.table is not None:
   self.tables.append(self.table); self.table=None

def fetch_text(url):
 req=urllib.request.Request(url,headers={"User-Agent":UA})
 with urllib.request.urlopen(req,timeout=90) as response:
  return response.read().decode("utf-8","replace")

def parse_euro_number(value):
 value=value.replace("\u00a0"," ").replace(" ","").replace(",","")
 if value in ("","-","–","—","X"):return None
 try:return float(value)
 except ValueError:return None

def parse_year_value_table(url, value_index=1, minimum_2025=100):
 parser=TableHTMLParser(); parser.feed(fetch_text(url))
 candidates=[]
 for table in parser.tables:
  out={}
  for row in table:
   if len(row)<=value_index:continue
   m=re.fullmatch(r"\s*(19\d{2}|20\d{2})\s*",row[0])
   if not m:continue
   value=parse_euro_number(row[value_index])
   if value is not None:out[int(m.group(1))]=value
  if out:candidates.append(out)
 # Destatis pages may contain both level tables and percentage-change tables.
 levels=[x for x in candidates if x.get(2025,0)>minimum_2025]
 if not levels:raise RuntimeError(f"Destatis annual level table not found: {url}")
 return max(levels,key=lambda x:x[2025])

def parse_population_genesis(url):
 parser=TableHTMLParser(); parser.feed(fetch_text(url))
 out={}
 for table in parser.tables:
  for row in table:
   if len(row)<2:continue
   match=re.fullmatch(r"\s*31\.12\.(19\d{2}|20\d{2})\s*",row[0])
   if not match:continue
   digits=re.sub(r"[^0-9]","",row[1])
   if digits:
    out[int(match.group(1))]=int(digits)/1000.0
 if len(out)<50:raise RuntimeError(f"Destatis GENESIS population table yielded only {len(out)} annual observations: {url}")
 return out

def parse_year_columns_table(url):
 parser=TableHTMLParser(); parser.feed(fetch_text(url))
 result={}
 for table in parser.tables:
  year_row=None
  for row in table:
   years={i:int(v) for i,v in enumerate(row) if re.fullmatch(r"20\d{2}",v.strip())}
   if len(years)>=5:year_row=years;break
  if not year_row:continue
  for row in table:
   if not row:continue
   label=re.sub(r"\d+$","",row[0].strip().lower())
   if label not in ("population","economically active population","unemployed person","employed persons","employees","self-employed"):continue
   for i,year in year_row.items():
    if i<len(row):
     value=parse_euro_number(row[i])
     if value is not None:result.setdefault(year,{})[label]=value
 if not result:raise RuntimeError(f"Destatis population/labour table yielded no annual data: {url}")
 return result

def build_destatis_long_run():
 # Use public Destatis HTML/GENESIS tables; no credentials or third-party macro series.
 urls={
  "gdp":"https://www.destatis.de/EN/Themes/Economy/National-Accounts-Domestic-Product/Tables/lrvgr02.html",
  "gfcf":"https://www.destatis.de/EN/Themes/Economy/National-Accounts-Domestic-Product/Tables/lrvgr03.html",
  "population_labour":"https://www.destatis.de/EN/Themes/Labour/Labour-Market/Employment/Tables/population-labour-participation-year.html",
  "population_year_end":"https://genesis.destatis.de/datenbank/online/statistic/12411/table/12411-0001",
  "employment_long_run":"https://www.destatis.de/EN/Themes/Labour/Labour-Market/Employment/Tables/personse-economic-activity.html",
 }
 gdp=parse_year_value_table(urls["gdp"],minimum_2025=1000)
 gfcf=parse_year_value_table(urls["gfcf"],minimum_2025=100)
 labour=parse_year_columns_table(urls["population_labour"])
 population_year_end=parse_population_genesis(urls["population_year_end"])
 employment_national=parse_year_value_table(urls["employment_long_run"],value_index=1,minimum_2025=10000)
 employment_domestic=parse_year_value_table(urls["employment_long_run"],value_index=2,minimum_2025=10000)
 years=sorted(set(gdp)|set(gfcf)|set(labour)|set(population_year_end)|set(employment_national)|set(employment_domestic))
 rows=[]
 for year in years:
  l=labour.get(year,{})
  rows.append({
   "year":year,
   "gdp_current_eur_bn":fmt(gdp.get(year)),
   "gfcf_current_eur_bn":fmt(gfcf.get(year)),
   "population_average_thousand":fmt(l.get("population")),
   "population_year_end_thousand":fmt(population_year_end.get(year)),
   "population_territory_definition":"former_federal_republic_through_1989" if year<=1989 else ("unified_germany_1990_onward" if year>=1990 else "not_specified"),
   "labour_force_thousand":fmt(l.get("economically active population")),
   "unemployed_persons_thousand":fmt(l.get("unemployed person")),
   "employed_persons_national_concept_thousand":fmt(employment_national.get(year)),
   "employed_persons_domestic_concept_thousand":fmt(employment_domestic.get(year)),
   "employees_national_concept_thousand":fmt(l.get("employees")),
   "self_employed_national_concept_thousand":fmt(l.get("self-employed")),
   "territory_definition":"former_territory_federal_republic_1970_1990" if 1970<=year<=1990 else ("unified_germany_1991_onward" if year>=1991 else "not_specified"),
   "gdp_source_url":urls["gdp"],
   "gfcf_source_url":urls["gfcf"],
   "population_labour_source_url":urls["population_labour"] if l else "",
   "data_vintage":"Destatis public long-term tables; retrieved at build time",
  })
 path=DATA/"historical"/"destatis_long_run_annual.csv"
 fields=list(rows[0])
 write_csv(path,fields,rows)
 return rows,urls

def main():
 manifest=download_sources()
 destatis_longrun, destatis_urls = build_destatis_long_run()
 mpd_n=export_sources(RAW/"mpd2023_web.xlsx")
 _,mpd=extract(RAW/"mpd2023_web.xlsx","Full data","DEU")
 if not mpd:raise RuntimeError("MPD 2023 contains no DEU rows")
 mpd_fields=["countrycode","country","region","year","gdppc","pop"]
 mpd=[{k:r.get(k,"") for k in mpd_fields} for r in mpd]
 write_csv(DATA/"historical"/"mpd2023_germany.csv",mpd_fields,mpd)
 pwt_headers,pwt=extract(RAW/"pwt110.xlsx","Data","DEU")
 pwt_fields=[c for c in PWT_COLUMNS if c in pwt_headers]
 if not pwt:raise RuntimeError("PWT 11.0 contains no DEU rows")
 write_csv(DATA/"historical"/"pwt110_germany.csv",pwt_fields,pwt)
 write_csv(DATA/"historical"/"destatis_annual_indicators.csv",list(OFFICIAL[0]),OFFICIAL)
 with (DATA/"historical"/"destatis_source_metadata.json").open("w",encoding="utf-8") as f:json.dump(OFFICIAL_META,f,ensure_ascii=False,indent=2)
 ga=sorted((int(float(r["year"])),number(r.get("gdppc"))) for r in mpd if number(r.get("gdppc")) is not None)
 pa=sorted((int(float(r["year"])),number(r.get("pop"))) for r in mpd if number(r.get("pop")) is not None)
 pwt_by={int(float(r["year"])):r for r in pwt}
 years=range(1,max(2025,*[int(float(r["year"])) for r in mpd],*[int(float(r["year"])) for r in pwt])+1)
 annual=[]
 for y in years:
  pc,pc_class=interp(ga,y);pop,pop_class=interp(pa,y)
  pr=pwt_by.get(y,{})
  out={"year":y,"mpd_gdp_per_capita_2011_usd":fmt(pc),"mpd_gdp_per_capita_class":pc_class if pc is not None else "",
   "mpd_population_thousand":fmt(pop),"mpd_population_class":pop_class if pop is not None else "",
   "mpd_real_gdp_million_2011_usd":fmt(pc*pop/1000 if pc is not None and pop is not None else None),
   "pwt_rgdpna_million_2021_usd":pr.get("rgdpna",""),"pwt_rnna_million_2021_usd":pr.get("rnna",""),
   "pwt_rkna_capital_services_index":pr.get("rkna",""),"pwt_pop_million":pr.get("pop",""),
   "pwt_emp_million":pr.get("emp",""),"pwt_avh_hours":pr.get("avh",""),"pwt_hc_index":pr.get("hc",""),
   "pwt_delta":pr.get("delta",""),"pwt_labsh":pr.get("labsh",""),"pwt_csh_i":pr.get("csh_i",""),
   "destatis_gdp_current_eur_bn":"","destatis_population_thousand":"","destatis_employment_thousand":"",
   "destatis_gfcf_current_eur_bn":"","destatis_gdp_chain_index_2020_100":"",
   "data_class":"no_observation","gdp_source":"","population_source":"","capital_source":""}
  if pc is not None or pop is not None:out["data_class"]="mpd_published_or_interpolated"
  if pr.get("rgdpna"):out["data_class"]="pwt_observation"
  longrun=next((x for x in destatis_longrun if x["year"]==y),None)
  if longrun:
   for key in ("gdp_current_eur_bn","gfcf_current_eur_bn","population_average_thousand","population_year_end_thousand","population_territory_definition","labour_force_thousand","unemployed_persons_thousand","employed_persons_national_concept_thousand","employed_persons_domestic_concept_thousand","employees_national_concept_thousand","self_employed_national_concept_thousand","territory_definition"):
    out["destatis_longrun_"+key]=longrun.get(key,"")
  else:
   for key in ("gdp_current_eur_bn","gfcf_current_eur_bn","population_thousand","labour_force_thousand","unemployed_persons_thousand","employed_persons_national_concept_thousand","employees_national_concept_thousand","self_employed_national_concept_thousand","territory_definition"):
    out["destatis_longrun_"+key]=""
  official=next((x for x in OFFICIAL if x["year"]==y),None)
  if official:
   for k,v in official.items():
    if k!="year":out["destatis_"+k.replace("gdp_current_eur_bn","gdp_current_eur_bn")]=fmt(v)
   out["data_class"]="destatis_official_annual_indicators"
  annual.append(out)
 fields=list(annual[0]);write_csv(DATA/"derived"/"germany_long_run_annual.csv",fields,annual)
 summary={"country":"DEU","country_name":"Germany","built_at":datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
  "mpd_rows":len(mpd),"mpd_gdppc_anchors":len(ga),"mpd_population_anchors":len(pa),"mpd_sources_rows":mpd_n,
  "pwt_rows":len(pwt),"pwt_year_min":min(int(float(x["year"])) for x in pwt),"pwt_year_max":max(int(float(x["year"])) for x in pwt),
  "annual_rows":len(annual),"annual_year_min":annual[0]["year"],"annual_year_max":annual[-1]["year"],
  "capital_stock_source":"PWT 11.0 rnna (capital stock); rkna is retained as capital-services index.",
  "interpolation":"Log-linear between non-missing MPD 2023 anchors; no extrapolation.",
  "territorial_warning":"MPD historical Germany and modern Federal Republic/Germany observations are source-defined historical aggregates; pre-1990 territory is not a constant modern German territory. Inspect MPD source notes before territorial comparisons.",
  "official_source":"Destatis public long-term tables fetched at build time: GDP and GFCF 1970-2025; year-end population 1950-2025; employment national/domestic concept 1991-2025; population/labour participation 2016-2025; recent high-precision annual indicators retained separately.",
  "destatis_long_run_rows":len(destatis_longrun),"destatis_long_run_year_min":min(x["year"] for x in destatis_longrun),"destatis_long_run_year_max":max(x["year"] for x in destatis_longrun),
  "destatis_long_run_sources":destatis_urls}
 (DATA/"metadata").mkdir(parents=True,exist_ok=True)
 with (DATA/"metadata"/"build_summary.json").open("w",encoding="utf-8") as f:json.dump(summary,f,ensure_ascii=False,indent=2)
 manifest_out={"country":"DEU","sources":manifest,"generated_files":{
  str(p.relative_to(DATA)):{"sha256":digest(p),"bytes":p.stat().st_size} for p in DATA.rglob("*") if p.is_file() and p.name not in ("manifest.json",)
 },"build_summary":summary}
 with (DATA/"manifest.json").open("w",encoding="utf-8") as f:json.dump(manifest_out,f,ensure_ascii=False,indent=2)
 print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__":main()
