# China historical data files

The automated build writes:

- raw/mpd2023_web.xlsx: original Maddison Project Database 2023 workbook.
- raw/pwt110.xlsx: original Penn World Table 11.0 workbook.
- historical/mpd2023_china.csv: China rows from MPD 2023, retaining the source's sparse years and missing values.
- historical/mpd2023_sources.csv: original MPD Sources sheet, retained for country-level attribution.
- historical/pwt110_china.csv: China rows from PWT 11.0, retaining original selected variables.
- historical/nbs_latest_gdp.csv: official final GDP releases (2024 and 2025).
- derived/china_long_run_annual.csv: annual bridge with distinct historical MPD and modern PWT columns, including separate published-anchor and interpolated classifications for GDP per capita and population.
- metadata/build_summary.json and manifest.json: row counts, source-file checksums and output checksums.

MPD and PWT use different price bases and are deliberately not spliced. In PWT, rnna is the capital stock (millions of 2021 USD), while rkna is the capital-services index (2021=1). See the country README for full definitions and citations.
