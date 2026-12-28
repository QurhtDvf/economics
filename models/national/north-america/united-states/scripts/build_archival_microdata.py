#!/usr/bin/env python3
"""Validate colonial archival microdata and create a conservative GDP bridge.

No observations are fabricated. Empty transcription templates yield empty
outputs. Estate asset transfers/appraisals and imported cargo are not GDP.
"""
from __future__ import annotations
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"

SCHEMA = {
    "virginia_county_tithable_register.csv": [
        "record_id","county","year_start","year_end","record_title","record_unit",
        "repository","call_number_or_identifier","known_coverage","source_url",
        "scan_access","transcription_status","quantitative_rows_transcribed","notes"],
    "south_carolina_plantation_ledger_entries.csv": [
        "entry_id","source_id","year","estate_or_plantation","account_name","entry_type",
        "commodity_or_service","quantity","unit","unit_price","amount","currency",
        "person_count","legal_status_category","work_days","enslaved_person_days",
        "intermediate_input_flag","capital_asset_flag","transaction_direction",
        "page_or_folio","transcription_status","transcriber_note"],
    "new_york_naval_office_entries.csv": [
        "entry_id","source_id","entry_date","year","port","ship_name","master","owner",
        "home_port","last_port","destination","entry_or_clearance","tonnage","guns",
        "crew_count","cargo_description","commodity","quantity","unit","declared_value",
        "currency","enslaved_persons_count","indentured_servants_count",
        "arrival_or_departure","transcription_status","folio_or_reel","page_or_folio","notes"],
}

def read(name):
    path = DATA / name
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write(name, rows, fields):
    with (DATA / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

def number(value, default=0.0):
    if value is None or str(value).strip() == "":
        return default
    return float(str(value).replace(",", ""))

def validate():
    counts = {}
    for name, fields in SCHEMA.items():
        rows = read(name)
        if rows and not set(fields).issubset(rows[0]):
            raise ValueError(f"Schema mismatch in {name}")
        ids = [r["entry_id"] if "entry_id" in r else r["record_id"] for r in rows]
        if len(ids) != len(set(ids)):
            raise ValueError(f"Duplicate record ID in {name}")
        counts[name] = len(rows)
    flow_rows = read("colonial_new_york_slave_trade_flows.csv")
    years = [r["year"] for r in flow_rows]
    if len(years) != len(set(years)):
        raise ValueError("Duplicate year in New York published slave-trade flow series")
    for r in flow_rows:
        if not r["enslaved_persons_imported_total"].strip() or not r["source_url"].startswith("https://"):
            raise ValueError("New York flow rows require a reported total and source URL")
        if r["data_class"] != "published_aggregate_series_not_original_naval_office_manifest":
            raise ValueError("New York flow data class must preserve its published-aggregate provenance")
    counts["colonial_new_york_slave_trade_flows.csv"] = len(flow_rows)
    return counts

def build_gdp_bridge():
    ledger = read("south_carolina_plantation_ledger_entries.csv")
    grouped = {}
    for r in ledger:
        if r.get("transcription_status") not in ("transcribed","verified_transcription"):
            continue
        if not r.get("year") or not r.get("amount"):
            continue
        key = (int(r["year"]), "South Carolina", r["source_id"], r["estate_or_plantation"])
        z = grouped.setdefault(key, {"output":0.0,"inputs":0.0,"labor_days":0.0,"enslaved_days":0.0,
                                     "capital_excluded":0.0,"flow_excluded":0.0,"currency":r.get("currency",""),
                                     "records":0})
        typ = r.get("entry_type","")
        amount = number(r["amount"])
        if typ in ("crop_sale","production_output","service_output"):
            z["output"] += amount
        elif typ in ("intermediate_input_purchase","fuel_input","material_input"):
            z["inputs"] += amount
        elif typ in ("asset_appraisal","enslaved_person_appraisal","land_sale","capital_asset_transfer"):
            z["capital_excluded"] += amount
        elif typ in ("imported_cargo","reexport","cargo_value"):
            z["flow_excluded"] += amount
        z["labor_days"] += number(r.get("work_days"))
        z["enslaved_days"] += number(r.get("enslaved_person_days"))
        z["records"] += 1
    out=[]
    for (year,colony,source,estate),z in sorted(grouped.items()):
        va=z["output"]-z["inputs"]
        out.append({
            "year":year,"colony":colony,"source_id":source,"source_record_id":estate,
            "sector":"plantation_agriculture","output_value_local":round(z["output"],2),
            "intermediate_inputs_local":round(z["inputs"],2),
            "gross_value_added_local":round(va,2),"currency":z["currency"],
            "price_year":"historical_nominal_unadjusted","labour_person_days":round(z["labor_days"],2),
            "enslaved_labour_person_days":round(z["enslaved_days"],2),
            "capital_asset_transfer_excluded":round(z["capital_excluded"],2),
            "trade_flow_value_excluded":round(z["flow_excluded"],2),
            "coverage_weight":"","data_class":"transcribed_estate_account",
            "model_use":"micro_sample_validation_not_colony_total",
            "notes":"Estate sample only; nominal accounts require commodity price/deflator and coverage adjustment before colony GDP use."
        })
    fields=list(SCHEMA["south_carolina_plantation_ledger_entries.csv"])
    bridge_fields=["year","colony","source_id","source_record_id","sector","output_value_local",
        "intermediate_inputs_local","gross_value_added_local","currency","price_year",
        "labour_person_days","enslaved_labour_person_days","capital_asset_transfer_excluded",
        "trade_flow_value_excluded","coverage_weight","data_class","model_use","notes"]
    write("colonial_archival_gdp_value_added_bridge.csv",out,bridge_fields)
    return len(out)

def main():
    counts=validate()
    bridge_rows=build_gdp_bridge()
    return {"validated_source_rows":counts,"gdp_value_added_bridge_rows":bridge_rows,"new_york_slave_trade_flow_observations":counts["colonial_new_york_slave_trade_flows.csv"]}

if __name__ == "__main__":
    print(main())
