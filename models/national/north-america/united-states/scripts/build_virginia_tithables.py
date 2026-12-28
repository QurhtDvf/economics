#!/usr/bin/env python3
"""Validate and summarize published transcriptions of Virginia colonial tithables.

The extracted observations are estate/parish samples, not county totals. This
script deliberately does not scale them to county or colony populations.
"""
from __future__ import annotations
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SOURCE = DATA / "virginia_tithable_observations.csv"
OUTPUT = DATA / "virginia_tithable_observation_summary.csv"

def read_rows():
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def build():
    rows = read_rows()
    required = {"observation_id", "year", "county_or_jurisdiction", "record_scope",
                "count_value", "source_class", "source_url", "model_eligibility"}
    if not rows or not required.issubset(rows[0]):
        raise ValueError("Virginia tithable observation schema is incomplete")
    ids = [r["observation_id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate observation_id in Virginia tithable observations")
    for r in rows:
        if r["count_value"] and int(r["count_value"]) < 0:
            raise ValueError(f"Negative count: {r['observation_id']}")
        if r["model_eligibility"] != "validation_only":
            raise ValueError("Sample tithables must not be promoted to population calibration")
        if not r["source_url"].startswith("https://"):
            raise ValueError(f"Missing source URL: {r['observation_id']}")
    output = []
    for r in rows:
        output.append({
            "observation_id": r["observation_id"],
            "year": r["year"],
            "county_or_jurisdiction": r["county_or_jurisdiction"],
            "subjurisdiction_or_estate": r["subjurisdiction_or_estate"],
            "record_scope": r["record_scope"],
            "count_value": r["count_value"],
            "count_unit": r["count_unit"],
            "legal_status_coverage": r["legal_status_coverage"],
            "source_class": r["source_class"],
            "transcription_status": r["transcription_status"],
            "model_eligibility": r["model_eligibility"],
            "source_id": r["source_id"],
            "source_url": r["source_url"],
            "note": r["source_note"],
        })
    with OUTPUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(output[0]))
        w.writeheader()
        w.writerows(output)
    return len(output)

if __name__ == "__main__":
    print(f"Virginia tithable observations validated: {build()}")
