"""Inspect the official RIETI JIP 2015 growth-accounting archive."""
from io import BytesIO
from urllib.request import Request,urlopen
from zipfile import ZipFile
import xlrd
URL="https://www.rieti.go.jp/en/database/JIP2015/data/4.zip"
req=Request(URL,headers={"User-Agent":"QurhtDvf-economics-model/1.0"})
with urlopen(req,timeout=120) as response: payload=response.read()
print("JIP2015 ZIP bytes",len(payload))
with ZipFile(BytesIO(payload)) as z:
    for name in z.namelist():
        print("ARCHIVE FILE",name)
        if name.lower().endswith(".xls"):
            book=xlrd.open_workbook(file_contents=z.read(name),on_demand=True)
            print("WORKBOOK",name,"SHEETS",book.sheet_names())
            for sheet in book.sheets():
                print("SHEET",sheet.name,"DIM",sheet.nrows,sheet.ncols)
                for rowno in (0,1,2,3,4,9,19,29,39,49,59,69,79,89,99):
                    if rowno<sheet.nrows:
                        print("ROW",rowno+1,repr(sheet.row_values(rowno)[:14]))
