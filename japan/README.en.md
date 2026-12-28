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
- **Conditional forecast:** a five-year age/sex cohort-component model starting from the latest official population base, linked to labour, capital and TFP.
- **Latest SNA observations:** Cabinet Office Q3 2026 second preliminary and FY2025 annual estimates, displayed separately from the historical 1990 international-dollar series.

## Data and outputs
Core inputs are `data/historical/gdp_per_capita_benchmarks.csv`, `gdp_wdi_link.csv`, `factor_panel_1937_1970.csv`, `factor_panel_jip.csv` and the separate population series `population_benchmarks.csv`, and latest official SNA observations in `sna_latest_observations.csv`. Model outputs are written to `data/estimated/`. Units, sources and statistical breaks are documented in `data/historical/README.md` and the model design document.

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



## Population model
The initial population is the 1 July 2026 final estimate in 21 five-year age bands by sex. A five-year cohort-component model applies explicit age-specific fertility, male/female survival and age-specific migration assumptions to produce annual population and working-age estimates. These scenario assumptions are not the official IPSS projection.
