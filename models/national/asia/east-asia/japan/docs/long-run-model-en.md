# Japan Long-Run Economic Model: Historical GDP, Growth Accounting and Conditional Forecasts

## 1. Historical GDP reconstruction

The historical GDP path covers 1721–latest available year and uses the 17 benchmark observations in Table 1 of Saito and Settsu (2024). GDP per capita is measured in 1990 international dollars and population in millions. Aggregate real GDP in million 1990 international dollars is calculated as GDP per capita multiplied by population. Benchmark years are 1721, 1804, 1846, 1874, 1890, 1909, 1920, 1930, 1940, 1947, 1950, 1960, 1970, 1980, 1990, 2000 and 2010.

Remaining gaps between benchmarks are log-linearly interpolated. For non-benchmark years from 1885–1940, the model instead uses the annual GDP-per-capita and population estimates in Appendix Table 1; published Saito and Settsu (2024) benchmark observations take precedence at benchmark years. For 1971–2010, annual World Bank real GDP and population growth rates are distributed within each historical benchmark interval, with separate scaling factors that preserve both published endpoint GDP and population levels. From 2011 through the latest common year, World Bank real GDP growth at constant 2015 US dollars is chained to the 2010 historical GDP level. Population is chained from the 2010 published benchmark population using World Bank population growth rates. The 305 annual rows contain 17 published benchmark years, 51 annual Appendix Table 1 estimates, 186 log-interpolated years, 36 WDI-growth years constrained to historical benchmark endpoints, and 15 WDI-growth-linked years from 2011 to 2025. Interpolated and growth-linked values are not independently observed annual GDP in 1990 international dollars. The output's `data_class` distinguishes `benchmark`, `appendix1_annual_estimate`, `log_interpolated`, `wdi_growth_benchmark_constrained` and `wdi_growth_linked`.

## 1.1 Quarterly GDP extension

Cabinet Office SNA seasonally adjusted quarter-on-quarter real GDP growth rates from 2015 Q1 through 2026 Q3 are chained and normalized so that the average of the four 2025 quarterly levels equals the 2025 annual level in the long-run series. This connects the quarterly growth path through Q3 2026 to the annual historical index. The resulting quarterly levels are growth-linked index equivalents in the historical series unit; they are not a conversion of 2020 chain-linked yen SNA levels into 1990 international dollars. Official quarterly yen amounts remain separately displayed.

## 2. Historical growth accounting, 1874–1940 and 1937–1970

The complete 37-column, 67-year Appendix Table 1 (1874–1940) of Fukao, Makino and Settsu (2019) is imported from the source paper PDF, preserving original missing-value marks. The annual macro panel for 1885–1940 is derived where chain-linked GDP, employment, capital stock, arable land, macro factor shares and macro TFP are all published. The 1874–1884 rows retain the available population, employment and land observations, but are not treated as complete GDP/capital/TFP observations.

Appendix Table 1 GDP and capital are in 1934–36 average prices. Its 1937–1940 observations overlap with the separate Appendix Table 2 panel for 1937–1970; the two vintages are displayed independently rather than spliced.

Annual observations for 1937–1970 are transcribed from Appendix Table 2 of Fukao, Makino and Settsu (2019): chain-linked real GDP (1970 prices), population, working-age population (missing for selected years), gainfully occupied persons, capital stock (1970 prices), arable land, labour/capital/land income shares and TFP indices. Missing working-age observations remain missing.

Annual contributions are recalculated from adjacent-year log changes and average factor shares. GDP growth is compared with capital-share-weighted capital growth, labour-share-weighted employment growth, land-share-weighted arable-land growth and published TFP growth. The accounting residual is retained rather than forced to zero; it includes aggregation, sectoral reallocation, definitional and measurement differences.

The RIETI JIP 2015 workbook provides annual labour-input, man-hours, labour-quality, capital-services, capital-stock and capital-quality indices for 1970–2012 (2000=1.0). It also publishes eight period-average growth-accounting decompositions from 1970–75 through 2005–12 for the macro economy excluding housing and activities not elsewhere classified. These TFP and factor contributions are retained at their published period frequency; they are not interpolated into annual TFP observations.

The official RIETI JIP 2026 workbook is also transcribed for the macro aggregate code 201 (excluding housing and unclassified industries), covering 1994–2023. It provides real value added in 2015 chained prices, labour input, man-hours, labour quality, capital input, capital stock, capital quality and labour share. The complete capital/TFP panel covers 1994–2022; 2023 includes value added and labour input only. For 1995–2022, published value-added growth is decomposed into man-hours, labour quality, capital-stock, capital-quality and TFP contributions. The accounting residual is retained and checked; the components reconcile closely to published growth.

For 1971–1993, JIP 2015 supplies annual factor-input indices and period-average growth accounting, but not annual TFP contributions. The period averages are not decomposed into annual values. JIP 2015 and JIP 2026 overlap in 1994–2012 and remain separate vintages rather than being level-spliced.

## 3. Production function and forecast

The supply-side model uses a Cobb–Douglas production function:

[
Y_t=A_tK_t^{\alpha}L_t^{1-\alpha}
]

Capital follows the perpetual-inventory equation:

[
K_t=(1-\delta)K_{t-1}+I_t
]

Growth accounting is:

[
\Delta\ln Y_t=\Delta\ln A_t+\alpha\Delta\ln K_t+(1-\alpha)\Delta\ln L_t
]

The conditional forecast uses the year after the latest historical observation as its base year (2026 with the current data) and normalizes GDP, capital, TFP and labour-input indices to 100. Population growth is kept separate from the participation/hours adjustment to labour-input growth. Users can vary investment growth, depreciation, capital share, TFP growth, population growth and participation/hours adjustment. Initial investment is not observed and is provisionally set to initial capital index multiplied by depreciation. The resulting path is a conditional scenario, not an official forecast.

## 4. Price bases, geography and statistical breaks

The 1721–2010 GDP benchmarks are expressed in 1990 international dollars. Annual 1971–2010 paths use WDI growth rates constrained to the published benchmark endpoints; post-2010 levels are chained by World Bank real GDP growth rates to the 2010 anchor. Appendix Table 1 uses 1934–36 average-price yen, the 1937–1970 Appendix Table 2 factor panel uses 1970-price yen, JIP 2015 indices use a 2000 base, and JIP 2026 uses 2015 chained-price yen. Historical sources also differ in territorial coverage, population reference dates, treatment of Okinawa, employment definitions and GDP concepts across prewar and postwar periods. These panels are retained separately; no direct level splice is performed. They are not directly level-spliced to modern SNA chain-volume GDP. Quarterly SNA quarter-on-quarter growth is used only to extend the index from the 2025 annual anchor; official yen levels remain a separate series. The JIP 2015 period averages, JIP 2026 annual value-added growth and annual growth derived from SNA quarterly rates are compared with WDI over their overlap periods. Differences are recorded in `growth_bridge_diagnostics.csv` as a statistical-scope and definition diagnostic, not as a level-splicing formula.

## 5. Automation and outputs

`scripts/refresh_ltes_appendix_table1.py` extracts all 67 rows and 37 numbered columns of Appendix Table 1 and derives the 1885–1940 macro factor panel. `scripts/refresh_wdi_data.py` refreshes GDP and population from 1970 onward through the World Bank API; `scripts/refresh_jip2015_data.py` extracts annual factor indices and period accounting from RIETI JIP 2015; `scripts/refresh_jip2026_data.py` extracts annual factors and TFP from JIP 2026. `scripts/build_long_run.py` reconstructs historical GDP, calculates annual growth-accounting diagnostics for 1937–1970 and 1995–2022, plus JIP 2015 period averages, and generates a conditional path from the year after the latest historical observation. Outputs are `data/estimated/long_run_model.json`, `long_run_annual.csv`, `growth_accounting_1885_1940.csv`, `growth_accounting_1937_1970.csv`, `quarterly_sna_bridge.csv`, `growth_bridge_diagnostics.csv`, `jip2015_growth_accounting_periods.csv` and `jip_growth_accounting.csv`. GitHub Actions refreshes WDI monthly, validates data, runs unit tests, rebuilds estimates, checks JavaScript syntax and commits revised inputs/outputs to main.

The scheduled workflow refreshes the World Bank GDP/population bridge, reimports the complete LTES Appendix Table 1 from the source PDF, and refreshes the official RIETI JIP 2015 and JIP 2026 workbooks. It validates source coverage, growth-accounting identities and model tests before rebuilding outputs. Cabinet Office SNA data remain a separately curated source: `scripts/refresh_gdp.py` downloads the raw official CSV for review, while the processed quarterly growth series and latest yen-denominated observations are updated only after the source layout and vintage are checked. The quarterly bridge is rebuilt from `data/processed/gdp_growth.csv`; raw SNA data are not silently parsed or level-spliced.


## 6. Cohort-component population and labour scenario
The population base uses the Statistics Bureau's final estimate for 1 July 2026, based on the 2025 Population Census. The 21 five-year age groups from 0–4 through 100+ are stored separately for males and females in `data/processed/population_base.json` and form the initial population stock.

The forecast engine advances cohorts in five-year steps. It applies age- and sex-specific five-year survival probabilities, moves survivors into the next age band, and retains survivors in the terminal 100+ group. Births are calculated by applying age-specific fertility rates to women aged 15–49 and are added to the 0–4 group using the assumed sex ratio at birth. Net migration is split equally by sex and allocated across age groups using the model schedule. Five-year population stocks are linearly interpolated to annual frequency for labour and GDP calculations.

Fertility rates, male/female survival probabilities and age-specific migration shares are explicit model assumptions stored in `population_base.json`; they are not official future population estimates. The UI exposes a fertility multiplier and annual net migration. Working-age population is the sum of ages 15–64; labour input follows its relative change multiplied by the participation/hours adjustment. The model is a conditional cohort-component scenario, not an official IPSS projection.

## 7. Latest SNA observations
The page displays the Cabinet Office second preliminary estimate for Q3 2026, released 8 December 2026: real GDP of ¥604.4 trillion and nominal GDP of ¥698.9 trillion. These are seasonally adjusted annual rates; real GDP is in 2020 chain-linked prices. It also displays FY2025 annual estimates of ¥599.7 trillion real and ¥679.5 trillion nominal. Quarterly and fiscal-year values are shown separately because their reference periods and annualization differ. Neither series is level-spliced to the 1990 international-dollar historical reconstruction or the World Bank growth-linked extension. Source values and metadata are retained in `data/historical/sna_latest_observations.csv`.
