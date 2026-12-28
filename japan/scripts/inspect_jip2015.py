"""Inspect the official RIETI JIP 2015 growth-accounting archive."""
from io import BytesIO
from urllib.request import Request,urlopen
from zipfile import ZipFile
import openpyxl
URL="https://www.rieti.go.jp/en/database/JIP2015/data/4.zip"
req=Request(URL,headers={"User-Agent":"QurhtDvf-economics-model/1.0"})
with urlopen(req,timeout=120) as response: payload=response.read()
print("JIP2015 ZIP bytes",len(payload))
with ZipFile(BytesIO(payload)) as z:
    for name in z.namelist():
        print("ARCHIVE FILE",name)
        if name.lower().endswith((".xlsx",".xlsm")):
            wb=openpyxl.load_workbook(BytesIO(z.read(name)),read_only=True,data_only=True)
            print("WORKBOOK",name,"SHEETS",wb.sheetnames)
            for sheet in wb.sheetnames:
                ws=wb[sheet]
                print("SHEET",sheet,"DIM",ws.max_row,ws.max_column)
                for rowno in (1,2,3,4,5,10,20,30,40):
                    if rowno<=ws.max_row:
                        row=next(ws.iter_rows(min_row=rowno,max_row=rowno,values_only=True))
                        print("ROW",rowno,repr(tuple(row[:14])))
