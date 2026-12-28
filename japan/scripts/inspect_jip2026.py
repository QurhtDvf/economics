"""Inspect official RIETI JIP 2026 annual aggregate factor sheets."""
from io import BytesIO
from urllib.request import Request, urlopen
import openpyxl
URL="https://www.rieti.go.jp/jp/database/JIP2026/data/jip2026_4.xlsx"
request=Request(URL,headers={"User-Agent":"QurhtDvf-economics-model/1.0"})
with urlopen(request,timeout=90) as response: payload=response.read()
book=openpyxl.load_workbook(BytesIO(payload),read_only=True,data_only=True)
for name in ("YC","M","PM","NV","LC","WL","K_T","KC","RK","Cy","Cv","Y_G","V_G","VConH","VConLC","VConK_T","VConKC","TFPva"):
    ws=book[name]
    print("\n### SHEET "+name)
    for rowno in (1,2,3,105,111,112,113,114,115,217,223):
        if rowno<=ws.max_row:
            print(f"ROW {rowno}: "+repr(tuple(next(ws.iter_rows(min_row=rowno,max_row=rowno,values_only=True))[:12])))
