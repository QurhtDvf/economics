from io import BytesIO
from urllib.request import Request,urlopen
import openpyxl
url="https://www.rieti.go.jp/jp/database/JIP2026/data/jip2026_4.xlsx"
req=Request(url,headers={"User-Agent":"QurhtDvf-economics-model/1.0"})
with urlopen(req,timeout=90) as r: payload=r.read()
book=openpyxl.load_workbook(BytesIO(payload),read_only=True,data_only=True)
for name in ("Cv","Cy","LC","KC"):
 ws=book[name]
 print("SHARE_SHEET",name)
 for n in (1,2,105,111):
  if n<=ws.max_row:
   print("ROW",n,repr(tuple(next(ws.iter_rows(min_row=n,max_row=n,values_only=True))[:10])))
