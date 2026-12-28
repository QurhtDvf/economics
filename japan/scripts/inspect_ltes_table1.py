from io import BytesIO
from urllib.request import Request,urlopen
# Temporary extraction diagnostic for the LTES appendix table.
import pdfplumber
URL="https://hermes-ir.lib.hit-u.ac.jp/hermes/ir/re/30392/DP19-001.pdf"
req=Request(URL,headers={"User-Agent":"QurhtDvf-economics-model/1.0"})
with urlopen(req,timeout=120) as response: payload=response.read()
with pdfplumber.open(BytesIO(payload)) as pdf:
    page=pdf.pages[24]
    print("PAGE",page.width,page.height)
    tables=page.extract_tables()
    print("TABLE_COUNT",len(tables))
    for ti,table in enumerate(tables):
        print("TABLE",ti,"ROWS",len(table),"COLS",max((len(r) for r in table),default=0))
        for row in table[:5]: print("HEAD",repr(row))
        for row in table[-5:]: print("TAIL",repr(row))
    text=page.extract_text(layout=False) or ""
    print("TEXT_START",text[:6000])
