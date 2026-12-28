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

def parse_year_value_table(url, value_index=1, minimum_value=100, target_year=2025):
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
 # Select the level table, not a companion percentage-change table.
 levels=[x for x in candidates if x.get(target_year,0)>minimum_value]
 if not levels:raise RuntimeError(f"Destatis annual level table not found for {target_year}: {url}")
 return max(levels,key=lambda x:x[target_year])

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

DESTSTATIS_POPULATION_YEAR_END = [[1950,50958125],[1951,51434777],[1952,51863761],[1953,52453806],[1954,52943295],[1955,53517683],[1956,53339626],[1957,54064365],[1958,54719159],[1959,55257088],[1960,55958321],[1961,56589148],[1962,57247246],[1963,57864509],[1964,58587451],[1965,59296591],[1966,59792934],[1967,59948474],[1968,60463033],[1969,61194591],[1970,61001164],[1971,61502503],[1972,61809378],[1973,62101369],[1974,61991475],[1975,61644624],[1976,61441996],[1977,61352745],[1978,61321663],[1979,61439342],[1980,61657945],[1981,61712689],[1982,61546101],[1983,61306669],[1984,61049256],[1985,61020474],[1986,61140461],[1987,61238079],[1988,61715103],[1989,62679035],[1990,79753227],[1991,80274564],[1992,80974632],[1993,81338093],[1994,81538603],[1995,81817499],[1996,82012162],[1997,82057379],[1998,82037011],[1999,82163475],[2000,82259540],[2001,82440309],[2002,82536680],[2003,82531671],[2004,82500849],[2005,82437995],[2006,82314906],[2007,82217837],[2008,82002356],[2009,81802257],[2010,81751602],[2011,80327900],[2012,80523746],[2013,80767463],[2014,81197537],[2015,82175684],[2016,82521653],[2017,82792351],[2018,83019213],[2019,83166711],[2020,83155031],[2021,83237124],[2022,83118501],[2023,83456045],[2024,83577140],[2025,83467117]]
DESTSTATIS_EMPLOYMENT_LONG_RUN = [[1991,38915,38873],[1992,38367,38362],[1993,37848,37865],[1994,37847,37881],[1995,37956,38046],[1996,37964,38062],[1997,37940,38045],[1998,38389,38500],[1999,39004,39125],[2000,39835,39976],[2001,39706,39865],[2002,39521,39674],[2003,39113,39246],[2004,39238,39370],[2005,39200,39322],[2006,39520,39608],[2007,40210,40281],[2008,40813,40851],[2009,40876,40903],[2010,41089,41099],[2011,41568,41570],[2012,42048,42065],[2013,42361,42378],[2014,42734,42756],[2015,43088,43137],[2016,43613,43686],[2017,44190,44290],[2018,44757,44878],[2019,45156,45291],[2020,44852,44966],[2021,44909,45041],[2022,45461,45622],[2023,45755,45909],[2024,45801,45960],[2025,45725,45878]]

# Official price-adjusted GDP chain index; run the Germany archive workflow after edits.
# Official price-adjusted GDP chain index. Pre-1991 is the former Federal Republic
# (Destatis 2022 long-run report, revision-2005 segment); 1991-2014 is the
# Destatis 2019-revision segment (2015=100); 2015-2025 is the latest GENESIS
# 81000-0001 vintage (2020=100). Historical segments are rebased, not spliced
# as nominal levels. The territorial/statistical break at 1991 is retained.
DESTATIS_REAL_GDP_PRE1991 = [56.82,58.60,61.12,64.04,64.61,64.05,67.22,69.47,71.56,74.53,75.58,75.98,75.68,76.87,79.04,80.88,82.73,83.89,87.00,90.39,95.14]
DESTATIS_REAL_GDP_1991_2014 = [73.32,74.73,74.00,75.77,76.94,77.56,78.95,80.54,82.06,84.45,85.87,85.70,85.10,86.10,86.73,90.04,92.72,93.61,88.28,91.97,95.58,95.98,96.40,98.53]
DESTATIS_REAL_GDP_2015_2025 = [96.74,98.95,101.82,103.08,104.20,100.00,103.96,105.90,104.83,104.83,105.07]

def build_destatis_real_gdp():
 # Link the older 2015=100 and 1991=100 index segments to the current
 # 2020=100 index at the published overlap years; no fabricated volume levels.
 current_2015 = DESTATIS_REAL_GDP_2015_2025[0]
 current_1991 = DESTATIS_REAL_GDP_1991_2014[0] * current_2015 / 100.0
 rows=[]
 for i,value in enumerate(DESTATIS_REAL_GDP_PRE1991):
  year=1970+i
  rows.append({"year":year,"real_gdp_chain_index_2020_100":fmt(value*current_1991/100.0),
   "real_gdp_growth_pct":"","series_segment":"former_federal_republic_pre1991",
   "source_vintage":"Destatis Fachserie 18 Reihe 1.5, 2022; VGR revision 2005 segment",
   "territory_definition":"former_federal_republic_including_west_berlin",
   "index_link_method":"1991=100 historical chain index rebased via overlapping 1991 index"})
 for i,value in enumerate(DESTATIS_REAL_GDP_1991_2014):
  year=1991+i
  rows.append({"year":year,"real_gdp_chain_index_2020_100":fmt(value*current_2015/100.0),
   "real_gdp_growth_pct":"","series_segment":"unified_germany_1991_2014",
   "source_vintage":"Destatis Fachserie 18 Reihe 1.5, 2022; VGR revision 2019 segment",
   "territory_definition":"unified_germany",
   "index_link_method":"2015=100 historical chain index rebased using current 2015=100 overlap"})
 for i,value in enumerate(DESTATIS_REAL_GDP_2015_2025):
  year=2015+i
  rows.append({"year":year,"real_gdp_chain_index_2020_100":fmt(value),
   "real_gdp_growth_pct":"","series_segment":"unified_germany_2015_onward",
   "source_vintage":"Destatis GENESIS table 81000-0001; status 2026-11-20",
   "territory_definition":"unified_germany",
   "index_link_method":"published current-vintage 2020=100 chain index"})
 by_year={r["year"]:r for r in rows}
 for year in sorted(by_year):
  prev=by_year.get(year-1)
  if prev and year not in (1991, 2015):
   a=float(prev["real_gdp_chain_index_2020_100"]);b=float(by_year[year]["real_gdp_chain_index_2020_100"])
   by_year[year]["real_gdp_growth_pct"]=fmt((b/a-1)*100.0)
 rows=[by_year[y] for y in sorted(by_year)]
 write_csv(DATA/"historical"/"destatis_real_gdp_annual.csv",list(rows[0]),rows)
 return rows

def build_destatis_long_run():
 # Use public Destatis HTML/GENESIS tables; no credentials or third-party macro series.
 urls={
  "gdp":"https://www.destatis.de/EN/Themes/Economy/National-Accounts-Domestic-Product/Tables/lrvgr02.html",
  "gfcf":"https://www.destatis.de/EN/Themes/Economy/National-Accounts-Domestic-Product/Tables/lrvgr03.html",
  "population_labour":"https://www.destatis.de/EN/Themes/Labour/Labour-Market/Employment/Tables/population-labour-participation-year.html",
  "population_year_end":"https://genesis.destatis.de/datenbank/online/statistic/12411/table/12411-0001",
  "employment_long_run":"https://www.destatis.de/EN/Themes/Labour/Labour-Market/Employment/Tables/personse-economic-activity.html",
 }
 gdp=parse_year_value_table(urls["gdp"],minimum_value=1000,target_year=2025)
 gfcf=parse_year_value_table(urls["gfcf"],minimum_value=100,target_year=2025)
 if abs(gdp.get(2025,0)-4529.71)>0.5:raise RuntimeError(f"Destatis GDP 2025 cross-check failed: {gdp.get(2025)}")
 if abs(gfcf.get(2025,0)-915.09)>0.5:raise RuntimeError(f"Destatis GFCF 2025 cross-check failed: {gfcf.get(2025)}")
 labour=parse_year_columns_table(urls["population_labour"])
 population_year_end={year:value for year,value in DESTSTATIS_POPULATION_YEAR_END}
 employment_national={year:national for year,national,domestic in DESTSTATIS_EMPLOYMENT_LONG_RUN}
 employment_domestic={year:domestic for year,national,domestic in DESTSTATIS_EMPLOYMENT_LONG_RUN}
 population_rows=[{"year":year,"population_persons":value,"population_thousand":fmt(value/1000),"territory_definition":"former_federal_republic" if year<=1989 else "unified_germany","census_basis":"pre_2011_census_basis" if year<2011 else ("2011_census_basis" if year<2022 else "2022_census_basis"),"source_url":urls["population_year_end"]} for year,value in DESTSTATIS_POPULATION_YEAR_END]
 employment_rows=[{"year":year,"employed_national_concept_thousand":national,"employed_domestic_concept_thousand":domestic,"source_url":urls["employment_long_run"],"source_vintage":"Destatis page as at 31 July 2026"} for year,national,domestic in DESTSTATIS_EMPLOYMENT_LONG_RUN]
 write_csv(DATA/"historical"/"destatis_population_year_end.csv",list(population_rows[0]),population_rows)
 write_csv(DATA/"historical"/"destatis_employment_long_run.csv",list(employment_rows[0]),employment_rows)
 years=sorted(set(gdp)|set(gfcf)|set(labour)|set(population_year_end)|set(employment_national)|set(employment_domestic))
 rows=[]
 for year in years:
  l=labour.get(year,{})
  rows.append({
   "year":year,
   "gdp_current_eur_bn":fmt(gdp.get(year)),
   "gfcf_current_eur_bn":fmt(gfcf.get(year)),
   "population_average_thousand":fmt(l.get("population")),
   "population_year_end_thousand":fmt(population_year_end.get(year)/1000 if population_year_end.get(year) is not None else None),
   "population_territory_definition":"former_federal_republic" if year<=1989 else ("unified_germany" if year>=1990 else "not_available"),
   "population_census_basis":"pre_2011_census_basis" if year<2011 else ("2011_census_basis" if year<2022 else "2022_census_basis"),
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
 destatis_real_gdp = build_destatis_real_gdp()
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
   "destatis_real_gdp_chain_index_2020_100":"", "destatis_real_gdp_growth_pct":"",
   "data_class":"no_observation","gdp_source":"","population_source":"","capital_source":""}
  if pc is not None or pop is not None:out["data_class"]="mpd_published_or_interpolated"
  if pr.get("rgdpna"):out["data_class"]="pwt_observation"
  longrun=next((x for x in destatis_longrun if x["year"]==y),None)
  longrun_keys=("gdp_current_eur_bn","gfcf_current_eur_bn","population_average_thousand","population_year_end_thousand","population_territory_definition","population_census_basis","labour_force_thousand","unemployed_persons_thousand","employed_persons_national_concept_thousand","employed_persons_domestic_concept_thousand","employees_national_concept_thousand","self_employed_national_concept_thousand","territory_definition")
  for key in longrun_keys:
   out["destatis_longrun_"+key]=longrun.get(key,"") if longrun else ""
  out["destatis_longrun_data_class"]="destatis_published_observation" if longrun and any(longrun.get(k) not in (None,"") for k in ("gdp_current_eur_bn","gfcf_current_eur_bn","population_year_end_thousand","employed_persons_national_concept_thousand")) else ""
  real=next((x for x in destatis_real_gdp if x["year"]==y),None)
  if real:
   out["destatis_real_gdp_chain_index_2020_100"]=real["real_gdp_chain_index_2020_100"]
   out["destatis_real_gdp_growth_pct"]=real["real_gdp_growth_pct"]
  official=next((x for x in OFFICIAL if x["year"]==y),None)
  if official:
   for k,v in official.items():
    if k!="year":out["destatis_"+k.replace("gdp_current_eur_bn","gdp_current_eur_bn")]=fmt(v)
   out["data_class"]="destatis_official_annual_indicators"
  annual.append(out)
 fields=list(dict.fromkeys(key for row in annual for key in row));write_csv(DATA/"derived"/"germany_long_run_annual.csv",fields,annual)
 summary={"country":"DEU","country_name":"Germany","built_at":datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
  "mpd_rows":len(mpd),"mpd_gdppc_anchors":len(ga),"mpd_population_anchors":len(pa),"mpd_sources_rows":mpd_n,
  "pwt_rows":len(pwt),"pwt_year_min":min(int(float(x["year"])) for x in pwt),"pwt_year_max":max(int(float(x["year"])) for x in pwt),
  "annual_rows":len(annual),"annual_year_min":annual[0]["year"],"annual_year_max":annual[-1]["year"],
  "capital_stock_source":"PWT 11.0 rnna (capital stock); rkna is retained as capital-services index.",
  "interpolation":"Log-linear between non-missing MPD 2023 anchors; no extrapolation.",
  "territorial_warning":"MPD historical Germany and modern Federal Republic/Germany observations are source-defined historical aggregates; pre-1990 territory is not a constant modern German territory. Inspect MPD source notes before territorial comparisons.",
  "official_source":"Destatis public long-term tables: nominal GDP and GFCF 1970-2025; year-end population 1950-2025 with territorial and census breaks; national/domestic employment 1991-2025; population/labour participation 2016-2025.",
  "destatis_population_rows":len(DESTSTATIS_POPULATION_YEAR_END),"destatis_population_year_min":min(x[0] for x in DESTSTATIS_POPULATION_YEAR_END),"destatis_population_year_max":max(x[0] for x in DESTSTATIS_POPULATION_YEAR_END),
  "destatis_employment_rows":len(DESTSTATIS_EMPLOYMENT_LONG_RUN),"destatis_employment_year_min":min(x[0] for x in DESTSTATIS_EMPLOYMENT_LONG_RUN),"destatis_employment_year_max":max(x[0] for x in DESTSTATIS_EMPLOYMENT_LONG_RUN),
  "destatis_long_run_rows":len(destatis_longrun),"destatis_long_run_year_min":min(x["year"] for x in destatis_longrun),"destatis_long_run_year_max":max(x["year"] for x in destatis_longrun),
  "destatis_long_run_sources":destatis_urls,
  "destatis_real_gdp_rows":len(destatis_real_gdp),"destatis_real_gdp_year_min":min(x["year"] for x in destatis_real_gdp),"destatis_real_gdp_year_max":max(x["year"] for x in destatis_real_gdp),"destatis_real_gdp_sources":{"pre_1991":"Destatis Fachserie 18 Reihe 1.5 (2022), revision-2005 historical segment","1991_2014":"Destatis Fachserie 18 Reihe 1.5 (2022), revision-2019 segment","2015_2025":"Destatis GENESIS 81000-0001, current 2020=100 index, 20 Nov 2026"}}
 (DATA/"metadata").mkdir(parents=True,exist_ok=True)
 with (DATA/"metadata"/"build_summary.json").open("w",encoding="utf-8") as f:json.dump(summary,f,ensure_ascii=False,indent=2)
 manifest_out={"country":"DEU","sources":manifest,"generated_files":{
  str(p.relative_to(DATA)):{"sha256":digest(p),"bytes":p.stat().st_size} for p in DATA.rglob("*") if p.is_file() and p.name not in ("manifest.json",)
 },"build_summary":summary}
 with (DATA/"manifest.json").open("w",encoding="utf-8") as f:json.dump(manifest_out,f,ensure_ascii=False,indent=2)
 print(json.dumps(summary,ensure_ascii=False))
if __name__=="__main__":main()
