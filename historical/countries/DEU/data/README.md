# Germany archive data files

- `raw/`: original MPD 2023 and PWT 11.0 workbooks downloaded by the reproducible builder.
- `historical/mpd2023_germany.csv`: DEU rows from MPD 2023.
- `historical/mpd2023_sources.csv`: full MPD source register for attribution and audit.
- `historical/pwt110_germany.csv`: DEU rows from PWT 11.0.
- `historical/destatis_annual_indicators.csv`: official Destatis 2023–2025 annual indicators.
- `historical/destatis_source_metadata.json`: source URL, vintage, units and definitions.
- `derived/germany_long_run_annual.csv`: year-indexed panel. MPD, PWT and Destatis fields are separate; no cross-price-base level splicing.
- `metadata/build_summary.json`: row counts and coverage.
- `manifest.json`: source and generated-file SHA-256 checksums.

Units: MPD GDP per capita is 2011 international dollars; MPD population is thousands; PWT `rgdpna` and `rnna` are million 2021 US dollars; PWT `pop` and `emp` are millions; Destatis monetary levels are current-price EUR billion, population/employment are thousands, and GDP chain index is 2020=100.
