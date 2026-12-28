# Historical series and coverage

## Historical GDP and population benchmarks

`gdp_per_capita_benchmarks.csv` contains 17 published benchmark observations for 1721–2010 from Saito and Settsu (2024), Table 1. GDP per capita is expressed in 1990 international dollars and is multiplied by the table's corresponding population (million persons) to derive aggregate GDP in million 1990 international dollars. The benchmark years are 1721, 1804, 1846, 1874, 1890, 1909, 1920, 1930, 1940, 1947, 1950, 1960, 1970, 1980, 1990, 2000 and 2010.

The model expands the benchmark series to annual frequency using log-linear interpolation between adjacent benchmark years. The 290-row annual output is a model interpolation series, not 290 independently observed GDP values. Benchmark and interpolated years are explicitly distinguished in `data_class`.

## Factor and growth-accounting observations

`factor_panel_1937_1970.csv` transcribes the annual observations in Appendix Table 2 of Fukao, Makino and Settsu (2019): real GDP (chain-linked, 1970 prices), population, working-age population where available, gainfully occupied persons, capital stock (1970 prices), arable land, factor income shares and TFP indices. The model calculates annual growth contributions using average adjacent-year factor shares and log changes in capital, labour, land and published TFP. The residual is retained rather than forced to zero.

The 1874–1940 Appendix Table 1 is a distinct historical source table. Its full row-level extraction is not yet part of the machine-readable panel; this repository does not claim that every 1874–1940 factor series has been imported. The 1937–1970 panel above is the fully transcribed factor panel currently used for annual growth-accounting diagnostics.

## Population series

`population_benchmarks.csv` stores separate historical population observations from IPSS, Morita and Statistics Bureau series. They are not silently mixed into the GDP benchmark population series because reference dates, territory and definitions differ.

## Comparability and source links

- Saito and Settsu (2024), *Changing occupational structure and sectoral labour productivity differentials in Japan's economic growth, 1874–2010*, Table 1: https://www.ier.hit-u.ac.jp/Common/publication/DP/DPS-A757.pdf
- Fukao, Makino and Settsu (2019), *Structural Change, Capital Deepening, and TFP Growth in Japan: 1885–1970*, Appendix Table 2: https://www.ier.hit-u.ac.jp/Common/publication/DP/DPS-A693.pdf
- IPSS, Population Statistics of Japan 2003, Tables 1.5–1.6: https://www.ipss.go.jp/p-info/e/psj2003/psj2003.pdf
- Statistics Bureau, 2015 Population Census, historical series: https://www.stat.go.jp/english/data/kokusei/2015/poj/pdf/2015poj.pdf
- Hitotsubashi University LTES: https://d-infra.ier.hit-u.ac.jp/English/ltes/a000.html

## Units and breaks

The 1721–2010 benchmark GDP series is in 1990 international dollars. The 1937–1970 factor panel uses 1970-price yen for chain-linked GDP and capital. These are separate measurement systems and must not be joined by a direct level splice. Annual SNA after 1970 and the modern quarterly GDP series remain separate until an explicit bridge table documents the price basis, territory, accounting concept and benchmark revisions.

## 2011 onward World Bank growth-linked extension

`gdp_wdi_link.csv` contains annual GDP at constant 2015 US dollars and annual population from the World Bank World Development Indicators. It currently covers 2010–2025 and is refreshed from the World Bank API by `scripts/refresh_wdi_data.py` on the monthly workflow. The 2010 value is used only as a growth-rate anchor. For 2011 onward, the model multiplies the 2010 historical GDP level (million 1990 international dollars) by the ratio of the World Bank constant-2015-dollar GDP level to its 2010 value. Population is taken from the corresponding World Bank annual series. This creates a continuous growth-linked level in the historical index unit; it does not mean that World Bank GDP was originally measured in 1990 international dollars.

The linked years are marked `wdi_growth_linked`, distinct from the 17 published historical GDP-per-capita benchmarks and the 273 interpolated years through 2010. This is a transparent bridge across the statistical source change, not a direct level splice. The separate quarterly GDP dataset from 2015 onward remains available in the quarterly model and is not yet reconciled quarter-by-quarter with the WDI annual series.

World Bank sources:
- GDP, constant 2015 US dollars (NY.GDP.MKTP.KD): https://data.worldbank.org/indicator/NY.GDP.MKTP.KD?locations=JP
- Population, total (SP.POP.TOTL): https://data.worldbank.org/indicator/SP.POP.TOTL?locations=JP

## Automatic source refresh

The monthly GitHub Actions run downloads the latest common annual observations for `NY.GDP.MKTP.KD` and `SP.POP.TOTL` from the World Bank API, checks for a continuous year range and refuses a rollback, then rebuilds the annual history, growth-accounting outputs and conditional forecast. Revised source data and generated outputs are committed automatically. A failed API request or schema/range check stops the update rather than replacing the last valid series.
