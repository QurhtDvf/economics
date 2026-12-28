# China (CHN) — Historical Macroeconomic Data Archive

This archive preserves China's long-run GDP, population, capital-stock and labour-input series with their source vintages, price bases and estimation classes.

## Source architecture

- **Maddison Project Database 2023 (MPD 2023):** historical GDP per capita and population estimates. The original workbook is retained in data/raw; the China-only extract is data/historical/mpd2023_china.csv. The workbook's complete Sources sheet is preserved as data/historical/mpd2023_sources.csv.
- **Penn World Table 11.0 (PWT 11.0):** modern national-accounts output, capital stock, population, employment, hours, human capital and factor shares, 1952–2023. The original workbook is retained in data/raw; the China-only extract is data/historical/pwt110_china.csv.
- **National Bureau of Statistics of China (NBS):** current-price GDP from the 2016 GDP revision table (1952–1977), the 2012 Statistical Yearbook HTML table (1978–2011), 2025 Yearbook OCR observations (2012–2024), and latest releases; real-GDP growth rates from the 2016 revision table (1953–1977), the 2025 Yearbook (1978–2024), and the final-verified 2025 release; historical population from the 2012 Statistical Yearbook; historical employment anchors from the 2009 Statistical Yearbook; and annual population/employment observations from the NBS SDDS table for 2005–2025. Latest GDP, population, employment and investment values are separately recorded from NBS releases in `data/historical/nbs_official_annual.csv`.

## Official real-GDP bridge

The official real-GDP series is constructed separately from nominal GDP and from the international comparison series:

- Sources: (1) NBS 2016 GDP revision announcement, which publishes constant-price GDP growth rates for 1953–2015 and current-price GDP levels from 1952; (2) NBS China Statistical Yearbook 2025, National Accounts table 3-4, **Indices of Gross Domestic Product (preceding year = 100)**, covering 1978–2024; and (3) the NBS final-verified 2025 growth rate.
- The official annual volume chain covers **1952–2025**. For 1953–1977 it uses the published NBS 2016 historical growth rates; from 1978 it prefers the newer 2025 Yearbook annual indices. The 1952 volume index is back-chained from the 1953 growth rate. The source-vintage break is explicit in `nbs_real_gdp_growth_source`; it is not hidden by treating the 2016 table as if it were a 2025 revision.
- OCR-extracted 2025 Yearbook indices for overlapping years are cross-checked against the structured NBS 2016 revision table. Only cells with a discrepancy greater than 2% are replaced by the 2016 official observation, and the source vintage is recorded. This corrects OCR column-alignment errors without silently replacing the newer Yearbook vintage wholesale.
- The annual volume index is chained multiplicatively and rebased to 2020 = 100. The 2020 NBS current-price GDP level from the latest Yearbook vintage is used as the 2020-price CNY scale anchor; because the reference year is 2020, current-price and 2020-price values coincide for that anchor year.
- The 2024 table index is cross-checked against the final-verified 5.0% growth rate. For 2023, the preferred series uses the revised 2025 Yearbook index (105.4), not the 5.2% preliminary growth figure published in the 2024 preliminary bulletin; NBS subsequently revised historical GDP data following the Fifth National Economic Census. The final-verified 2025 constant-price growth rate extends the series through 2025.
- The derived fields are `nbs_real_gdp_growth_index_previous_year_100`, `nbs_real_gdp_growth_percent`, `nbs_real_gdp_growth_source`, `nbs_real_gdp_index_2020_100`, and `nbs_real_gdp_2020_100m_cny`. The NBS 2016 historical growth extract is retained in `nbs_real_gdp_growth_1953_2015.csv`; final-verified release growth rates are retained separately in `nbs_release_real_gdp_growth_percent`.
- MPD reconstructions remain a separate historical series before 1952. PWT 11.0 real GDP remains a separate international benchmark in its own price basis. It is used for comparison and model calibration, not mechanically concatenated with NBS constant-2020-price GDP.

## Interpretation and limits

1. MPD values are historical reconstructions, not direct annual statistical observations. The derived annual panel uses log-linear interpolation only between published MPD anchors, never extrapolates beyond the first or last anchor, and marks GDP-per-capita and population classifications separately.
2. MPD GDP per capita and population are in 2011 international dollars and thousands of persons. GDP is derived as GDP per capita multiplied by population and converted to million international dollars.
3. PWT national-accounts GDP (`rgdpna`) and capital stock (`rnna`) are kept in their own constant 2021 national-price units (millions of 2021 US dollars). They are not spliced onto the MPD series.
4. PWT population and employment are in millions; average annual hours, human-capital index, depreciation rate and factor shares retain PWT definitions. PWT `rkna` is the capital-services index (2021=1), not the capital stock.
5. NBS GDP at current prices is retained as a separate official nominal series: the 2016 revision table supplies 1952–1977, the 2012 Yearbook HTML table supplies 1978–2011, the 2025 Yearbook OCR supplies 2012–2024, and the latest revised/final-verified releases override 2023–2025. The annual panel field `nbs_official_gdp_current_100m_cny` prefers the published Yearbook observation for each year and the revised/final-verified NBS release where available. These nominal values are not mechanically chained to PWT constant-price GDP or MPD international-dollar GDP. The NBS real-GDP growth / volume-index series is a distinct measure and must be used for real-output chaining rather than treating nominal levels as real GDP.
6. NBS population and employment are separate official series. The annual panel carries historical Yearbook anchors before 2005 and annual NBS SDDS observations for 2005–2025, with latest NBS releases taking precedence where present. Before 2005, only identifiable historical Yearbook observations are retained; no missing years are interpolated. The 2011–2019 population and employment observations in the SDDS table are marked as revised after the Seventh National Population Census.
7. NBS total fixed-asset investment is retained from historical Yearbook observations (from 1981 where published) and the latest official releases through 2025. It is kept separate from national-accounts gross fixed capital formation (GFCF); the two concepts are not interchangeable.
8. Original Yearbook GDP and real-GDP-growth table images and their OCR text are preserved under `data/raw/nbs_statistical_yearbook_2025/` and `data/historical/nbs_yearbook_ocr/`. OCR-derived observations carry an explicit `published_nbs_yearbook_observation_ocr` class; they are not silently treated as exact machine-readable source values.
9. The archive is not a complete annual NBS macroeconomic panel for every indicator back to 1949. The annual panel exposes each official NBS series in its own columns; missing observations remain blank and are never represented as zero or silently filled from PWT/MPD. PWT remains the separate real-output and capital-stock benchmark for 1952–2023.

## Official NBS coverage

| Indicator | Official NBS coverage in this archive | Treatment |
|---|---|---|
| Current-price GDP | 1952–2025 | 1952–1977 NBS 2016 revision table; 1978–2011 Yearbook HTML; 2012–2024 Yearbook OCR; 2023–2025 latest releases override overlapping years |
| Real GDP volume | 1952–2025 | 1953–1977 NBS 2016 revision growth rates; 1978–2024 NBS Yearbook 2025 indices; 2025 final-verified growth; chained to 2020=100 |
| Population | 1949–2025 | Historical Yearbook observations before 2005; annual SDDS series from 2005 |
| Employment | 1952–2025 | Historical Yearbook anchors before 2005; annual SDDS series from 2005 |
| Fixed-asset investment | 2024–2025 | Latest verified NBS releases only; historical Yearbook table not yet transcribed |
| Capital stock | No long-run NBS capital-stock series currently integrated | PWT `rnna` remains a separate international-database estimate; it is not labelled as NBS data |

The NBS official real-GDP chain now covers 1952–2025. The pre-1978 growth observations use the NBS 2016 revision vintage, while 1978 onward uses the newer Yearbook 2025 index series; the source-vintage distinction remains explicit. MPD historical reconstructions are retained separately before 1952. Historical population and employment before 2005 are published benchmark observations, not a complete annual series. The source and data-class columns make these distinctions explicit.

## Official NBS extracts

- `data/historical/nbs_official_annual.csv`: latest NBS GDP, population, employment and fixed-asset-investment releases.
- `data/historical/nbs_gdp_long_run.csv`: NBS current-price GDP observations from the 2016 revision table, 2012 Yearbook HTML table and 2025 Yearbook OCR.
- `data/historical/nbs_fixed_asset_investment_long_run.csv`: NBS fixed-asset-investment observations, with source-defined coverage breaks.
- `data/derived/china_long_run_annual.csv`: annual master panel with historical NBS GDP, population, employment and fixed-asset-investment observations alongside separately labelled MPD and PWT series.
- `data/historical/nbs_population_long_run.csv`: 2012 Yearbook population anchors and annual SDDS observations for 2005–2025.
- `data/historical/nbs_employment_long_run.csv`: historical Yearbook employment anchors and annual SDDS observations for 2005–2025.
- `data/historical/nbs_real_gdp_growth_1953_2015.csv`: structured NBS 2016 historical real-GDP growth rates, retained with source URLs and data-vintage labels.
- `data/historical/nbs_yearbook_ocr/`: retained OCR text for the GDP and real-GDP-growth Yearbook tables.
- `data/raw/nbs_statistical_yearbook_2025/`: original NBS Yearbook table images.

## Reproducibility

Run:

```bash
python -m pip install -r historical/countries/CHN/scripts/requirements.txt
python historical/countries/CHN/scripts/build_data.py
```

The build downloads the fixed MPD 2023 and PWT 11.0 workbooks from DataverseNL, verifies the MPD SHA-1 published by DataverseNL, retains the original workbooks, extracts China rows and writes checksummed outputs to data/manifest.json.

## Citations

MPD 2023 is licensed CC BY 4.0 and requires the original country papers to be cited when charting a country-specific series. The MPD workbook's Sources sheet is preserved in data/historical/mpd2023_sources.csv. Its China-specific references include:

- Broadberry, Stephen, Hanhui Guan and David Daokui Li (2018), “China, Europe, and the Great Divergence: A Study in Historical National Accounting, 980–1850,” *The Journal of Economic History*, 78(4), 955–1000. [https://doi.org/10.1017/S0022050718000529](https://doi.org/10.1017/S0022050718000529).
- Xu, Yi, Zhihong Shi, Bas van Leeuwen, Yuping Ni, Zipeng Zhang and Ye Ma (2017), “Chinese National Income, ca. 1661–1933,” *Australian Economic History Review*, 57(3), 368–393. [https://doi.org/10.1111/aehr.12127](https://doi.org/10.1111/aehr.12127).
- Wu, Harry X. (2014), “China’s Growth and Productivity Performance Debate Revisited: Accounting for China’s Sources of Growth with a New Data Set,” The Conference Board Economics Program Working Paper Series, EPWP #14-01. [Working paper](https://www.conference-board.org/pdf_free/workingpapers/EPWP1401.pdf).

Database references:

- Bolt, Jutta and Jan Luiten van Zanden (2024), “Maddison style estimates of the evolution of the world economy: A new 2023 update,” *Journal of Economic Surveys*. DOI: [10.1111/joes.12618](https://doi.org/10.1111/joes.12618). MPD 2023, CC BY 4.0.
- Feenstra, Robert C., Robert Inklaar and Marcel P. Timmer (2015), “The Next Generation of the Penn World Table,” *American Economic Review*, 105(10), 3150–3182. PWT 11.0, CC BY 4.0.
- National Bureau of Statistics of China, “Bulletin on the Revision of Annual GDP Data for 2023,” 2024-12-27: [NBS 2023 revision](https://www.stats.gov.cn/english/PressRelease/202412/t20241231_1958128.html).
- National Bureau of Statistics of China, “Statistical Communiqué on the 2024 National Economic and Social Development,” 2025-02-28: [NBS 2024 communiqué](https://www.stats.gov.cn/english/PressRelease/202502/t20250228_1958822.html).
- National Bureau of Statistics of China, China Statistical Yearbook 2025, historical GDP and real-GDP-growth tables: [Yearbook 2025](https://www.stats.gov.cn/sj/ndsj/2025/indexeh.htm).
- National Bureau of Statistics of China, China Statistical Yearbook 2012, GDP at current prices: [table C0201e](https://www.stats.gov.cn/sj/ndsj/2012/html/C0201e.htm).
- National Bureau of Statistics of China, China Statistical Yearbook 2012, population and its composition: [table D0301e](https://www.stats.gov.cn/sj/ndsj/2012/html/D0301e.htm).
- National Bureau of Statistics of China, China Statistical Yearbook 2012, total investment in fixed assets (1995–2011): [table F0502e](https://www.stats.gov.cn/sj/ndsj/2012/html/F0502e.htm). The CSV records the annual communiqué URL for each 2012–2025 observation.
- National Bureau of Statistics of China, latest fixed-asset-investment releases: [2023](https://www.stats.gov.cn/english/PressRelease/202402/t20240228_1947918.html), [2024](https://www.stats.gov.cn/english/PressRelease/202502/t20250228_1958822.html), [2025](https://www.stats.gov.cn/english/PressRelease/202602/t20260228_1962661.html).
- National Bureau of Statistics of China, China Statistical Yearbook 2009, table 4-3 (historical employment): [table 4-3](https://www.stats.gov.cn/sj/ndsj/2009/html/E0403e.htm).
- National Bureau of Statistics of China, SDDS Real Sector: Time Series Data, annual population and employment 2005–2025: [SDDS annual data](https://www.stats.gov.cn/english/Statisticaldata/nsdp/201508/t20150831_1238096.html).
- National Bureau of Statistics of China, “Announcement on the Final Verification of GDP in 2024,” 2025-12-26: [NBS 2024 release](https://www.stats.gov.cn/sj/zxfb/202512/t20251226_1962144.html).
- National Bureau of Statistics of China, “Announcement on the Final Verification of GDP in 2025,” 2026-12-28: [NBS 2025 release](https://www.stats.gov.cn/sj/zxfb/202612/t20261228_1966164.html).

Data vintages are not silently merged. The original workbooks, source-reference sheet and generated extracts are retained so future model development can reproduce the transformations.
