"""Refresh JIP 2015 annual factor indices and period growth accounting."""
from __future__ import annotations
import csv
from io import BytesIO
from pathlib import Path
from urllib.request import Request,urlopen
from zipfile import ZipFile
import xlrd

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"historical"
INDEX_OUT=DATA/"factor_panel_jip2015_1970_2012.csv"
PERIOD_OUT=DATA/"jip2015_growth_accounting_periods.csv"
URL="https://www.rieti.go.jp/en/database/JIP2015/data/4.zip"
SOURCE="rieti_jip2015_macro_economy_excl_housing_unclassified"

def fetch_book():
    req=Request(URL,headers={"User-Agent":"QurhtDvf-economics-model/1.0"})
    with urlopen(req,timeout=120) as response: payload=response.read()
    with ZipFile(BytesIO(payload)) as archive:
        name=next(n for n in archive.namelist() if n.lower().endswith(".xls"))
        return xlrd.open_workbook(file_contents=archive.read(name),on_demand=True)

def annual_series(book,name):
    sheet=book.sheet_by_name(name)
    years=[int(v) for v in sheet.row_values(1)[2:] if isinstance(v,(int,float))]
    target=None
    for rowno in range(2,sheet.nrows):
        row=sheet.row_values(rowno)
        if row[0]==201 and isinstance(row[1],str) and "Macro economy (excluding housing and activities not elsewhere classified)" in row[1]:
            target=row
            break
    if target is None: raise RuntimeError(f"JIP 2015 macro aggregate missing in sheet {name}")
    return {year:target[i+2] for i,year in enumerate(years)}

def main():
    book=fetch_book()
    names=("L","MH","QL","K","K_T","QK")
    series={name:annual_series(book,name) for name in names}
    years=sorted(series["L"])
    if years!=list(range(1970,2013)):
        raise RuntimeError(f"Unexpected JIP 2015 annual factor coverage {years[0]}-{years[-1]}")
    rows=[]
    for year in years:
        row={"year":year}
        for name,key in (
            ("L","labour_input_index_2000_1"),
            ("MH","manhours_index_2000_1"),
            ("QL","labour_quality_index_2000_1"),
            ("K","capital_service_input_index_2000_1"),
            ("K_T","capital_stock_index_2000_1"),
            ("QK","capital_quality_index_2000_1"),
        ):
            value=series[name][year]
            if value in ("",None) or float(value)<=0:
                raise RuntimeError(f"Missing/non-positive {key} for {year}")
            row[key]=float(value)
        row["source_id"]=SOURCE
        row["quality_flag"]="published_annual_macro_aggregate_2000_base"
        rows.append(row)
    sheet=book.sheet_by_name("Growth accounting (value added)")
    title=sheet.cell_value(2,0)
    if "Macro economy (excluding housing and activities not elsewhere classified)" not in title:
        raise RuntimeError(f"Unexpected JIP 2015 growth accounting aggregate: {title}")
    periods=[str(v).replace("－","-") for v in sheet.row_values(3)[1:] if v not in ("",None)]
    metrics={
        "value_added_growth_pct":4,
        "labour_total_contribution_pp":5,
        "labour_hours_contribution_pp":6,
        "labour_quality_contribution_pp":7,
        "capital_total_contribution_pp":8,
        "capital_quantity_contribution_pp":9,
        "capital_quality_contribution_pp":10,
        "tfp_growth_pct":11,
    }
    period_rows=[]
    for j,period in enumerate(periods[:8],start=1):
        vals={key:float(sheet.cell_value(row,j))*100 for key,row in metrics.items()}
        residual=vals["value_added_growth_pct"]-vals["labour_total_contribution_pp"]-vals["capital_total_contribution_pp"]-vals["tfp_growth_pct"]
        if abs(residual)>.05: raise RuntimeError(f"JIP 2015 period accounting identity fails for {period}: {residual}")
        period_rows.append({"period":period,**vals,"accounting_residual_pp":residual,"source_id":SOURCE,"quality_flag":"published_period_average"})
    if len(period_rows)!=8 or period_rows[0]["period"]!="1970-75" or period_rows[4]["period"]!="1990-95":
        raise RuntimeError("Unexpected JIP 2015 growth accounting period structure")
    DATA.mkdir(parents=True,exist_ok=True)
    with INDEX_OUT.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    with PERIOD_OUT.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(period_rows[0]));writer.writeheader();writer.writerows(period_rows)
    print(f"Imported JIP 2015 annual factor indices: {years[0]}-{years[-1]} ({len(rows)} rows)")
    print(f"Imported JIP 2015 macro growth-accounting periods: {period_rows[0]['period']} to {period_rows[-1]['period']} ({len(period_rows)} periods)")

if __name__=="__main__":
    main()
