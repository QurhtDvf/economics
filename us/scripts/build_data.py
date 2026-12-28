#!/usr/bin/env python3
"""Download public FRED graph CSV series and build a provenance-preserving panel."""
from __future__ import annotations
import csv
import io
import json
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SERIES = ["GDPC1", "CPIAUCSL", "UNRATE", "FEDFUNDS", "POPTHM"]
COLONIAL_FILES = {
    "backcast_chesapeake_to_1675.xlsx": "https://gpih.ucdavis.edu/files/Backcast_Chesapeake_to_1675a.xlsx",
    "backcast_new_england_1650_1774.xlsx": "https://gpih.ucdavis.edu/files/Backcast_New_Eng_1774_to_1650d.xlsx",
    "colonial_income_1774_full_time.xlsx": "https://gpih.ucdavis.edu/files/American_incomes_1774j_full-time.xlsx",
    "income_1800_part_time.xlsx": "https://gpih.ucdavis.edu/files/1800_total_income_part-time.xlsx",
}
BASE = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"

def fetch_series(series: str) -> list[dict[str, str]]:
    response = requests.get(BASE.format(series=series), timeout=45)
    response.raise_for_status()
    reader = csv.DictReader(io.StringIO(response.text))
    rows = []
    for row in reader:
        date = row.get("observation_date") or row.get("DATE")
        value = row.get(series)
        if not date or not value or value in (".", ""):
            continue
        try:
            float(value)
        except ValueError:
            continue
        rows.append({"date": date, "series": series, "value": value})
    if not rows:
        raise RuntimeError(f"No observations returned for {series}")
    return rows

def fetch_colonial_workbooks() -> list[dict[str, str]]:
    """Preserve original research workbooks; do not silently turn them into annual GDP."""
    raw_dir = DATA / "raw" / "colonial"
    raw_dir.mkdir(parents=True, exist_ok=True)
    inventory = []
    for filename, url in COLONIAL_FILES.items():
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        if not response.content.startswith(b"PK"):
            raise RuntimeError(f"Unexpected non-XLSX response for {filename}")
        target = raw_dir / filename
        temp = target.with_suffix(target.suffix + ".tmp")
        temp.write_bytes(response.content)
        temp.replace(target)
        inventory.append({"file": f"raw/colonial/{filename}", "source_url": url,
                          "bytes": str(len(response.content)), "data_class": "research_source_workbook"})
        print(f"Colonial source: {filename}")
    return inventory

def main() -> None:
    colonial_inventory = fetch_colonial_workbooks()
    all_rows = []
    failures = []
    for series in SERIES:
        try:
            all_rows.extend(fetch_series(series))
            print(f"{series}: downloaded")
        except Exception as exc:
            failures.append(f"{series}: {exc}")
    if failures:
        raise RuntimeError("Data update aborted; existing panel was not replaced. " + "; ".join(failures))
    all_rows.sort(key=lambda x: (x["date"], x["series"]))
    target = DATA / "fred_observations.csv"
    temp = target.with_suffix(".csv.tmp")
    with temp.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "series", "value"])
        writer.writeheader()
        writer.writerows(all_rows)
    temp.replace(target)
    metadata_path = DATA / "series_metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata["generated_at_utc"] = datetime.now(timezone.utc).isoformat()
    metadata["observation_count"] = len(all_rows)
    metadata["colonial_source_workbooks"] = colonial_inventory
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(all_rows)} observations to {target}")

if __name__ == "__main__":
    main()
