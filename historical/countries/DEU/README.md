# Germany (DEU) — Long-run historical macroeconomic data

This archive is an independent, reproducible country-level data collection for Germany. It preserves source observations and derived annual values separately and does not modify the national model's calculation logic.

## Sources and coverage

- **Maddison Project Database 2023 (MPD 2023):** historical GDP per capita (2011 international dollars) and population. Original workbook and source register are retained. Sparse published observations are converted to an annual display series using log-linear interpolation strictly between non-missing anchors; no extrapolation is performed.
- **Penn World Table 11.0 (PWT 11.0):** real GDP, capital stock, population, employment, annual hours, human capital, depreciation, labour share and investment share where reported. The PWT workbook is retained. PWT capital stock is `rnna`; `rkna` is a capital-services index, not capital stock.
- **German Federal Statistical Office (Destatis):** official long-run national-accounts tables for nominal GDP and gross fixed capital formation (1970–2025), year-end population (1950–2025) and employment (national and domestic concepts, 1991–2025), plus population/labour-participation observations (2016–2025). Population coverage is continuous, but the territorial definition changes from the former Federal Republic through 1989 to unified Germany from 1990; census bases change in 2011 and 2022. The 2023–2025 detailed annual-indicator vintage is retained separately for higher-precision cross-checks.

## Important comparability limits

Germany's historical territorial scope is not constant. The MPD series represents the historical Germany observations as defined by the database and underlying scholarship; it must not be interpreted as a time series for the exact territory of today's Federal Republic. German division and reunification also matter for post-war comparisons. Consult the MPD source register and original research before territorial or structural interpretation.

The price bases are intentionally not spliced:
- MPD GDP per capita: 2011 international dollars.
- PWT real GDP and capital stock: million 2021 US dollars.
- Destatis long-run nominal GDP and GFCF: current-price EUR billion. The 1970–1990 values refer to the former territory of the Federal Republic; 1991 onward refers to unified Germany.
- Destatis chain-linked GDP index: 2020 = 100.

MPD interpolation is an analytical bridge for charting and annual model inputs, not a newly observed annual historical series. The class columns identify published estimates versus interpolated years. PWT values remain source observations. Destatis values remain a distinct official benchmark. The annual panel includes separate `destatis_longrun_*` fields; official GDP and GFCF cover 1970–2025, year-end population covers 1950–2025, employment by national/domestic concepts covers 1991–2025, and annual population/labour-participation observations cover 2016–2025. The population series is continuous in year coverage but has explicit territorial and census-vintage breaks. The population/labour definition is national concept and is not interchangeable with the domestic-concept employment series.

## Rebuild

Run from the repository root:

```bash
python -m pip install -r historical/countries/DEU/scripts/requirements.txt
python historical/countries/DEU/scripts/build_data.py
```

The GitHub Actions workflow `.github/workflows/germany-historical-data.yml` rebuilds the archive when the builder or workflow changes and commits generated data, checksums and metadata.

## Main files

- `data/raw/mpd2023_web.xlsx`, `data/raw/pwt110.xlsx`: source workbooks.
- `data/historical/mpd2023_germany.csv`: Germany MPD extract.
- `data/historical/mpd2023_sources.csv`: MPD source register.
- `data/historical/pwt110_germany.csv`: PWT extract.
- `data/historical/destatis_annual_indicators.csv`: high-precision recent Destatis annual indicators.
- `data/historical/destatis_long_run_annual.csv`: Destatis long-run GDP and GFCF (1970–2025), year-end population (1950–2025), employment (1991–2025), and population/labour series (2016–2025).
- `data/historical/destatis_population_year_end.csv`: official year-end population with territorial and census-basis labels.
- `data/historical/destatis_employment_long_run.csv`: official employment by national and domestic concepts.
- `data/derived/germany_long_run_annual.csv`: annual panel; source price bases remain separate.
- `data/metadata/build_summary.json`, `data/manifest.json`: build summary and file checksums.
- Dashboard: [Germany Historical Data Explorer](https://qurhtdvf.github.io/economics/models/national/europe/central-europe/germany/historical-dashboard.html).

## References

- Bolt, Jutta and Jan Luiten van Zanden (2024), “Maddison style estimates of the evolution of the world economy: A new 2023 update,” *Journal of Economic Surveys*. https://doi.org/10.1111/joes.12618
- Feenstra, Robert C., Robert Inklaar and Marcel P. Timmer (2015), “The Next Generation of the Penn World Table,” *American Economic Review*, 105(10), 3150–3182.
- German Federal Statistical Office (Destatis), GDP and use of GDP long-term series: https://www.destatis.de/EN/Themes/Economy/National-Accounts-Domestic-Product/Tables/lrvgr02.html
- German Federal Statistical Office (Destatis), gross fixed capital formation long-term series: https://www.destatis.de/EN/Themes/Economy/National-Accounts-Domestic-Product/Tables/lrvgr03.html
- German Federal Statistical Office (Destatis), GENESIS table 12411-0001, year-end population 1950–2025: https://genesis.destatis.de/datenbank/online/statistic/12411/table/12411-0001
- German Federal Statistical Office (Destatis), persons engaged in economic activity, national and domestic concepts: https://www.destatis.de/EN/Themes/Labour/Labour-Market/Employment/Tables/personse-economic-activity.html
- German Federal Statistical Office (Destatis), population and labour participation (national concept): https://www.destatis.de/EN/Themes/Labour/Labour-Market/Employment/Tables/population-labour-participation-year.html
- German Federal Statistical Office (Destatis), National accounts — important economic indicators, publication vintage 30 September 2026: https://www.destatis.de/EN/Themes/Economy/National-Accounts-Domestic-Product/Tables/domestic-product-important-economic-indicators.html
