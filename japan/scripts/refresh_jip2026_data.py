"""Refresh JIP 2026 macro factor panel from RIETI's published workbook."""
from __future__ import annotations
import csv
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen
import openpyxl

ROOT=Path(__file__).resolve().parents[1]
OUTPUT=ROOT/"data"/"historical"/"factor_panel_jip.csv"
URL="https://www.rieti.go.jp/jp/database/JIP2026/data/jip2026_4.xlsx"
SOURCE="rieti_jip2026_macro_201_excl_housing_unclassified"

def download():
    req=Request(URL,headers={"User-Agent":"QurhtDvf-economics-model/1.0"})
    with urlopen(req,timeout=120) as response:
        return response.read()

def sheet_series(book,name):
    ws=book[name]
    header=next(ws.iter_rows(min_row=2,max_row=2,values_only=True))
    years=[int(v) for v in header[2:] if isinstance(v,(int,float))]
    target=None
    for row in ws.iter_rows(min_row=3,values_only=True):
        if row[0]==201 and isinstance(row[1],str) and "マクロ" in row[1]:
            target=row
            break
    if target is None:
        raise RuntimeError(f"Aggregate code 201 not found in JIP sheet {name}")
    values={}
    for i,year in enumerate(years,start=2):
        v=target[i] if i<len(target) else None
        values[year]=None if v is None else float(v)
    return values

def main():
    payload=download()
    book=openpyxl.load_workbook(BytesIO(payload),read_only=True,data_only=True)
    required=("V","L","H","LC","K","K_T","KC","Cv","V_G","VConH","VConLC","VConK_T","VConKC","TFPva")
    data={name:sheet_series(book,name) for name in required}
    years=sorted(data["V"])
    if not years or years[0]!=1994 or years[-1]<2023 or years!=list(range(1994,years[-1]+1)):
        raise RuntimeError(f"Unexpected JIP annual coverage: {years[0]}-{years[-1]}")
    rows=[]
    for year in years:
        val=lambda sheet: data[sheet][year]
        g=val("V_G")
        h=val("VConH")
        lq=val("VConLC")
        kt=val("VConK_T")
        kq=val("VConKC")
        tfp=val("TFPva")
        components=[h,lq,kt,kq,tfp]
        residual=None if g is None or any(x is None for x in components) else (g-sum(components))*100
        # Normalize the workbook share orientation to labour share > 0.5 for the macro aggregate.
        cv_raw=val("Cv")
        labour_share=cv_raw if cv_raw is not None and cv_raw >= 0.5 else (None if cv_raw is None else 1-cv_raw)
        if year in (1994,2022,2023): print("JIP_SHARE_CHECK",year,cv_raw,labour_share,1-labour_share if labour_share is not None else None)
        rows.append({
            "year":year,
            "real_value_added_million_yen_2015":val("V"),
            "labour_input_index_2015_1":val("L"),
            "manhours_index_2015_1":val("H"),
            "labour_quality_index_2015_1":val("LC"),
            "capital_input_index_2015_1":val("K"),
            "capital_stock_index_2015_1":val("K_T"),
            "capital_quality_index_2015_1":val("KC"),
            "labour_share":labour_share,
            "capital_share":None if labour_share is None else 1-labour_share,
            "value_added_growth_pct":None if g is None else g*100,
            "labour_hours_contribution_pp":None if h is None else h*100,
            "labour_quality_contribution_pp":None if lq is None else lq*100,
            "capital_stock_contribution_pp":None if kt is None else kt*100,
            "capital_quality_contribution_pp":None if kq is None else kq*100,
            "tfp_growth_pct":None if tfp is None else tfp*100,
            "accounting_residual_pp":residual,
            "source_id":SOURCE,
            "quality_flag":"published_macro_excluding_housing_unclassified",
        })
    if len(rows)!=len(years) or rows[0]["year"]!=1994 or rows[-1]["year"]<2023:
        raise RuntimeError("JIP panel failed coverage validation")
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    with OUTPUT.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Imported JIP 2026 aggregate factor panel: {rows[0]['year']}-{rows[-1]['year']} ({len(rows)} years); {len(payload)} bytes")

if __name__=="__main__":
    main()
