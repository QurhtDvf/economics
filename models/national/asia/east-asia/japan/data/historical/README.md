# Historical series and coverage

## Historical GDP and population benchmarks

`gdp_per_capita_benchmarks.csv` contains 17 published benchmark observations for 1721–2010 from Saito and Settsu (2024), Table 1. GDP per capita is expressed in 1990 international dollars and is multiplied by the table's corresponding population (million persons) to derive aggregate GDP in million 1990 international dollars. The benchmark years are 1721, 1804, 1846, 1874, 1890, 1909, 1920, 1930, 1940, 1947, 1950, 1960, 1970, 1980, 1990, 2000 and 2010.

The model expands the series to 1721–2025 annual frequency. For non-benchmark years in 1885–1940 it uses the annual GDP-per-capita and population estimates in Appendix Table 1; Saito and Settsu (2024) published benchmark observations take precedence at their benchmark years. Remaining gaps through 1970 use log-linear interpolation. The 1971–2010 path uses WDI annual growth constrained to the historical benchmark endpoints, and 2011 onward is chained directly by WDI growth. The 305-row output distinguishes published benchmarks, annual Appendix Table 1 estimates, interpolations and growth-linked estimates through `data_class`.

## Factor and growth-accounting observations

`factor_panel_1937_1970.csv` transcribes the annual observations in Appendix Table 2 of Fukao, Makino and Settsu (2019): real GDP (chain-linked, 1970 prices), population, working-age population where available, gainfully occupied persons, capital stock (1970 prices), arable land, factor income shares and TFP indices. The model calculates annual growth contributions using average adjacent-year factor shares and log changes in capital, labour, land and published TFP. The residual is retained rather than forced to zero.

`ltes_appendix_table1_1874_1940.csv` preserves all 67 annual rows and all 37 numbered data columns from Appendix Table 1 of Fukao, Makino and Settsu (2019). The importer `scripts/refresh_ltes_appendix_table1.py` downloads the original paper PDF, extracts the table, and fails closed unless every year 1874–1940 and all 37 source columns are present. Source dashes remain missing values. `factor_panel_1885_1940.csv` derives the annual macro series for 1885–1940 where GDP (chain-linked), employment, capital, land, factor shares and macro TFP are all published. The resulting annual growth accounting is written to `data/estimated/growth_accounting_1885_1940.csv`. The 1874–1884 rows are retained in the raw table, but the required GDP/capital/TFP series are not present there, so no complete macro growth-accounting rows are fabricated for those years. This Appendix Table 1 panel is kept separate from the Appendix Table 2 panel for 1937–1970 because the source tables use different constructions and price bases.

## JIP 2015 factor indices and period growth accounting, 1970–2012

`factor_panel_jip2015_1970_2012.csv` is extracted from the RIETI JIP 2015 archive. It contains annual labour-input, man-hours, labour-quality, capital-services, real capital-stock and capital-quality indices for the macro economy excluding housing and activities not elsewhere classified. All indices use 2000=1.0.

`jip2015_growth_accounting_periods.csv` preserves the eight published macro growth-accounting periods: 1970–75, 1975–80, 1980–85, 1985–90, 1990–95, 1995–2000, 2000–05 and 2005–12. Each period includes real GDP growth, labour and capital contributions, man-hours, labour quality, capital quantity, capital quality and TFP growth. These are period averages; no annual TFP values are inferred from them.

Source archive: https://www.rieti.go.jp/en/database/JIP2015/data/4.zip
Database description: https://www.rieti.go.jp/en/database/JIP2015/

## JIP 2026 factor panel, 1994–2023

`factor_panel_jip.csv` is extracted from the official RIETI JIP 2026 workbook. It contains macro aggregate code 201 (excluding housing and unclassified industries), with real value added in 2015 chained prices, labour input, man-hours, labour quality, capital input, capital stock, capital quality and labour share. The full capital/TFP set covers 1994–2022; the 2023 row contains value added and labour input but no capital or TFP growth data.

Annual growth accounting for 1995–2022 uses the published value-added growth rate and the source's contribution series for man-hours, labour quality, capital stock, capital quality and TFP. The accounting residual is retained and validated. Output is `data/estimated/jip_growth_accounting.csv`.

Source workbook: https://www.rieti.go.jp/jp/database/JIP2026/data/jip2026_4.xlsx
Database description: https://www.rieti.go.jp/jp/database/JIP2026/

## Population series

`population_benchmarks.csv` stores separate historical population observations from IPSS, Morita and Statistics Bureau series. They are not silently mixed into the GDP benchmark population series because reference dates, territory and definitions differ.

## Comparability and source links

- Saito and Settsu (2024), *Changing occupational structure and sectoral labour productivity differentials in Japan's economic growth, 1874–2010*, Table 1: https://www.ier.hit-u.ac.jp/Common/publication/DP/DPS-A757.pdf
- Fukao, Makino and Settsu (2019), *Structural Change, Capital Deepening, and TFP Growth in Japan: 1885–1970*, Appendix Table 1 (1874–1940): https://www.ier.hit-u.ac.jp/Common/publication/DP/DPS-A692.pdf
- Fukao, Makino and Settsu (2019), *Structural Change, Capital Deepening, and TFP Growth in Japan: 1885–1970*, Appendix Table 2 (1937–1970): https://www.ier.hit-u.ac.jp/Common/publication/DP/DPS-A693.pdf
- IPSS, Population Statistics of Japan 2003, Tables 1.5–1.6: https://www.ipss.go.jp/p-info/e/psj2003/psj2003.pdf
- Statistics Bureau, 2015 Population Census, historical series: https://www.stat.go.jp/english/data/kokusei/2015/poj/pdf/2015poj.pdf
- Hitotsubashi University LTES: https://d-infra.ier.hit-u.ac.jp/English/ltes/a000.html

## Units and breaks

The 1721–2010 benchmark GDP series is in 1990 international dollars. The 1937–1970 factor panel uses 1970-price yen for chain-linked GDP and capital. These are separate measurement systems and must not be joined by a direct level splice. The 1937–1970 factor panel uses 1970-price yen; JIP 2015 indices use a 2000 base; JIP 2026 uses 2015 chained-price yen. JIP 2015 supplies annual factor-input indices and period-average growth accounting over this interval, but not annual TFP contributions. Period averages are not disaggregated into annual observations. The modern SNA quarterly series is displayed separately in yen and is not converted into the 1990 international-dollar index. Its quarterly seasonally adjusted annual-rate values are not treated as annual observations.

## 2011 onward World Bank growth-linked extension

`gdp_wdi_link.csv` contains annual GDP at constant 2015 US dollars and annual population from the World Bank World Development Indicators, from 1970 through the latest common year. For 1971–2010, WDI annual GDP and population growth rates are distributed within each historical benchmark interval, with separate scale factors that preserve both endpoint GDP-per-capita/population benchmark levels. Thus the model uses annual growth information rather than log-linear interpolation in the postwar period while retaining the published benchmark levels. From 2011 onward, WDI real GDP growth is chained directly to the 2010 historical GDP level; population is chained from the 2010 benchmark population using WDI population growth rates. These values remain growth-linked estimates in the historical index unit, not independently observed annual GDP in 1990 international dollars.

The annual series distinguishes `benchmark`, `log_interpolated`, `wdi_growth_benchmark_constrained` and `wdi_growth_linked` observations. This is a transparent bridge across the statistical source change, not a direct level splice. The separate quarterly SNA growth series from 2015 Q1 onward is chained to the 2025 annual index anchor in `data/estimated/quarterly_sna_bridge.csv`. Its quarterly levels are growth-linked index equivalents, not a conversion of 2020 chain-linked yen into 1990 international dollars.

World Bank sources:
- GDP, constant 2015 US dollars (NY.GDP.MKTP.KD): https://data.worldbank.org/indicator/NY.GDP.MKTP.KD?locations=JP
- Population, total (SP.POP.TOTL): https://data.worldbank.org/indicator/SP.POP.TOTL?locations=JP

## Automatic source refresh

The model workflow refreshes the latest common annual observations for `NY.GDP.MKTP.KD` and `SP.POP.TOTL` from the World Bank API and reimports the full LTES Appendix Table 1 from the source PDF. The scheduled monthly run also refreshes the RIETI JIP 2015 and JIP 2026 workbooks. It checks for a continuous year range and growth-accounting identity, then rebuilds the annual history, growth-accounting outputs and conditional forecast. Revised source data and generated outputs are committed automatically. A failed API request or schema/range check stops the update rather than replacing the last valid series.


## Cohort-component population base and schedules

The forecast base in `../processed/population_base.json` is the Statistics Bureau final population estimate for 1 July 2026, based on the 2025 Population Census. It stores male and female population separately for 21 five-year age groups (0–4 through 100+). Age-specific fertility rates, male/female five-year survival probabilities and age-specific net-migration shares are explicit scenario assumptions in the same JSON file. Fertility is calibrated approximately to the latest annual birth count; the survival schedule is scaled to the latest aggregate death count. These calibrations do not make the age distribution of rates an official life-table estimate. The forecast advances cohorts every five years and interpolates population stocks to annual frequency. It is a conditional model, not an IPSS official projection.

## Latest official SNA observations

`sna_latest_observations.csv` records the Cabinet Office second preliminary estimate for 2026 Q3 (released 8 December 2026) and FY2025 annual estimates. The quarterly figures are seasonally adjusted annual rates; real GDP uses 2020 chain-linked prices. Fiscal-year annual figures and quarterly annualized figures are deliberately kept as separate observations. These values are displayed separately from the historical 1990 international-dollar reconstruction and are not level-spliced into it.

Source: Cabinet Office, National Accounts / Quarterly Estimates of GDP: https://www.esri.cao.go.jp/jp/sna/menu.html


## Quarterly SNA growth bridge

`data/processed/gdp_growth.csv` stores seasonally adjusted quarter-on-quarter real GDP growth rates from 2015 Q1 through 2026 Q3. The model chains these rates and scales the path so the average of 2025 Q1–Q4 equals the 2025 annual GDP index level. The result is `data/estimated/quarterly_sna_bridge.csv`. This is a transparent growth-rate bridge to the latest quarter; it does not assert that the SNA 2020 chain-linked yen level has been converted into 1990 international dollars. Official SNA real/nominal yen observations remain separately reported.


## JIP–WDI–SNA growth bridge diagnostics

`data/estimated/growth_bridge_diagnostics.csv` compares three overlapping source pairs: JIP 2015 period-average value-added growth against WDI total-economy GDP CAGR for 1970–2012; JIP 2026 annual value-added growth against WDI annual GDP growth for 1995–2022; and annual growth derived from SNA quarterly real GDP growth against WDI annual GDP growth for 2016–2025. The table reports both source rates and the percentage-point difference. JIP aggregates exclude housing and unclassified activities, while WDI/SNA cover the total economy; differences therefore diagnose scope and vintage effects and are not forced to zero.
