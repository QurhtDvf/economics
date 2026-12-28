#!/usr/bin/env python3
"""Extract source workbook sheets into loss-minimizing CSV tables for review.

This stage does not infer economic meanings from cell positions. It preserves
sheet names, row numbers and raw cell values so table mappings can be audited.
"""
import csv, json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"historical"
RAW=DATA/"raw"
OUT=DATA/"research_tables"

def safe_name(value):
    return re.sub(r"[^A-Za-z0-9_.-]+","_",str(value)).strip("_.")[:90] or "sheet"

def extract_xlsx(path):
    from openpyxl import load_workbook
    wb=load_workbook(path,read_only=True,data_only=True)
    for ws in wb.worksheets:
        yield ws.title, ws.iter_rows(values_only=True), ws.max_row, ws.max_column
    wb.close()

def extract_xls(path):
    import xlrd
    wb=xlrd.open_workbook(path,on_demand=True)
    for ws in wb.sheets():
        yield ws.name, (ws.row_values(i) for i in range(ws.nrows)), ws.nrows, ws.ncols
    wb.release_resources()

def main():
    inventory_path=DATA/"research_workbook_inventory.json"
    if not inventory_path.exists():
        raise SystemExit("Run ingest_historical_data.py before workbook extraction")
    inventory=json.loads(inventory_path.read_text(encoding="utf-8"))
    report=[]
    for item in inventory:
        if item.get("download_status")!="downloaded":
            report.append({**item,"extraction_status":"skipped_download_failed"})
            continue
        path=ROOT/item["local_file"]
        try:
            sheets=extract_xlsx(path) if path.suffix.lower()==".xlsx" else extract_xls(path)
            count=0; sheet_meta=[]
            for title, rows, nrows, ncols in sheets:
                dest=OUT/item["id"]/(safe_name(title)+".csv")
                dest.parent.mkdir(parents=True,exist_ok=True)
                nonempty=0
                with dest.open("w",encoding="utf-8-sig",newline="") as f:
                    writer=csv.writer(f)
                    writer.writerow(["_source_row"]+[f"col_{i+1}" for i in range(ncols)])
                    for idx,row in enumerate(rows,1):
                        vals=list(row)
                        if not any(v is not None and str(v).strip() for v in vals):
                            continue
                        writer.writerow([idx]+vals)
                        nonempty+=1
                count+=nonempty
                sheet_meta.append({"sheet":title,"rows":nrows,"columns":ncols,"nonempty_rows":nonempty,"csv":str(dest.relative_to(ROOT))})
            report.append({**item,"extraction_status":"extracted","nonempty_rows":count,"sheets":sheet_meta})
        except Exception as exc:
            report.append({**item,"extraction_status":"failed","error":str(exc)})
            print(f"ERROR extracting {item['id']}: {exc}",file=sys.stderr)
    (DATA/"research_table_inventory.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    ok=sum(x.get("extraction_status")=="extracted" for x in report)
    print(f"Extracted {ok}/{len(report)} workbooks; detailed sheet CSVs: {OUT}")

if __name__=="__main__":
    main()
