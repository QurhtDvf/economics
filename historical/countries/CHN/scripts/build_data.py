#!/usr/bin/env python3
"""Build a provenance-preserving long-run China macroeconomic archive.

Sources:
- Maddison Project Database 2023, Full data sheet (China, CHN).
- Penn World Table 11.0, Data sheet (China, CHN).
- National Bureau of Statistics of China, final verification of 2025 GDP,
  published 2026-12-28.

The historical MPD and modern PWT price bases are deliberately kept in
separate columns. MPD's sparse pre-modern estimates are log-linearly
interpolated only between published non-missing anchors; no extrapolation
is performed. Every generated annual row carries an explicit data class.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import shutil
import sys
import time
import urllib.parse
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
USER_AGENT = "economics-china-historical-series/1.0"
DATASETS = {
    "mpd2023_web.xlsx": {
        "url": "https://dataverse.nl/api/access/datafile/421302",
        "sheet": "Full data",
        "source": "Maddison Project Database 2023",
        "sha1": "1480521f602fbd5df64e108867ac971caa00ed1a",
    },
    "pwt110.xlsx": {
        "url": "https://dataverse.nl/api/access/datafile/554105",
        "sheet": "Data",
        "source": "Penn World Table 11.0",
        "sha1": None,
    },
}
PWT_COLUMNS = [
    "countrycode", "country", "year", "rgdpna", "rgdpo", "rgdpe",
    "rnna", "rkna", "pop", "emp", "avh", "hc", "delta", "labsh",
    "csh_i", "rtfpna",
]
NBS_RELEASES = [
    {
        "year": 2023, "gdp_current_price_100m_cny": 1294272,
        "real_gdp_growth_percent": "", "population_10k": 140967,
        "employment_10k": 74041, "fixed_asset_investment_100m_cny": "", "release_date": "2024-12-27",
        "classification": "official_census_revised_gdp",
        "source_id": "NBS_2023_GDP_FIFTH_CENSUS_REVISION_2024-12-27",
        "source_url": "https://www.stats.gov.cn/english/PressRelease/202412/t20241231_1958128.html; https://www.stats.gov.cn/english/PressRelease/202402/t20240228_1947918.html",
    },
    {
        "year": 2024, "gdp_current_price_100m_cny": 1348066,
        "real_gdp_growth_percent": 5.0, "population_10k": 140828,
        "employment_10k": 73439, "fixed_asset_investment_100m_cny": 520916, "release_date": "2025-12-26",
        "classification": "official_final_verification",
        "source_id": "NBS_2024_GDP_FINAL_2025-12-26",
        "source_url": "https://www.stats.gov.cn/english/PressRelease/202512/t20251230_1962210.html",
    },
    {
        "year": 2025, "gdp_current_price_100m_cny": 1400573,
        "real_gdp_growth_percent": 5.0, "population_10k": 140489,
        "employment_10k": 72504, "fixed_asset_investment_100m_cny": 491109, "release_date": "2026-12-28",
        "classification": "official_final_verification",
        "source_id": "NBS_2025_GDP_FINAL_2026-12-28",
        "source_url": "https://www.stats.gov.cn/sj/zxfb/202612/t20261228_1966164.html",
    },
]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def sha1(path: Path) -> str:
    h = hashlib.sha1()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def resolve_dataverse(url: str) -> str:
    opener = urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    try:
        with opener.open(req, timeout=90) as response:
            return response.headers.get("Location") or url
    except urllib.error.HTTPError as exc:
        location = exc.headers.get("Location")
        if location:
            return location
        raise

def download_sources() -> dict:
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for filename, spec in DATASETS.items():
        target = RAW / filename
        if not target.exists():
            url = resolve_dataverse(spec["url"])
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            tmp = target.with_suffix(target.suffix + ".part")
            with urllib.request.urlopen(req, timeout=600) as response, tmp.open("wb") as out:
                shutil.copyfileobj(response, out)
            if tmp.stat().st_size < 100_000:
                tmp.unlink(missing_ok=True)
                raise RuntimeError(f"{filename}: download is unexpectedly small")
            tmp.replace(target)
        if target.read_bytes()[:2] != b"PK":
            raise RuntimeError(f"{filename}: downloaded file is not an XLSX/ZIP workbook")
        actual_sha1 = sha1(target)
        if spec["sha1"] and actual_sha1.lower() != spec["sha1"].lower():
            raise RuntimeError(f"{filename}: SHA-1 mismatch: {actual_sha1}")
        manifest[filename] = {
            "source": spec["source"],
            "url": spec["url"],
            "sheet": spec["sheet"],
            "bytes": target.stat().st_size,
            "sha256": sha256(target),
            "sha1": actual_sha1,
            "retrieved_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
    return manifest

def as_text(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()

def load_country_rows(path: Path, sheet_name: str) -> tuple[list[str], list[dict]]:
    wb = load_workbook(path, read_only=True, data_only=True)
    if sheet_name not in wb.sheetnames:
        raise RuntimeError(f"{path.name}: sheet {sheet_name!r} not found; sheets={wb.sheetnames}")
    ws = wb[sheet_name]
    header_row = None
    headers = []
    for row in ws.iter_rows(min_row=1, max_row=25, values_only=True):
        vals = [as_text(v) for v in row]
        normalized = [v.lower().replace(" ", "").replace("_", "") for v in vals]
        if "countrycode" in normalized and "year" in normalized:
            header_row = normalized.index("countrycode")
            headers = vals
            break
    if not headers:
        raise RuntimeError(f"{path.name}: could not locate countrycode/year header")
    rows = []
    header_map = {h.strip(): i for i, h in enumerate(headers) if h.strip()}
    cc_idx = next(i for i, h in enumerate(headers) if h.lower().replace(" ", "").replace("_", "") == "countrycode")
    year_idx = next(i for i, h in enumerate(headers) if h.lower().replace(" ", "").replace("_", "") == "year")
    start_row = 1
    for n, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if n <= start_row:
            continue
        vals = list(row)
        if cc_idx >= len(vals) or year_idx >= len(vals):
            continue
        if as_text(vals[cc_idx]).upper() != "CHN":
            continue
        item = {}
        for h, i in header_map.items():
            item[h] = as_text(vals[i]) if i < len(vals) else ""
        if item.get("year", ""):
            rows.append(item)
    wb.close()
    return headers, rows

def export_mpd_sources(path: Path) -> int:
    wb = load_workbook(path, read_only=True, data_only=True)
    if "Sources" not in wb.sheetnames:
        wb.close()
        raise RuntimeError("MPD 2023 workbook has no Sources sheet; country-paper attribution cannot be audited")
    ws = wb["Sources"]
    raw = list(ws.iter_rows(values_only=True))
    header_index = 0
    for i, row in enumerate(raw[:15]):
        cells = [as_text(v).lower().replace(" ", "").replace("_", "") for v in row]
        if any(x in cells for x in ("country", "countrycode", "source", "reference", "author")):
            header_index = i
            break
    raw_headers = [as_text(v) for v in raw[header_index]]
    headers = []
    seen = {}
    for i, value in enumerate(raw_headers):
        name = value or f"column_{i+1}"
        seen[name] = seen.get(name, 0) + 1
        headers.append(name if seen[name] == 1 else f"{name}_{seen[name]}")
    rows = []
    for row in raw[header_index+1:]:
        values = [as_text(v) for v in row]
        if any(values):
            rows.append({h: values[i] if i < len(values) else "" for i, h in enumerate(headers)})
    wb.close()
    write_csv(DATA / "historical" / "mpd2023_sources.csv", headers, rows)
    return len(rows)

def number(value):
    if value is None or value == "":
        return None
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None

def write_csv(path: Path, fieldnames: list[str], rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

def interpolate_log(anchors: list[tuple[int, float]], year: int):
    if not anchors:
        return None, "missing"
    for y, v in anchors:
        if y == year:
            return v, "published_estimate"
    left = None
    right = None
    for point in anchors:
        if point[0] < year:
            left = point
        elif point[0] > year:
            right = point
            break
    if left is None or right is None:
        return None, "outside_anchor_range"
    y0, v0 = left
    y1, v1 = right
    if v0 <= 0 or v1 <= 0:
        return None, "nonpositive_anchor"
    fraction = (year - y0) / (y1 - y0)
    return math.exp(math.log(v0) + fraction * (math.log(v1) - math.log(v0))), "log_linear_interpolation"

def fmt(value):
    if value is None:
        return ""
    return f"{value:.10g}"

def fetch_nbs_annual_series(indicator_code: str) -> list[dict]:
    """Fetch an annual national series from the NBS National Data EasyQuery API."""
    params = {
        "m": "QueryData",
        "dbcode": "hgnd",
        "rowcode": "sj",
        "colcode": "zb",
        "wds": "[]",
        "dfwds": json.dumps([{"wdcode": "zb", "valuecode": indicator_code}], ensure_ascii=False, separators=(",", ":")),
        "k1": str(int(time.time() * 1000)),
        "h": "1",
    }
    url = "https://data.stats.gov.cn/easyquery.htm?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Referer": "https://data.stats.gov.cn/",
        "Accept": "application/json, text/javascript, */*; q=0.01",
    })
    with urllib.request.urlopen(req, timeout=120) as response:
        payload = json.loads(response.read().decode("utf-8-sig"))
    result = payload.get("returndata", {})
    nodes = result.get("datanodes", []) if isinstance(result, dict) else []
    rows = []
    for node in nodes:
        data = node.get("data", {})
        if not data.get("hasdata"):
            continue
        time_node = next((w for w in node.get("wds", []) if w.get("wdcode") == "sj"), None)
        if not time_node:
            continue
        match = __import__("re").search(r"(?:19|20)\\d{2}", str(time_node.get("valuecode", "")))
        value = number(data.get("data"))
        if match and value is not None:
            rows.append({
                "year": int(match.group(0)),
                "value": fmt(value),
                "indicator_code": indicator_code,
                "source": "National Bureau of Statistics of China, National Data EasyQuery (hgnd)",
                "source_url": "https://data.stats.gov.cn/easyquery.htm",
                "retrieved_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            })
    unique = {r["year"]: r for r in rows}
    if len(unique) < 20:
        raise RuntimeError(
            f"NBS EasyQuery indicator {indicator_code} returned only {len(unique)} annual observations; "
            "refusing to present a short or malformed response as a historical series."
        )
    return [unique[y] for y in sorted(unique)]

def main():
    source_manifest = download_sources()
    nbs_historical_gdp = fetch_nbs_annual_series("A020102")
    nbs_historical_by_year = {r["year"]: r for r in nbs_historical_gdp}
    # Replace the latest API observations with the NBS revised/final-verified releases.
    for release in NBS_RELEASES:
        if release.get("gdp_current_price_100m_cny"):
            nbs_historical_by_year[release["year"]] = {
                "year": release["year"], "value": str(release["gdp_current_price_100m_cny"]),
                "indicator_code": "NBS_OFFICIAL_RELEASE", "source": "NBS revised/final-verified GDP release",
                "source_url": release.get("source_url", ""), "retrieved_at": release["release_date"],
            }
    nbs_historical_gdp = [nbs_historical_by_year[y] for y in sorted(nbs_historical_by_year)]

    mpd_source_rows = export_mpd_sources(RAW / "mpd2023_web.xlsx")
    mpd_headers, mpd_all = load_country_rows(RAW / "mpd2023_web.xlsx", "Full data")
    if not mpd_all:
        raise RuntimeError("Maddison workbook contains no CHN rows")
    mpd_fields = ["countrycode", "country", "region", "year", "gdppc", "pop"]
    mpd_rows = []
    for row in mpd_all:
        mpd_rows.append({k: row.get(k, "") for k in mpd_fields})
    mpd_rows.sort(key=lambda r: int(float(r["year"])))
    write_csv(DATA / "historical" / "mpd2023_china.csv", mpd_fields, mpd_rows)

    pwt_headers, pwt_all = load_country_rows(RAW / "pwt110.xlsx", "Data")
    if not pwt_all:
        raise RuntimeError("PWT workbook contains no CHN rows")
    available = [c for c in PWT_COLUMNS if c in pwt_headers]
    if "year" not in available or "countrycode" not in available:
        raise RuntimeError(f"PWT columns missing required identifiers: {pwt_headers[:20]}")
    pwt_rows = [{k: row.get(k, "") for k in available} for row in pwt_all]
    pwt_rows.sort(key=lambda r: int(float(r["year"])))
    write_csv(DATA / "historical" / "pwt110_china.csv", available, pwt_rows)

    gdppc_anchors = sorted(
        (int(float(r["year"])), number(r.get("gdppc"))) for r in mpd_rows
        if number(r.get("gdppc")) is not None
    )
    pop_anchors = sorted(
        (int(float(r["year"])), number(r.get("pop"))) for r in mpd_rows
        if number(r.get("pop")) is not None
    )
    pwt_by_year = {int(float(r["year"])): r for r in pwt_rows if number(r.get("rgdpna")) is not None}
    mpd_by_year = {int(float(r["year"])): r for r in mpd_rows}
    years = range(1, max([max(r["year"] for r in NBS_RELEASES), *pwt_by_year.keys(), *mpd_by_year.keys()]) + 1)
    annual = []
    for year in years:
        out = {
            "year": year,
            "mpd_gdp_per_capita_2011_usd": "",
            "mpd_gdp_per_capita_class": "",
            "mpd_population_thousand": "",
            "mpd_population_class": "",
            "mpd_real_gdp_million_2011_usd": "",
            "pwt_rgdpna_million_2021_usd": "",
            "pwt_rnna_million_2021_usd": "",
            "pwt_rkna_capital_services_index": "",
            "pwt_pop_million": "",
            "pwt_emp_million": "",
            "pwt_avh_hours": "",
            "pwt_hc_index": "",
            "pwt_delta": "",
            "pwt_labsh": "",
            "pwt_csh_i": "",
            "data_class": "no_observation",
            "gdp_source": "",
            "population_source": "",
            "capital_source": "",
        }
        if year <= 1950:
            pc, pc_class = interpolate_log(gdppc_anchors, year)
            pop, pop_class = interpolate_log(pop_anchors, year)
            if pc is not None:
                out["mpd_gdp_per_capita_2011_usd"] = fmt(pc)
                out["mpd_gdp_per_capita_class"] = pc_class
            if pop is not None:
                out["mpd_population_thousand"] = fmt(pop)
                out["mpd_population_class"] = pop_class
            if pop is not None:
                out["population_source"] = "MPD2023:pop"
            if pc is not None:
                out["gdp_source"] = "MPD2023:gdppc*pop"
            if pc is not None and pop is not None:
                out["mpd_real_gdp_million_2011_usd"] = fmt(pc * pop / 1000.0)
                out["data_class"] = "mpd2023_published_estimate" if pc_class == "published_estimate" and pop_class == "published_estimate" else "mpd2023_log_interpolated"
            elif pop is not None:
                out["data_class"] = "mpd2023_population_estimate" if pop_class == "published_estimate" else "mpd2023_population_log_interpolated"
            elif pc is not None:
                out["data_class"] = "mpd2023_gdppc_estimate" if pc_class == "published_estimate" else "mpd2023_gdppc_log_interpolated"
        if year in pwt_by_year:
            r = pwt_by_year[year]
            mapping = {
                "pwt_rgdpna_million_2021_usd": "rgdpna",
                "pwt_rnna_million_2021_usd": "rnna",
                "pwt_rkna_capital_services_index": "rkna",
                "pwt_pop_million": "pop",
                "pwt_emp_million": "emp",
                "pwt_avh_hours": "avh",
                "pwt_hc_index": "hc",
                "pwt_delta": "delta",
                "pwt_labsh": "labsh",
                "pwt_csh_i": "csh_i",
            }
            for dest, src in mapping.items():
                out[dest] = r.get(src, "")
            out["data_class"] = "pwt110_published_estimate"
            out["gdp_source"] = "PWT11:rgdpna"
            out["population_source"] = "PWT11:pop"
            out["capital_source"] = "PWT11:rnna"
            # Preserve MPD historical estimates alongside PWT observations.
            # They are separate source series and are never numerically spliced.
        annual.append(out)

    nbs_fields = [
        "year", "gdp_current_price_100m_cny", "real_gdp_growth_percent",
        "population_10k", "employment_10k", "fixed_asset_investment_100m_cny", "release_date",
        "classification", "source_id", "source_url",
    ]
    write_csv(DATA / "historical" / "nbs_official_annual.csv", nbs_fields, NBS_RELEASES)

    # Attach NBS observations to the annual panel without overwriting PWT or MPD.
    nbs_by_year = {r["year"]: r for r in NBS_RELEASES}
    for row in annual:
        nbs = nbs_by_year.get(row["year"])
        row["nbs_gdp_current_100m_cny"] = nbs.get("gdp_current_price_100m_cny", "") if nbs else ""
        row["nbs_real_gdp_growth_percent"] = nbs.get("real_gdp_growth_percent", "") if nbs else ""
        row["nbs_population_10k_persons"] = nbs.get("population_10k", "") if nbs else ""
        row["nbs_employment_10k_persons"] = nbs.get("employment_10k", "") if nbs else ""
        row["nbs_fixed_asset_investment_100m_cny"] = nbs.get("fixed_asset_investment_100m_cny", "") if nbs else ""
        row["nbs_observation_class"] = nbs.get("classification", "") if nbs else ""
        row["nbs_source_id"] = nbs.get("source_id", "") if nbs else ""
        row["nbs_source_url"] = nbs.get("source_url", "") if nbs else ""
        # Preferred series are source-labelled; nominal NBS GDP is not compared
        # directly with PWT constant-price GDP or MPD international-dollar GDP.
        row["official_nominal_gdp_source"] = "NBS" if nbs and nbs.get("gdp_current_price_100m_cny") else ""
        row["official_population_source"] = "NBS" if nbs and nbs.get("population_10k") else ""
        row["official_employment_source"] = "NBS" if nbs and nbs.get("employment_10k") else ""
        row["official_fixed_asset_investment_source"] = "NBS" if nbs and nbs.get("fixed_asset_investment_100m_cny") else ""
    annual_fields = list(annual[0].keys())
    write_csv(DATA / "derived" / "china_long_run_annual.csv", annual_fields, annual)

    summary = {
        "country": "CHN",
        "country_name": "China",
        "built_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mpd_rows": len(mpd_rows),
        "mpd_sources_rows": mpd_source_rows,
        "mpd_gdppc_values": sum(number(r.get("gdppc")) is not None for r in mpd_rows),
        "mpd_population_values": sum(number(r.get("pop")) is not None for r in mpd_rows),
        "pwt_rows": len(pwt_rows),
        "pwt_year_min": min(int(float(r["year"])) for r in pwt_rows if number(r.get("rgdpna")) is not None),
        "pwt_year_max": max(int(float(r["year"])) for r in pwt_rows if number(r.get("rgdpna")) is not None),
        "annual_rows": len(annual),
        "annual_year_min": annual[0]["year"],
        "annual_year_max": annual[-1]["year"],
        "capital_stock_source": "PWT 11.0 rnna (capital stock); rkna is retained as the capital-services index.",
        "interpolation": "Log-linear between non-missing MPD 2023 anchors; no extrapolation.",
        "official_statistics": {
            "source": "National Bureau of Statistics of China",
            "GDP": "NBS annual current-price GDP series from 1952 onward via the official National Data API; latest 2023-2025 values replaced by the Fifth National Economic Census revision and final-verified NBS releases. Kept in current-price RMB, not spliced into PWT constant-price GDP.",
            "population_employment": "Official year-end population and employment for 2023-2025; separately labelled in the annual panel.",
            "fixed_asset_investment": "NBS total fixed-asset investment for 2024-2025, stored separately from national-accounts gross fixed capital formation; the two concepts are not interchangeable.",
            "coverage_warning": "Historical GDP is a complete NBS annual series where the API returns data; population, employment and investment remain a partial official overlay and must not be treated as complete historical series.",
        },
        "source_files": source_manifest,
    }
    (DATA / "metadata").mkdir(parents=True, exist_ok=True)
    (DATA / "metadata" / "build_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    output_files = [
        DATA / "historical" / "mpd2023_china.csv",
        DATA / "historical" / "mpd2023_sources.csv",
        DATA / "historical" / "pwt110_china.csv",
        DATA / "historical" / "nbs_official_annual.csv",\n        DATA / "historical" / "nbs_historical_gdp.csv",
        DATA / "derived" / "china_long_run_annual.csv",
        DATA / "metadata" / "build_summary.json",
    ]
    manifest = {
        "country": "CHN",
        "generated_at": summary["built_at"],
        "method": "Original source workbooks retained; country extracts and annual bridge generated by build_data.py.",
        "files": {
            str(p.relative_to(DATA)): {
                "bytes": p.stat().st_size,
                "sha256": sha256(p),
                "rows": max(0, sum(1 for _ in p.open(encoding="utf-8")) - 1) if p.suffix == ".csv" else None,
            }
            for p in output_files
        },
    }
    (DATA / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Generated {len(output_files)} outputs; annual panel {annual[0]['year']}–{annual[-1]['year']}.")

if __name__ == "__main__":
    main()
