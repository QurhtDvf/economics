# Japan Economic Model
- [Historical data dashboard (GDP, population and capital)](data.html)

[日本語](README.md) | [English](README.en.md)

## Interactive pages
- [Japanese quarterly model](index.html)
- [English quarterly model](en/index.html)
- [Japanese long-run GDP and growth accounting](long-run/index.html)
- [English long-run GDP and growth accounting](en/long-run/index.html)

## Model components
- **Quarterly business-cycle model:** quarterly GDP growth, trend, output gap and conditional forecasts.
- **Historical GDP reconstruction:** 17 benchmarks from Saito and Settsu (2024), expanded to annual frequency from 1721 to the latest common year. From 1971–2010, annual World Bank real GDP and population growth are distributed within benchmark intervals while preserving both published endpoint levels. From 2011 onward, the series is linked directly using World Bank real GDP growth. Interpolation is used between benchmarks only through 1970.
- **Statistical bridge diagnostics:** compare overlapping JIP 2015/JIP 2026, WDI and Cabinet Office SNA growth rates to expose price-base, coverage and definition differences.
- **Quarterly GDP extension:** seasonally adjusted Cabinet Office SNA quarter-on-quarter growth from 2015 Q1 to the latest quarter, chained to the 2025 annual GDP anchor.
- **Historical growth accounting:** the complete 1874–1940 Appendix Table 1 from Fukao, Makino and Settsu (2019), with an annual macro factor panel and growth-accounting reconstruction for 1885–1940; Appendix Table 2 factors for 1937–1970; annual factor indices and period-average TFP contributions from RIETI JIP 2015; and annual factor inputs/TFP from JIP 2026.
- **Conditional forecast:** a five-year age/sex cohort-component model starting from the latest official population base, linked to labour, capital and TFP.
- **Latest SNA observations:** Cabinet Office Q3 2026 second preliminary and FY2025 annual estimates, displayed separately from the historical 1990 international-dollar series.

## Data and outputs
Core inputs are `data/historical/gdp_per_capita_benchmarks.csv`, `gdp_wdi_link.csv`, `ltes_appendix_table1_1874_1940.csv`, `factor_panel_1885_1940.csv`, `factor_panel_1937_1970.csv`, `factor_panel_jip2015_1970_2012.csv`, `jip2015_growth_accounting_periods.csv`, `factor_panel_jip.csv`, the population series `population_benchmarks.csv`, and latest official SNA observations in `sna_latest_observations.csv`. Model outputs are written to `data/estimated/`. The full 67-year, 37-column Appendix Table 1 is stored in `data/historical/ltes_appendix_table1_1874_1940.csv`; the derived 1885–1940 factor panel is `data/historical/factor_panel_1885_1940.csv`, and annual growth accounting is stored in `data/estimated/growth_accounting_1885_1940.csv`. Units, sources and series definitions are documented in `data/historical/README.md` and the model design document.

## Interpreting the statistical series
The annual long-run GDP series combines published benchmark observations, interpolated values between benchmarks, and values chained from the benchmark level using World Bank real GDP growth. The `data_class` field distinguishes these categories; interpolated and growth-linked values are not independent annual observations. Growth-accounting data likewise retain the original publication frequency: annual observations are distinguished from period-average contributions, and period averages are not presented as annual estimates. Series with different price bases, geographic coverage or statistical definitions are not level-spliced without a documented reconciliation. Coverage, units, sources and treatment of statistical breaks are described in the long-run model documentation.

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

GitHub Actions refreshes World Bank GDP/population from 1970 onward, downloads and transcribes Appendix Table 1, imports the official RIETI JIP workbooks, validates the source panels, runs tests, rebuilds estimates and commits updated inputs and outputs to main. The quarterly SNA bridge is built from the curated `data/processed/gdp_growth.csv`; `scripts/refresh_gdp.py` downloads the raw Cabinet Office CSV for review but does not automatically parse it into the model.

## Population model
The initial population is the 1 July 2026 final estimate in 21 five-year age bands by sex. A five-year cohort-component model applies explicit age-specific fertility, male/female survival and age-specific migration assumptions to produce annual population and working-age estimates. These scenario assumptions are not the official IPSS projection.
