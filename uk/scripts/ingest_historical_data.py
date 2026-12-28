#!/usr/bin/env python3
"""Download and normalize UK historical macroeconomic source data.

This file is run by .github/workflows/uk-historical-data.yml on source changes.

The pipeline preserves source observations and their original units. It does not
interpolate missing years or silently splice incompatible territorial/price bases.
"""
from __future__ import annotations
import csv, datetime as dt, io, json, os, re, sys, time, urllib.request
from urllib.error import HTTPError, URLError
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "historical"
RAW = DATA / "raw"
SOURCES = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))
USER_AGENT = "notate-lab-economics-historical-data/1.0"

def download(url: str, dest: Path, attempts: int = 5, timeout: int = 120) -> bytes:
    """Download with conservative retry/backoff for public statistical endpoints."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    last_error = None
    for attempt in range(attempts):
        retry_delay=0
        req = urllib.request.Request(url, headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/csv,application/vnd.ms-excel,application/octet-stream,*/*",
            "Accept-Language": "en-GB,en;q=0.9",
            "Cache-Control": "no-cache"
        })
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                payload = response.read()
            if not payload:
                raise ValueError(f"Empty response from {url}")
            dest.write_bytes(payload)
            return payload
        except HTTPError as exc:
            last_error = exc
            if exc.code not in (408, 425, 429, 500, 502, 503, 504):
                raise
            retry_header=exc.headers.get("Retry-After") if exc.headers else None
            try:retry_delay=float(retry_header) if retry_header else 0
            except ValueError:retry_delay=0
            retry_delay=min(retry_delay,60)
        except (URLError, TimeoutError) as exc:
            last_error = exc
        if attempt + 1 < attempts:
            time.sleep(max(retry_delay, min(45, 5 * (2 ** attempt))))
    raise RuntimeError(f"Download failed after {attempts} attempts: {url}: {last_error}")
def read_csv_bytes(payload: bytes):
    text = payload.decode("utf-8-sig", errors="replace")
    return list(csv.DictReader(io.StringIO(text)))

def territory_for(year: int) -> str:
    if year == 1086:
        return "England (Domesday benchmark)"
    if year < 1707:
        return "England"
    if year <= 1800:
        return "Great Britain"
    if year <= 1920:
        return "United Kingdom of Great Britain and Ireland"
    if year == 1921:
        return "United Kingdom; partition transition"
    return "United Kingdom (post-partition)"

def territory_for_series(year: int, variable: str) -> str:
    label=(variable or "").lower()
    if "geographically consistent" in label:
        return "Geographically consistent England/UK composite (source-defined)"
    if "england" in label:
        return "England (source-defined)"
    if "great britain" in label or "britain" in label:
        return "Great Britain (source-defined)"
    if "united kingdom" in label or "uk gdp" in label or "uk population" in label:
        return "Great Britain (historical UK label)" if year < 1801 else territory_for(year)
    return territory_for(year)

def price_basis_for(variable: str, unit: str) -> str:
    label=(variable or "").lower()
    u=(unit or "").lower()
    if "nominal" in label or "current prices" in u:
        return "current prices"
    if "2013 prices" in u or "2013=100" in u:
        return "2013 prices / 2013 reference"
    if "1990 prices" in u or "kp90" in u:
        return "1990 prices"
    if "chained volume" in u or "cvm" in u:
        return "chained volume; reference basis as stated in unit"
    return ""

def write_rows(path: Path, rows, fields):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

def fetch_millennium():
    source = SOURCES["primary_historical"]
    result = {}
    for freq, url in source["urls"].items():
        payload = download(url, RAW / f"boe_millennium_{freq}.csv")
        rows = read_csv_bytes(payload)
        normalized = []
        for row in rows:
            try:
                year = int(float(row.get("year") or 0))
            except ValueError:
                continue
            value_text = (row.get("value") or "").strip()
            try:
                value = float(value_text.replace(",", "")) if value_text else ""
            except ValueError:
                value = ""
            period = row.get("period") or str(year)
            normalized.append({
                "period":period,"year":year,"frequency":freq,
                "variable_id":row.get("variable_id",""),
                "variable":row.get("variable",""),
                "value":value,"unit":row.get("unit",""),
                "territory":territory_for_series(year,row.get("variable","")),
                "price_basis":price_basis_for(row.get("variable",""),row.get("unit","")),
                "status":"reconstructed",
                "source_id":source["id"],
                "source_url":url,
                "method":"Bank of England Millennium dataset compilation; original source notes retained in source workbook."
            })
        result[freq] = normalized
        fields = ["period","year","frequency","variable_id","variable","value","unit","territory","price_basis","status","source_id","source_url","method"]
        write_rows(DATA / f"millennium_{freq}.csv", normalized, fields)
    return result

def parse_ons_csv(payload: bytes, series):
    text = payload.decode("utf-8-sig", errors="replace")
    rows = list(csv.reader(text.splitlines()))
    header_index = None
    for i, row in enumerate(rows[:30]):
        header = [cell.strip().lower() for cell in row]
        if any(x in header for x in ("year","date","period")) and "value" in header:
            header_index = i
            break
    if header_index is not None:
        header = [x.strip().lower() for x in rows[header_index]]
        period_col = next((i for i,x in enumerate(header) if x in ("period","date","year")), 0)
        value_col = next((i for i,x in enumerate(header) if x == "value"), len(header)-1)
        year_col = next((i for i,x in enumerate(header) if x == "year"), None)
        quarter_col = next((i for i,x in enumerate(header) if x in ("quarter","qtr")), None)
        month_col = next((i for i,x in enumerate(header) if x == "month"), None)
        data_rows = rows[header_index+1:]
    else:
        # ONS time-series CSV exports often contain metadata key/value rows,
        # followed directly by year,value or quarter,value rows without a header.
        data_start = next((i for i,row in enumerate(rows) if len(row)>=2 and re.match(r"^(18|19|20)\d{2}",row[0].strip())),None)
        if data_start is None:
            raise ValueError("Could not locate ONS period/value data rows")
        period_col, value_col, year_col, quarter_col, month_col = 0, 1, None, None, None
        data_rows = rows[data_start:]
    out = []
    for row in data_rows:
        if len(row) <= max(period_col,value_col):
            continue
        raw_period = row[period_col].strip()
        raw_year = row[year_col].strip() if year_col is not None and len(row)>year_col else raw_period
        match = re.search(r"(18|19|20)\d{2}", raw_year)
        if not match:
            continue
        year = int(match.group(0))
        period = raw_period
        if quarter_col is not None and len(row)>quarter_col and row[quarter_col].strip():
            q = row[quarter_col].strip().upper().replace("QUARTER","Q").replace(" ","")
            period = f"{year}-{q if q.startswith('Q') else 'Q'+q}"
        elif month_col is not None and len(row)>month_col and row[month_col].strip():
            period = f"{year}-{int(row[month_col].strip()):02d}"
        else:
            qm = re.search(r"Q([1-4])",raw_period.upper())
            mm = re.search(r"(?:-|/)(\d{1,2})$",raw_period)
            if qm:
                period=f"{year}-Q{qm.group(1)}"
            elif mm and series["frequency"]=="monthly":
                period=f"{year}-{int(mm.group(1)):02d}"
        raw = row[value_col].strip().replace(",","")
        if not raw or raw in (":","..","-"):
            continue
        try:
            value = float(raw)
        except ValueError:
            continue
        period_upper=period.upper()
        if re.search(r"Q[1-4]",period_upper):
            row_frequency="quarterly"
        elif re.search(r"\b(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\s*-\s*(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\b",period_upper):
            row_frequency="rolling_3_month"
        elif re.search(r"\b(?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\b",period_upper):
            row_frequency="monthly"
        elif re.search(r"-\d{2}$",period) and series["frequency"]=="monthly":
            row_frequency="monthly"
        else:
            row_frequency="annual"
        out.append({
            "period":period,"year":year,"frequency":row_frequency,
            "variable_id":series["id"],"variable":series["description"],
            "value":value,"unit":series["unit"],
            "territory":"United Kingdom (ONS statistical geography)",
            "price_basis":series["unit"],
            "status":"observed","source_id":"ons_"+series["cdid"].lower(),
            "source_url":series["url"],
            "method":"ONS published time-series download; latest available vintage at retrieval."
        })
    return out
def fetch_ons():
    result, failures, cached_series, fresh_series = [], [], [], []
    fast = os.getenv("UK_FAST_INGEST") == "1"
    for series in SOURCES["ons_series"]:
        dest = RAW / f"ons_{series['cdid'].lower()}.csv"
        url = "https://www.ons.gov.uk/generator?format=csv&uri=" + series["url"].split(".uk",1)[1]
        if fast and series["cdid"] in {"LF24","L2NC"}:
            failures.append({"series_id":series["id"],"cdid":series["cdid"],"url":url,"error":"Optional series skipped in fast recovery mode"})
            continue
        try:
            if fast and dest.exists() and dest.stat().st_size:
                payload = dest.read_bytes()
                mode = "cached"
            else:
                is_capital_series = series["cdid"] in {"MLR2","MLR3","CIHA"}
                payload = download(url,dest,attempts=3 if fast and is_capital_series else 1 if fast else 3,timeout=120 if is_capital_series else 25 if fast else 120)
                mode = "fresh"
            rows = parse_ons_csv(payload, series)
            if not rows:
                raise ValueError("No parseable observations in ONS response")
            result.extend(rows)
            (cached_series if mode=="cached" else fresh_series).append(series["cdid"])
            print(f"ONS {series['cdid']}: {len(rows)} observations ({mode})")
        except Exception as exc:
            failures.append({"series_id":series["id"],"cdid":series["cdid"],"url":url,"error":str(exc)})
            print(f"WARNING: ONS {series['cdid']} unavailable: {exc}",file=sys.stderr)
        time.sleep(1.0 if fast else 10.0)
    fields = ["period","year","frequency","variable_id","variable","value","unit","territory","price_basis","status","source_id","source_url","method"]
    write_rows(DATA / "ons_series.csv", result, fields)
    (DATA / "ons_download_status.json").write_text(json.dumps({"successful_series":len(SOURCES["ons_series"])-len(failures),"cached_series":cached_series,"fresh_series":fresh_series,"failed_series":failures,"mode":"fast_cached" if fast else "full_refresh"},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return result
def fetch_research_workbooks():
    """Keep the scholarly source workbooks byte-for-byte; no invented sheet mapping."""
    inventory = []
    for item in SOURCES["research_workbooks"]:
        dest = RAW / (item["id"] + "." + item["format"])
        try:
            payload = download(item["url"], dest)
            inventory.append({**item,"local_file":str(dest.relative_to(ROOT)),"bytes":len(payload),"download_status":"downloaded"})
        except Exception as exc:
            inventory.append({**item,"local_file":str(dest.relative_to(ROOT)),"download_status":"failed","error":str(exc)})
    (DATA / "research_workbook_inventory.json").write_text(json.dumps(inventory,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return inventory

def build_catalog(millennium, ons, workbooks):
    rows = []
    for freq, items in millennium.items():
        rows.extend(items)
    rows.extend(ons)
    fields = ["period","year","frequency","variable_id","variable","value","unit","territory","price_basis","status","source_id","source_url","method"]
    rows.sort(key=lambda r:(r["year"],r["frequency"],r["variable_id"]))
    write_rows(DATA / "observations_long.csv", rows, fields)
    coverage = {}
    for row in rows:
        key = row["variable_id"] + "__" + row["frequency"]
        entry = coverage.setdefault(key,{"variable":row["variable"],"unit":row["unit"],"frequency":row["frequency"],"first_year":row["year"],"last_year":row["year"],"observations":0,"statuses":set(),"sources":set()})
        entry["first_year"] = min(entry["first_year"],row["year"])
        entry["last_year"] = max(entry["last_year"],row["year"])
        entry["observations"] += 1
        entry["statuses"].add(row["status"])
        entry["sources"].add(row["source_id"])
    serial = {k:{**v,"statuses":sorted(v["statuses"]),"sources":sorted(v["sources"])} for k,v in sorted(coverage.items())}
    summary = {
        "generated_at_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
        "row_count":len(rows),"series_count":len(serial),
        "series":serial,
        "territorial_breaks":SOURCES["territorial_breaks"],
        "workbooks":workbooks,
        "warnings":[
            "1086 is a Domesday benchmark, not an annual GDP observation.",
            "The Millennium dataset is a compiled historical series; source-specific estimates are not equivalent to modern official observations.",
            "ONS series may overlap earlier estimates but must not be mechanically concatenated without checking units, seasonal adjustment, price basis and revisions.",
            "Research workbooks are preserved as source files; their detailed tables require series-level mapping before model calibration."
        ]
    }
    (DATA / "summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return summary

def main():
    DATA.mkdir(parents=True,exist_ok=True)
    millennium = fetch_millennium()
    ons = fetch_ons()
    workbooks = fetch_research_workbooks()
    summary = build_catalog(millennium,ons,workbooks)
    print(f"Imported {summary['row_count']} observations across {summary['series_count']} series.")
    print(f"Research workbooks downloaded: {sum(x['download_status']=='downloaded' for x in workbooks)}/{len(workbooks)}")
    print(f"Output: {DATA / 'observations_long.csv'}")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Historical data ingestion failed: {exc}",file=sys.stderr)
        raise
