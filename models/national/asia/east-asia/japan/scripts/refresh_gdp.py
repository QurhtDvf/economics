"""Download the latest Cabinet Office GDP time-series CSV for manual review."""
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import Request,urlopen
URL="https://www.esri.cao.go.jp/jp/sna/data/data_list/sokuhou/files/2026/qe263_2/tables/ritu-jk2632.csv"
ROOT=Path(__file__).resolve().parents[1]; out=ROOT/"data/raw"; out.mkdir(parents=True,exist_ok=True)
req=Request(URL,headers={"User-Agent":"JapanEconomicModel/0.1"})
with urlopen(req,timeout=30) as r: payload=r.read()
stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
p=out/f"cabinet_office_gdp_{stamp}.csv"; p.write_bytes(payload)
print("Saved",p,". Review source layout before updating processed data.")
