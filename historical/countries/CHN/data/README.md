# China historical data files

The automated build writes:

- raw/mpd2023_web.xlsx: original Maddison Project Database 2023 workbook.
- raw/pwt110.xlsx: original Penn World Table 11.0 workbook.
- historical/mpd2023_china.csv: China rows from MPD 2023, retaining the source's sparse years and missing values.
- historical/mpd2023_sources.csv: original MPD Sources sheet, retained for country-level attribution.
- historical/pwt110_china.csv: China rows from PWT 11.0, retaining original selected variables.
- raw/nbs_statistical_yearbook_2025/: original NBS Yearbook 2025 table images used for historical GDP and real-GDP-growth transcription.
- historical/nbs_yearbook_ocr/: OCR text for GDP and real-GDP-growth retained for audit; OCR-derived points are explicitly classified and not interpolated.
- historical/nbs_official_annual.csv: latest official NBS GDP, population, employment, total fixed-asset-investment and excluding-rural-households values.
- historical/nbs_gdp_long_run.csv: NBS current-price GDP, combining 2016 revision observations (1952–1977), 2012 Yearbook HTML (1978–2011) and 2025 Yearbook OCR (2012–2024).
- historical/nbs_real_gdp_growth_1953_2015.csv: NBS 2016 revision table's annual real-GDP growth rates (1953–2015), retained as a source-vintage reference and used for the pre-1978 official chain and OCR cross-checks.
- historical/nbs_fixed_asset_investment_long_run.csv: NBS fixed-asset-investment observations for 1995–2025, with 1997/2011 scope breaks and post-2011 excluding-rural-households coverage. Per-year source URLs are included in the CSV.
- historical/nbs_population_long_run.csv: historical Yearbook population anchors and annual NBS SDDS observations (2005–2025).
- historical/nbs_employment_long_run.csv: historical Yearbook employment anchors and annual NBS SDDS observations (2005–2025).
- derived/china_long_run_annual.csv: annual bridge with distinct historical MPD and modern PWT columns, including separate published-anchor and interpolated classifications for GDP per capita and population.
- metadata/build_summary.json and manifest.json: row counts, source-file checksums and output checksums.

MPD, PWT and NBS use different concepts and price bases and are deliberately kept in separate fields. NBS current-price GDP uses the 2016 revision table for 1952–1977, the 2012 Yearbook HTML table for 1978–2011, 2025 Yearbook observations for 2012–2024, and latest revised/final releases for 2023–2025. NBS real GDP is a distinct constant-2020-price chain: 1953–1977 growth rates use the 2016 revision vintage, 1978–2024 use the 2025 Yearbook index table (with OCR outliers checked against the 2016 table), and 2025 uses the final-verified growth rate. It is not spliced onto PWT constant-price GDP or MPD international-dollar GDP. NBS fixed-asset investment has a 1995–2025 series with explicit 1997/2011 scope breaks and post-2011 excluding-rural-households coverage; it is not the same as national-accounts GFCF. In PWT, rnna is the capital stock (millions of 2021 USD), while rkna is the capital-services index (2021=1). See the country README for full definitions and citations.


## Official NBS coverage

- Current-price GDP: 1952–2025, combining NBS 2016 revision data, 2012/2025 Yearbook tables and latest revised/final releases.
- Real GDP volume index: 1952–2025, chained from official NBS annual growth indices to 2020=100.
- Population: historical Yearbook observations from 1949 onward and annual SDDS observations 2005–2025.
- Employment: historical Yearbook anchors from 1952 onward and annual SDDS observations 2005–2025.
- Fixed-asset investment: 1995–2025, with source-defined breaks in 1997 and 2011; post-2011 values exclude rural households. Not national-accounts GFCF.
- No official NBS capital-stock series is included; PWT `rnna` is kept separately.
