"""Inspect the official RIETI JIP 2026 growth-accounting workbook schema."""
from io import BytesIO
from urllib.request import Request, urlopen
import openpyxl

URL = "https://www.rieti.go.jp/jp/database/JIP2026/data/jip2026_4.xlsx"
request = Request(URL, headers={"User-Agent": "QurhtDvf-economics-model/1.0"})
with urlopen(request, timeout=90) as response:
    payload = response.read()
print(f"JIP workbook bytes={len(payload)}")
book = openpyxl.load_workbook(BytesIO(payload), read_only=True, data_only=True)
print("SHEETS")
for name in book.sheetnames:
    ws = book[name]
    print(f"## {name} rows={ws.max_row} cols={ws.max_column}")
for name in book.sheetnames:
    ws = book[name]
    lname = name.lower()
    if any(token in lname for token in ("growth", "tfp", "成長会計", "生産要素別")):
        print(f"\nSHEET SAMPLE: {name}")
        for row in ws.iter_rows(min_row=1, max_row=min(12, ws.max_row), min_col=1, max_col=min(12, ws.max_column), values_only=True):
            print(repr(row))
