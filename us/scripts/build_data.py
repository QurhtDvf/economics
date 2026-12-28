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

def main() -> None:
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
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(all_rows)} observations to {target}")

if __name__ == "__main__":
    main()
