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
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from html.parser import HTMLParser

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
        # The 5.2% in the 2024 preliminary communiqué is superseded by the
        # revised 2025 Yearbook volume index (105.4); leave the release field blank.
        "real_gdp_growth_percent": "", "population_10k": 140967,
        "employment_10k": 74041, "fixed_asset_investment_total_100m_cny": 509708, "fixed_asset_investment_excluding_rural_100m_cny": 503036, "release_date": "2024-12-27",
        "classification": "official_census_revised_gdp",
        "source_id": "NBS_2023_GDP_FIFTH_CENSUS_REVISION_2024-12-27",
        "source_url": "https://www.stats.gov.cn/english/PressRelease/202412/t20241231_1958128.html; https://www.stats.gov.cn/english/PressRelease/202402/t20240228_1947918.html",
    },
    {
        "year": 2024, "gdp_current_price_100m_cny": 1348066,
        "real_gdp_growth_percent": 5.0, "population_10k": 140828,
        "employment_10k": 73439, "fixed_asset_investment_total_100m_cny": 520916, "fixed_asset_investment_excluding_rural_100m_cny": 514374, "release_date": "2025-12-26",
        "classification": "official_final_verification",
        "source_id": "NBS_2024_GDP_FINAL_2025-12-26",
        "source_url": "https://www.stats.gov.cn/sj/zxfb/202512/t20251226_1962144.html; https://www.stats.gov.cn/english/PressRelease/202502/t20250228_1958822.html",
    },
    {
        "year": 2025, "gdp_current_price_100m_cny": 1400573,
        "real_gdp_growth_percent": 5.0, "population_10k": 140489,
        "employment_10k": 72504, "fixed_asset_investment_total_100m_cny": 491109, "fixed_asset_investment_excluding_rural_100m_cny": 485186, "release_date": "2026-12-28",
        "classification": "official_final_verification",
        "source_id": "NBS_2025_GDP_FINAL_2026-12-28",
        "source_url": "https://www.stats.gov.cn/sj/zxfb/202612/t20261228_1966164.html; https://www.stats.gov.cn/english/PressRelease/202602/t20260228_1962661.html",
    },
]

NBS_FAI_RELEASES = [
    (2012, 364835, "https://www.stats.gov.cn/english/NewsEvents/201302/t20130222_26962.html"),
    (2013, 436528, "https://www.stats.gov.cn/english/PressRelease/201402/t20140224_515103.html"),
    (2014, 502005, "https://www.stats.gov.cn/english/PressRelease/201502/t20150228_687439.html"),
    (2015, 551590, "https://www.stats.gov.cn/english/PressRelease/201602/t20160229_1324019.html"),
    (2016, 596501, "https://www.stats.gov.cn/english/PressRelease/201702/t20170228_1467503.html"),
    (2017, 631684, "https://www.stats.gov.cn/english/PressRelease/201802/t20180228_1585666.html"),
    (2018, 635636, "https://www.stats.gov.cn/english/PressRelease/201901/t20190121_1645832.html"),
    (2019, 551478, "https://www.stats.gov.cn/english/PressRelease/202001/t20200117_1723398.html"),
    (2020, 518907, "https://www.stats.gov.cn/english/PressRelease/202102/t20210228_1814177.html"),
    (2021, 544547, "https://www.stats.gov.cn/english/PressRelease/202202/t20220227_1827963.html"),
    (2022, 572138, "https://www.stats.gov.cn/english/PressRelease/202302/t20230227_1918979.html"),
    (2023, 503036, "https://www.stats.gov.cn/english/PressRelease/202402/t20240228_1947918.html"),
    (2024, 514374, "https://www.stats.gov.cn/english/PressRelease/202502/t20250228_1958822.html"),
    (2025, 485186, "https://www.stats.gov.cn/english/PressRelease/202602/t20260228_1962661.html"),
]

class NBSHTMLTableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables = []
        self.table = None
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag == "table":
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            if self.table is not None and self.row:
                self.table.append(self.row)
            self.row = None
        elif tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.table = None

def urlopen_with_retries(req, timeout=120, attempts=5):
    last_error = None
    for attempt in range(attempts):
        try:
            return urllib.request.urlopen(req, timeout=timeout)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
            last_error = exc
            if attempt + 1 >= attempts:
                raise
            time.sleep(min(2 ** attempt, 16))
    raise last_error


def parse_nbs_html_series(url, value_index, target_year, minimum_value, year_index=0):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; economics-china-historical-data/1.0)",
        "Accept": "text/html,application/xhtml+xml",
    })
    with urlopen_with_retries(req, timeout=120) as response:
        html = response.read().decode("utf-8", "replace")
    parser = NBSHTMLTableParser()
    parser.feed(html)
    candidates = []
    for table in parser.tables:
        values = {}
        for row in table:
            if len(row) <= max(value_index, year_index):
                continue
            match = re.fullmatch(r"\s*(19\d{2}|20\d{2})\s*", row[year_index])
            if not match:
                continue
            value = number(row[value_index].replace(",", "").replace(" ", ""))
            if value is not None:
                values[int(match.group(1))] = value
        if values:
            candidates.append(values)
    levels = [x for x in candidates if x.get(target_year, 0) > minimum_value]
    if not levels:
        raise RuntimeError(f"NBS official HTML table has no annual level series for {target_year}: {url}")
    return max(levels, key=lambda x: x[target_year])

def build_nbs_population_employment_series():
    yearbook_employment_url = "https://www.stats.gov.cn/sj/ndsj/2009/html/E0403e.htm"
    yearbook_population_url = "https://www.stats.gov.cn/sj/ndsj/2012/html/D0301e.htm"
    sdds_url = "https://www.stats.gov.cn/english/Statisticaldata/nsdp/201508/t20150831_1238096.html"
    historical_employment = parse_nbs_html_series(yearbook_employment_url, value_index=2, target_year=2008, minimum_value=10000)
    historical_population = parse_nbs_html_series(yearbook_population_url, value_index=1, target_year=2011, minimum_value=100000)
    sdds_employment = parse_nbs_html_series(sdds_url, value_index=1, target_year=2025, minimum_value=10000)
    sdds_population = parse_nbs_html_series(sdds_url, value_index=2, target_year=2025, minimum_value=100000)

    employment_checks = {2023: 74041, 2024: 73439, 2025: 72504}
    population_checks = {2023: 140967, 2024: 140828, 2025: 140489}
    for year, expected in employment_checks.items():
        observed = sdds_employment.get(year)
        if observed is None or abs(observed - expected) / expected > 0.015:
            raise RuntimeError(f"NBS employment SDDS cross-check failed for {year}: observed={observed}, expected={expected}")
    for year, expected in population_checks.items():
        observed = sdds_population.get(year)
        if observed is None or abs(observed - expected) / expected > 0.015:
            raise RuntimeError(f"NBS population SDDS cross-check failed for {year}: observed={observed}, expected={expected}")

    employment_merged = {}
    for year, value in historical_employment.items():
        if year < 2005:
            employment_merged[year] = (value, "NBS China Statistical Yearbook 2009", yearbook_employment_url, "published_historical_anchor")
    for year, value in sdds_employment.items():
        employment_merged[year] = (value, "NBS SDDS annual time-series table", sdds_url, "published_annual_observation")
    employment_rows = [
        {"year": year, "employment_10k_persons": fmt(value), "source": source,
         "source_url": url, "data_class": classification}
        for year, (value, source, url, classification) in sorted(employment_merged.items())
    ]

    population_merged = {}
    for year, value in historical_population.items():
        if year < 2005:
            population_merged[year] = (value, "NBS China Statistical Yearbook 2012", yearbook_population_url, "published_historical_anchor")
    for year, value in sdds_population.items():
        population_merged[year] = (value, "NBS SDDS annual time-series table", sdds_url, "published_annual_observation")
    population_rows = [
        {"year": year, "population_10k_persons": fmt(value), "source": source,
         "source_url": url, "data_class": classification}
        for year, (value, source, url, classification) in sorted(population_merged.items())
    ]

    write_csv(DATA / "historical" / "nbs_employment_long_run.csv", list(employment_rows[0]), employment_rows)
    write_csv(DATA / "historical" / "nbs_population_long_run.csv", list(population_rows[0]), population_rows)
    metadata = {
        "yearbook_employment_source_url": yearbook_employment_url,
        "yearbook_population_source_url": yearbook_population_url,
        "sdds_source_url": sdds_url,
        "employment_rows": len(employment_rows),
        "employment_year_min": employment_rows[0]["year"],
        "employment_year_max": employment_rows[-1]["year"],
        "employment_historical_anchor_count": sum(r["data_class"] == "published_historical_anchor" for r in employment_rows),
        "employment_sdds_annual_count": sum(r["data_class"] == "published_annual_observation" for r in employment_rows),
        "population_rows": len(population_rows),
        "population_year_min": population_rows[0]["year"],
        "population_year_max": population_rows[-1]["year"],
        "population_historical_anchor_count": sum(r["data_class"] == "published_historical_anchor" for r in population_rows),
        "population_sdds_annual_count": sum(r["data_class"] == "published_annual_observation" for r in population_rows),
        "units": "10,000 persons",
        "method": "Employment: NBS Yearbook 2009 historical anchors before 2005 plus NBS SDDS annual observations 2005-2025. Population: NBS Yearbook 2012 historical observations before 2005 plus NBS SDDS annual observations 2005-2025. No interpolation.",
        "source_break_years": [2005],
        "census_revision_note": "NBS SDDS employment and population observations for 2011-2019 are revised after the Seventh National Population Census.",
    }
    return employment_rows, population_rows, metadata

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
            with urlopen_with_retries(req, timeout=600) as response, tmp.open("wb") as out:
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


NBS_YEARBOOK_CHECKS = {"gdp": (2024, 1348066), "population": (None, None), "real_gdp_growth": (2024, 105.0)}

NBS_YEARBOOK_TABLES = {
    "gdp": {"file": "E03-01.jpg", "url": "https://www.stats.gov.cn/sj/ndsj/2025/html/E03-01.jpg", "min_rows": 40, "min_year": 1952, "max_year": 2024, "value_min": 100, "check_year": 2024},
    # Table 3-4 columns are GNI first, GDP second after the year; select GDP.
    "real_gdp_growth": {"file": "E03-04.jpg", "url": "https://www.stats.gov.cn/sj/ndsj/2025/html/E03-04.jpg", "min_rows": 40, "min_year": 1978, "max_year": 2024, "value_min": 80, "value_offset": 2, "check_year": 2024},
}

def parse_nbs_ocr_rows(ocr_text, spec):
    rows = {}
    for line in ocr_text.splitlines():
        tokens = re.findall(r"\d[\d,]*(?:\.\d+)?", line)
        if len(tokens) < 2:
            continue
        year_index = next((i for i, token in enumerate(tokens)
                           if len(token.replace(",", "")) == 4
                           and token.replace(",", "").isdigit()
                           and spec["min_year"] <= int(token.replace(",", "")) <= spec["max_year"]), None)
        if year_index is None:
            continue
        year = int(tokens[year_index].replace(",", ""))
        value = None
        value_offset = spec.get("value_offset", 1)
        value_tokens = tokens[year_index + value_offset:year_index + value_offset + 1]
        for value_token in value_tokens:
            try:
                candidate = float(value_token.replace(",", ""))
            except ValueError:
                continue
            if candidate >= spec["value_min"]:
                value = candidate
                break
        if value is not None:
            rows[year] = value
    return rows

def download_nbs_yearbook_ocr():
    """Archive NBS Statistical Yearbook 2025 table images and OCR their annual rows."""
    raw_dir = RAW / "nbs_statistical_yearbook_2025"
    ocr_dir = DATA / "historical" / "nbs_yearbook_ocr"
    raw_dir.mkdir(parents=True, exist_ok=True)
    ocr_dir.mkdir(parents=True, exist_ok=True)
    extracted = {}
    metadata = {}
    for key, spec in NBS_YEARBOOK_TABLES.items():
        image_path = raw_dir / spec["file"]
        if not image_path.exists():
            req = urllib.request.Request(spec["url"], headers={
                "User-Agent": "Mozilla/5.0 (compatible; economics-historical-data/1.0)",
                "Referer": "https://www.stats.gov.cn/sj/ndsj/2025/left_.htm",
            })
            with urllib.request.urlopen(req, timeout=120) as response:
                payload = response.read()
            if not payload.startswith(b"\xff\xd8"):
                raise RuntimeError(f"NBS yearbook table {spec['file']} is not a JPEG image")
            image_path.write_bytes(payload)
        if image_path.stat().st_size < 10_000:
            raise RuntimeError(f"NBS yearbook image {spec['file']} is unexpectedly small")
        # The NBS yearbook scans use small table type. Upscale and sharpen
        # before OCR so four-digit year labels and decimal points survive.
        processed_path = image_path.with_name(image_path.stem + "_ocr.png")
        subprocess.run(
            ["convert", str(image_path), "-resize", "350%", "-colorspace", "Gray",
             "-contrast-stretch", "1%x1%", "-sharpen", "0x1", str(processed_path)],
            check=True, capture_output=True, text=True, timeout=180,
        )
        result = subprocess.run(
            ["tesseract", str(processed_path), "stdout", "--psm", "6", "-l", "eng"],
            check=True, capture_output=True, text=True, timeout=180,
        )
        ocr_text = result.stdout
        (ocr_dir / f"{key}.txt").write_text(ocr_text, encoding="utf-8")
        check_year, expected_check = NBS_YEARBOOK_CHECKS[key]
        candidates = []
        for psm in ("6", "4", "11"):
            if psm == "6":
                candidate_text = ocr_text
            else:
                alt = subprocess.run(
                    ["tesseract", str(processed_path), "stdout", "--psm", psm, "-l", "eng"],
                    check=True, capture_output=True, text=True, timeout=180,
                )
                candidate_text = alt.stdout
            candidate_rows = parse_nbs_ocr_rows(candidate_text, spec)
            has_check = check_year is not None and check_year in candidate_rows and abs(candidate_rows[check_year] - expected_check) / expected_check <= 0.015
            score = len(candidate_rows) + (1000 if has_check else 0)
            candidates.append((score, candidate_text, candidate_rows, psm))
        _, ocr_text, rows, chosen_psm = max(candidates, key=lambda item: item[0])
        (ocr_dir / f"{key}.txt").write_text(ocr_text, encoding="utf-8")
        check_year, expected_check = NBS_YEARBOOK_CHECKS[key]
        observed_check = rows.get(check_year) if check_year is not None else None
        if check_year is not None and (observed_check is None or abs(observed_check - expected_check) / expected_check > 0.015):
            debug_lines = ocr_text.splitlines()[:20] + ocr_text.splitlines()[-20:]
            raise RuntimeError(f"NBS yearbook OCR cross-check failed for {key} in {check_year}: observed={observed_check}, expected={expected_check}; OCR lines: {debug_lines}")
        if len(rows) < spec["min_rows"]:
            raise RuntimeError(
                f"NBS yearbook OCR parsed only {len(rows)} {key} rows; "
                f"expected at least {spec['min_rows']}. OCR text retained at {ocr_dir / (key + '.txt')}"
            )
        extracted[key] = rows
        metadata[key] = {
            "source": "National Bureau of Statistics of China, China Statistical Yearbook 2025",
            "table_image": spec["url"],
            "local_image": str(image_path.relative_to(ROOT)),
            "ocr_text": str((ocr_dir / f"{key}.txt").relative_to(ROOT)),
            "rows": len(rows),
            "year_min": min(rows),
            "year_max": max(rows),
            "image_bytes": image_path.stat().st_size,
            "image_sha256": sha256(image_path),
            "extraction": f"Tesseract OCR psm={chosen_psm}; selected table value offset {spec.get('value_offset', 1)} after year; raw image and OCR text retained for audit.",
        }
    return extracted, metadata

def build_nbs_gdp_series(yearbook_gdp_ocr):
    html_url = "https://www.stats.gov.cn/sj/ndsj/2012/html/C0201e.htm"
    legacy_url = "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1899178.html"
    ocr_url = NBS_YEARBOOK_TABLES["gdp"]["url"]
    historical_html = parse_nbs_html_series(html_url, value_index=2, target_year=2011, minimum_value=10000)
    legacy_nominal = parse_nbs_html_series(legacy_url, value_index=1, target_year=1977, minimum_value=100)
    merged = {}
    for year, value in legacy_nominal.items():
        if year <= 1977:
            merged[year] = (value, "NBS 2016 GDP revision announcement", legacy_url, "published_nbs_official_historical_observation_2016_vintage")
    for year, value in yearbook_gdp_ocr.items():
        merged[year] = (value, "NBS China Statistical Yearbook 2025 OCR", ocr_url, "published_nbs_yearbook_observation_ocr")
    for year, value in historical_html.items():
        if year <= 2011:
            merged[year] = (value, "NBS China Statistical Yearbook 2012", html_url, "published_nbs_yearbook_observation")
    rows = [
        {"year": year, "gdp_current_100m_cny": fmt(value), "source": source,
         "source_url": url, "data_class": classification}
        for year, (value, source, url, classification) in sorted(merged.items())
    ]
    write_csv(DATA / "historical" / "nbs_gdp_long_run.csv", list(rows[0]), rows)
    metadata = {
        "yearbook_2012_source_url": html_url,
        "nbs_2016_historical_source_url": legacy_url,
        "yearbook_2025_ocr_source_url": ocr_url,
        "rows": len(rows),
        "year_min": rows[0]["year"],
        "year_max": rows[-1]["year"],
        "nbs_2016_pre_1978_count": sum(r["data_class"] == "published_nbs_official_historical_observation_2016_vintage" for r in rows),
        "yearbook_2012_html_count": sum(r["data_class"] == "published_nbs_yearbook_observation" for r in rows),
        "yearbook_2025_ocr_count": sum(r["data_class"] == "published_nbs_yearbook_observation_ocr" for r in rows),
        "units": "100 million yuan, current prices",
        "method": "NBS 2016 GDP revision table for 1952-1977; NBS Yearbook 2012 HTML table for 1978-2011; NBS Yearbook 2025 OCR observations for 2012-2024; 2023-2025 official revisions/final verifications override in the preferred annual panel. No interpolation.",
    }
    return rows, metadata


def build_nbs_real_gdp_growth_history():
    url = "https://www.stats.gov.cn/sj/zxfb/202302/t20230203_1899178.html"
    values = parse_nbs_html_series(url, value_index=4, target_year=2015, minimum_value=-100)
    checks = {1953: 15.6, 1977: 7.6, 2015: 6.9}
    for year, expected in checks.items():
        observed = values.get(year)
        if observed is None or abs(observed - expected) > 0.11:
            raise RuntimeError(f"NBS historical GDP growth cross-check failed for {year}: observed={observed}, expected={expected}")
    rows = [
        {
            "year": year,
            "real_gdp_growth_percent": fmt(value),
            "real_gdp_growth_index_previous_year_100": fmt(100.0 + value),
            "source": "NBS 2016 GDP revision announcement; growth at constant prices",
            "source_url": url,
            "data_class": "published_nbs_official_historical_growth_2016_vintage",
        }
        for year, value in sorted(values.items()) if 1953 <= year <= 2015
    ]
    write_csv(DATA / "historical" / "nbs_real_gdp_growth_1953_2015.csv", list(rows[0]), rows)
    metadata = {
        "source_url": url,
        "rows": len(rows),
        "year_min": rows[0]["year"],
        "year_max": rows[-1]["year"],
        "preferred_use": "1953-1977 official pre-1978 growth rates; 1978-2015 values retained for comparison and OCR anomaly checks only",
        "cross_checks": checks,
        "units": "annual real GDP growth percent at constant prices",
    }
    return rows, metadata

def build_nbs_fixed_asset_investment_series():
    yearbook_url = "https://www.stats.gov.cn/sj/ndsj/2012/html/F0502e.htm"
    yearbook_values = parse_nbs_html_series(
        yearbook_url, value_index=2, target_year=2011, minimum_value=1000, year_index=1
    )
    # The Yearbook prints original-scope values in parentheses for 1996 and
    # 2010, followed by the adjusted values on continuation rows.
    yearbook_values[1996] = 22913.5
    yearbook_values[2010] = 251683.8
    rows_by_year = {}
    for year, value in yearbook_values.items():
        if year <= 1995:
            continue
        coverage = "yearbook_total_fixed_asset_investment_historical_scope"
        break_flag = 0
        note = ""
        if year == 1997:
            break_flag = 1
            note = "Statistical project cut-off changed from 50,000 to 500,000 yuan."
        if year >= 2010:
            coverage = "fixed_asset_investment_excluding_rural_households_adjusted_scope"
        if year == 2011:
            break_flag = 1
            note = "Coverage changed to fixed-asset investment excluding rural households; 2010 value is the adjusted comparison."
        rows_by_year[year] = {
            "year": year, "fixed_asset_investment_100m_cny": fmt(value),
            "source": "NBS China Statistical Yearbook 2012",
            "source_url": yearbook_url,
            "data_class": "published_nbs_yearbook_observation",
            "coverage_definition": coverage,
            "series_break": break_flag, "notes": note,
        }
    for year, value, source_url in NBS_FAI_RELEASES:
        rows_by_year[year] = {
            "year": year, "fixed_asset_investment_100m_cny": fmt(value),
            "source": "NBS annual statistical communiqué",
            "source_url": source_url,
            "data_class": "published_nbs_annual_communicate",
            "coverage_definition": "fixed_asset_investment_excluding_rural_households",
            "series_break": 0, "notes": "",
        }
    # Check the recent long-run series against the separately retained NBS
    # total and excluding-rural observations.
    for release in NBS_RELEASES:
        year = release["year"]
        if year >= 2023:
            observed = number(rows_by_year[year]["fixed_asset_investment_100m_cny"])
            expected = release.get("fixed_asset_investment_excluding_rural_100m_cny")
            if expected is None or abs(observed - expected) / expected > 0.005:
                raise RuntimeError(f"NBS fixed-asset-investment bridge mismatch for {year}: {observed} vs {expected}")
    rows = [rows_by_year[y] for y in sorted(rows_by_year)]
    path = DATA / "historical" / "nbs_fixed_asset_investment_long_run.csv"
    write_csv(path, list(rows[0]), rows)
    metadata = {
        "yearbook_source_url": yearbook_url,
        "annual_communique_count": len(NBS_FAI_RELEASES),
        "rows": len(rows),
        "year_min": rows[0]["year"],
        "year_max": rows[-1]["year"],
        "units": "100 million yuan, current prices",
        "series_breaks": [1997, 2011],
        "method": "NBS Yearbook 2012 table 5-2 for 1995-2011; annual NBS communiqués for 2012-2025. 1996 and 2010 use the adjusted non-parenthesized values. The 1997 and 2011 coverage changes are explicitly flagged; post-2011 values exclude rural households. This is not national-accounts GFCF.",
    }
    return rows, metadata

def main():
    source_manifest = download_sources()
    nbs_yearbook, nbs_yearbook_metadata = download_nbs_yearbook_ocr()
    nbs_gdp_rows, nbs_gdp_metadata = build_nbs_gdp_series(nbs_yearbook["gdp"])
    nbs_real_gdp_history_rows, nbs_real_gdp_history_metadata = build_nbs_real_gdp_growth_history()
    nbs_employment_rows, nbs_population_rows, nbs_population_employment_metadata = build_nbs_population_employment_series()
    nbs_fai_rows, nbs_fai_metadata = build_nbs_fixed_asset_investment_series()
    source_manifest["nbs_statistical_yearbook_2025"] = nbs_yearbook_metadata
    source_manifest["nbs_gdp_long_run"] = nbs_gdp_metadata
    source_manifest["nbs_real_gdp_growth_history"] = nbs_real_gdp_history_metadata
    source_manifest["nbs_population_employment_long_run"] = nbs_population_employment_metadata
    source_manifest["nbs_fixed_asset_investment_long_run"] = nbs_fai_metadata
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
        "population_10k", "employment_10k", "fixed_asset_investment_total_100m_cny", "fixed_asset_investment_excluding_rural_100m_cny",
        "release_date", "classification", "source_id", "source_url",
    ]
    write_csv(DATA / "historical" / "nbs_official_annual.csv", nbs_fields, NBS_RELEASES)

    # Attach NBS yearbook historical observations without overwriting PWT or MPD.
    nbs_gdp_by_year = {int(r["year"]): r for r in nbs_gdp_rows}
    yearbook_gdp = {year: number(r.get("gdp_current_100m_cny")) for year, r in nbs_gdp_by_year.items()}
    nbs_employment_by_year = {int(r["year"]): r for r in nbs_employment_rows}
    nbs_population_by_year = {int(r["year"]): r for r in nbs_population_rows}
    nbs_fai_by_year = {int(r["year"]): r for r in nbs_fai_rows}
    nbs_by_year = {r["year"]: r for r in NBS_RELEASES}
    for row in annual:
        nbs = nbs_by_year.get(row["year"])
        gdp_observation = nbs_gdp_by_year.get(row["year"])
        row["nbs_yearbook_gdp_current_100m_cny"] = gdp_observation.get("gdp_current_100m_cny", "") if gdp_observation else ""
        real_growth_index = nbs_yearbook["real_gdp_growth"].get(row["year"])
        growth_source = "NBS Statistical Yearbook 2025 table 3-4 OCR" if real_growth_index is not None else ""
        legacy_growth_row = next((r for r in nbs_real_gdp_history_rows if int(r["year"]) == int(row["year"])), None)
        legacy_growth = number(legacy_growth_row.get("real_gdp_growth_percent")) if legacy_growth_row else None
        if row["year"] <= 1977 and legacy_growth is not None:
            real_growth_index = 100.0 + legacy_growth
            growth_source = "NBS 2016 GDP revision announcement (pre-1978 historical growth vintage)"
        elif legacy_growth is not None and row["year"] <= 2015 and (
            real_growth_index is None
            or abs(real_growth_index - (100.0 + legacy_growth)) / (100.0 + legacy_growth) > 0.02
        ):
            real_growth_index = 100.0 + legacy_growth
            growth_source = "NBS 2016 GDP revision announcement; fallback for 2025 Yearbook OCR alignment anomaly"
        if row["year"] in nbs_by_year and nbs_by_year[row["year"]].get("real_gdp_growth_percent") not in (None, ""):
            real_growth_index = 100.0 + float(nbs_by_year[row["year"]]["real_gdp_growth_percent"])
            growth_source = "NBS final-verified annual GDP release"
        row["nbs_real_gdp_growth_index_previous_year_100"] = fmt(real_growth_index)
        row["nbs_real_gdp_growth_percent"] = fmt(real_growth_index - 100.0) if real_growth_index is not None else ""
        row["nbs_real_gdp_growth_source"] = growth_source
        population_observation = nbs_population_by_year.get(row["year"])
        row["nbs_official_population_10k_persons"] = population_observation.get("population_10k_persons", "") if population_observation else ""
        row["nbs_official_population_source"] = population_observation.get("source", "") if population_observation else ""
        row["nbs_official_population_class"] = "official_nbs_annual_communicate" if nbs and nbs.get("population_10k") else (population_observation.get("data_class", "") if population_observation else "")
        if nbs and nbs.get("population_10k"):
            row["nbs_official_population_10k_persons"] = nbs.get("population_10k")
            row["nbs_official_population_source"] = "NBS annual communiqué"
        employment_observation = nbs_employment_by_year.get(row["year"])
        row["nbs_official_employment_10k_persons"] = employment_observation.get("employment_10k_persons", "") if employment_observation else ""
        row["nbs_official_employment_source"] = employment_observation.get("source", "") if employment_observation else ""
        fai_observation = nbs_fai_by_year.get(row["year"])
        row["nbs_yearbook_fixed_asset_investment_100m_cny"] = fai_observation.get("fixed_asset_investment_100m_cny", "") if fai_observation else ""
        row["nbs_yearbook_gdp_class"] = gdp_observation.get("data_class", "") if gdp_observation else ""
        row["nbs_official_employment_class"] = "official_nbs_annual_communicate" if nbs and nbs.get("employment_10k") else (employment_observation.get("data_class", "") if employment_observation else "")
        if nbs and nbs.get("employment_10k"):
            row["nbs_official_employment_10k_persons"] = nbs.get("employment_10k")
            row["nbs_official_employment_source"] = "NBS annual communiqué"
        row["nbs_yearbook_investment_class"] = fai_observation.get("data_class", "") if fai_observation else ""
        row["nbs_official_gdp_current_100m_cny"] = nbs.get("gdp_current_price_100m_cny", "") if nbs and nbs.get("gdp_current_price_100m_cny") else (gdp_observation.get("gdp_current_100m_cny", "") if gdp_observation else "")
        row["nbs_official_gdp_source"] = "NBS official release" if nbs and nbs.get("gdp_current_price_100m_cny") else (gdp_observation.get("source", "") if gdp_observation else "")
        row["nbs_official_gdp_class"] = nbs.get("classification", "") if nbs and nbs.get("gdp_current_price_100m_cny") else (gdp_observation.get("data_class", "") if gdp_observation else "")
        fai_total = (nbs.get("fixed_asset_investment_total_100m_cny") or nbs.get("fixed_asset_investment_100m_cny", "")) if nbs else ""
        fai_excluding_rural = nbs.get("fixed_asset_investment_excluding_rural_100m_cny", "") if nbs else ""
        fai_historical_value = fai_observation.get("fixed_asset_investment_100m_cny", "") if fai_observation else ""
        row["nbs_official_fixed_asset_investment_100m_cny"] = fai_historical_value
        row["nbs_official_fixed_asset_investment_excluding_rural_100m_cny"] = fai_excluding_rural
        row["nbs_official_fixed_asset_investment_source"] = fai_observation.get("source", "") if fai_observation else ""
        row["nbs_official_fixed_asset_investment_coverage_definition"] = fai_observation.get("coverage_definition", "") if fai_observation else ""
        row["nbs_official_fixed_asset_investment_series_break"] = fai_observation.get("series_break", 0) if fai_observation else 0
        row["nbs_official_fixed_asset_investment_class"] = fai_observation.get("data_class", "") if fai_observation else ""
        row["nbs_gdp_current_100m_cny"] = nbs.get("gdp_current_price_100m_cny", "") if nbs else ""
        row["nbs_release_real_gdp_growth_percent"] = nbs.get("real_gdp_growth_percent", "") if nbs else ""
        row["nbs_population_10k_persons"] = nbs.get("population_10k", "") if nbs else ""
        row["nbs_employment_10k_persons"] = nbs.get("employment_10k", "") if nbs else ""
        row["nbs_fixed_asset_investment_total_100m_cny"] = fai_total
        row["nbs_fixed_asset_investment_excluding_rural_100m_cny"] = fai_excluding_rural
        row["nbs_fixed_asset_investment_100m_cny"] = fai_historical_value
        row["nbs_observation_class"] = nbs.get("classification", "") if nbs else ""
        row["nbs_source_id"] = nbs.get("source_id", "") if nbs else ""
        row["nbs_source_url"] = nbs.get("source_url", "") if nbs else ""
        # Preferred series are source-labelled; nominal NBS GDP is not compared
        # directly with PWT constant-price GDP or MPD international-dollar GDP.
        row["official_nominal_gdp_source"] = "NBS" if nbs and nbs.get("gdp_current_price_100m_cny") else ""
        row["official_population_source"] = "NBS" if nbs and nbs.get("population_10k") else ""
        row["official_employment_source"] = "NBS" if nbs and nbs.get("employment_10k") else ""
        row["official_fixed_asset_investment_source"] = "NBS" if fai_observation else ""
    # Chain official NBS real-GDP volume indices to 2020=100. The NBS
    # yearbook publishes annual indices (preceding year=100) from 1978;
    # 2025 uses the final-verified annual growth rate. 2020 current-price
    # GDP is the 2020-price level anchor by construction.
    growth_by_year = {
        int(row["year"]): number(row.get("nbs_real_gdp_growth_index_previous_year_100"))
        for row in annual
        if number(row.get("nbs_real_gdp_growth_index_previous_year_100")) is not None
    }
    if 2020 not in yearbook_gdp or number(yearbook_gdp.get(2020)) is None:
        raise RuntimeError("NBS 2020 current-price GDP anchor is missing; cannot construct 2020-price real GDP")
    if 2020 not in growth_by_year or 2024 not in growth_by_year or 2025 not in growth_by_year:
        raise RuntimeError(f"NBS real-GDP growth-index coverage is incomplete: {sorted(growth_by_year)}")
    volume_index = {2020: 100.0}
    for year in range(2021, max(growth_by_year) + 1):
        if year in growth_by_year and year - 1 in volume_index:
            volume_index[year] = volume_index[year - 1] * growth_by_year[year] / 100.0
    for year in range(2019, min(growth_by_year) - 2, -1):
        next_year = year + 1
        if next_year in growth_by_year and next_year in volume_index:
            volume_index[year] = volume_index[next_year] / (growth_by_year[next_year] / 100.0)
    anchor_2020 = number(yearbook_gdp[2020])
    for row in annual:
        year = int(row["year"])
        index_value = volume_index.get(year)
        row["nbs_real_gdp_index_2020_100"] = fmt(index_value)
        row["nbs_real_gdp_2020_100m_cny"] = fmt(anchor_2020 * index_value / 100.0) if index_value is not None else ""
        row["nbs_real_gdp_volume_source"] = "NBS Statistical Yearbook 2025 table 3-4 (preceding year=100), chained to 2020=100" if index_value is not None else ""

    # Fail the build rather than publish a dashboard panel that silently
    # lacks the official NBS historical overlays.
    official_coverage = {
        "gdp": sum(bool(row.get("nbs_official_gdp_current_100m_cny")) for row in annual),
        "population": sum(bool(row.get("nbs_official_population_10k_persons")) for row in annual),
        "employment": sum(bool(row.get("nbs_official_employment_10k_persons")) for row in annual),
        "fixed_asset_investment": sum(bool(row.get("nbs_official_fixed_asset_investment_100m_cny")) for row in annual),
        "real_gdp_volume": sum(bool(row.get("nbs_real_gdp_2020_100m_cny")) for row in annual),
    }
    minimum_coverage = {"gdp": 70, "population": 30, "employment": 30, "fixed_asset_investment": 25, "real_gdp_volume": 70}
    for series, minimum in minimum_coverage.items():
        if official_coverage[series] < minimum:
            raise RuntimeError(
                f"NBS {series} overlay has only {official_coverage[series]} observations; "
                f"expected at least {minimum}. Refusing to publish an incomplete annual panel."
            )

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
            "yearbook_tables": nbs_yearbook_metadata,
            "GDP": "NBS current-price GDP observations from the 2016 GDP revision table (1952-1977), the 2012 Yearbook HTML table (1978-2011), identifiable 2025 Yearbook OCR observations (2012-2024), and revised/final-verified 2023-2025 releases; kept separate from real GDP.",
            "real_GDP": "Official NBS real-GDP growth rates for 1953-1977 from the 2016 GDP revision announcement; 1978-2024 volume indices from Statistical Yearbook 2025 table 3-4, with OCR anomalies cross-checked against the 2016 table; 2025 final-verified growth rate. Chained to 2020=100 and scaled by the latest NBS 2020 current-price GDP anchor to obtain 2020-price CNY. The 1952 volume level is back-chained from the 1953 growth rate.",
            "population_employment": "Population: NBS 2012 Yearbook historical observations before 2005 and annual SDDS observations 2005-2025. Employment: NBS 2009 Yearbook historical anchors before 2005 and annual SDDS observations 2005-2025. Latest 2023-2025 values are overlaid from NBS annual communiqués.",
            "gdp_long_run": nbs_gdp_metadata,
            "population_employment_long_run": nbs_population_employment_metadata,
            "fixed_asset_investment_long_run": nbs_fai_metadata,
            "fixed_asset_investment_note": "The preferred 1995-2025 series uses Yearbook observations through 2011 and annual communiqués from 2012; 1997 and 2011 scope breaks are flagged, and post-2011 observations exclude rural households. Latest releases retain total and excluding-rural-households values separately. This is not national-accounts GFCF.",
            "coverage_warning": "NBS real-GDP volume series is chained from official NBS growth rates beginning in 1953, with the 1952 level back-chained from 1953. The pre-1978 growth vintage is the NBS 2016 revision table; 1978 onward uses the 2025 Yearbook and final-verified releases. MPD estimates before 1952 remain separate. Population and employment before 2005 are historical anchors; fixed-asset investment is available for 1995-2025 with 1997 and 2011 scope breaks; post-2011 values exclude rural households. No missing NBS observations are interpolated.",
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
        DATA / "historical" / "nbs_official_annual.csv",
        DATA / "historical" / "nbs_gdp_long_run.csv",
        DATA / "historical" / "nbs_real_gdp_growth_1953_2015.csv",
        DATA / "historical" / "nbs_employment_long_run.csv",
        DATA / "historical" / "nbs_fixed_asset_investment_long_run.csv",
        DATA / "historical" / "nbs_population_long_run.csv",
        DATA / "historical" / "nbs_yearbook_ocr" / "gdp.txt",
        DATA / "historical" / "nbs_yearbook_ocr" / "real_gdp_growth.txt",
        RAW / "nbs_statistical_yearbook_2025" / "E03-01.jpg",
        RAW / "nbs_statistical_yearbook_2025" / "E03-04.jpg",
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
