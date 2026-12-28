# Japan Economic Model

[日本語](README.md) | [English](README.en.md)

## Interactive pages
- [Japanese quarterly model](index.html)
- [English quarterly model](en/index.html)
- [Japanese long-run GDP and growth accounting](long-run/index.html)
- [English long-run GDP and growth accounting](en/long-run/index.html)

## Model components
- **Quarterly business-cycle model:** quarterly GDP growth, trend, output gap and conditional forecasts.
- **Historical GDP reconstruction:** 17 benchmarks from Saito and Settsu (2024), expanded to annual frequency from 1721 to 2025. Values between benchmarks through 2010 are log-linear interpolations; 2011 onward through the latest common year are linked using World Bank real GDP growth rates.
- **Historical growth accounting:** factor inputs and TFP for 1937–1970 from Fukao, Makino and Settsu (2019), plus 1994–2023 RIETI JIP 2026 data; annual contributions are recalculated through 2022.
- **Conditional forecast:** GDP index scenarios from a normalized latest historical year + 1 base, driven by demographic, labour, capital and TFP assumptions.

## Data and outputs
Core inputs are `data/historical/gdp_per_capita_benchmarks.csv`, `gdp_wdi_link.csv`, `factor_panel_1937_1970.csv`, `factor_panel_jip.csv` and the separate population series `population_benchmarks.csv`. Model outputs are written to `data/estimated/`. Units, sources and statistical breaks are documented in `data/historical/README.md` and the model design document.

## Run
```bash
cd japan
python -m pip install -r requirements.txt
python scripts/refresh_wdi_data.py
python scripts/refresh_jip2015_data.py
python scripts/refresh_jip2026_data.py
python scripts/validate_historical_data.py
python -m unittest discover -s tests -p "test_*.py"
python scripts/build_long_run.py
```

GitHub Actions refreshes World Bank GDP/population and RIETI JIP 2015/2026 data monthly, validates and rebuilds the estimates, and commits updated inputs and outputs to main. LTES/JIP/SNA source ingestion is not yet automated.

## Remaining statistical work
The full row/column transcription of Appendix Table 1 (1874–1940), price-base/geography/definition bridges to JIP and SNA from 1971 onward, and a link to the modern quarterly GDP series remain incomplete. Missing periods are not represented as observed values.


## Cohort-based demographic scenario
The long-run forecast now advances children (ages 0–14), working-age population (15–64) and older population (65+) annually. Users can change births, net migration and mortality assumptions for each group. Labour input is derived from the working-age population and a participation/hours adjustment. This is a transparent three-group conditional scenario, not an official age-sex projection.

**Historical GDP limitation:** the annual series from 1721 is interpolated between 17 published GDP-per-capita benchmarks; interpolated years are not observed national accounts. Full transcription of the 1874–1940 factor table and a factor-series bridge for 1971–1993 remain incomplete and are not represented as observations.