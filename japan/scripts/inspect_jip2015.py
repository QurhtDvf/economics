"""Inspect the official RIETI JIP 2015 growth-accounting archive."""
from io import BytesIO
from urllib.request import Request,urlopen
from zipfile import ZipFile
import xlrd
URL="https://www.rieti.go.jp/en/database/JIP2015/data/4.zip"
req=Request(URL,headers={"User-Agent":"QurhtDvf-economics-model/1.0"})
with urlopen(req,timeout=120) as response: payload=response.read()
with ZipFile(BytesIO(payload)) as z:
    name=next(n for n in z.namelist() if n.lower().endswith(".xls"))
    book=xlrd.open_workbook(file_contents=z.read(name),on_demand=True)
    print("SHEETS",book.sheet_names())
    for sheet_name in ("Y","M","NV","L","WL","QL","MH","K","RK","QK","K_T","C","TFP growth rate by sector","Contribution (value added)","Growth accounting (value added)"):
        sheet=book.sheet_by_name(sheet_name)
        print("\\n### SHEET",sheet_name,"DIM",sheet.nrows,sheet.ncols)
        for rowno in (0,1,2,3,4,100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117):
            if rowno<sheet.nrows:
                print("ROW",rowno+1,repr(sheet.row_values(rowno)[:20]),"LAST",repr(sheet.row_values(rowno)[-8:]))
        if sheet_name=="Contribution (value added)":
            for rowno in range(109,117): print("FULL CONTRIBUTION ROW",rowno+1,repr(sheet.row_values(rowno)))
        if sheet_name=="Growth accounting (value added)":
            for rowno in range(sheet.nrows): print("FULL GROWTH ROW",rowno+1,repr(sheet.row_values(rowno)))
