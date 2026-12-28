# Japan Long-Run Economic Model: Historical GDP, Growth Accounting and Conditional Forecasts

## 1. Historical GDP reconstruction

The historical GDP path covers 1721–latest available year and uses the 17 benchmark observations in Table 1 of Saito and Settsu (2024). GDP per capita is measured in 1990 international dollars and population in millions. Aggregate real GDP in million 1990 international dollars is calculated as GDP per capita multiplied by population. Benchmark years are 1721, 1804, 1846, 1874, 1890, 1909, 1920, 1930, 1940, 1947, 1950, 1960, 1970, 1980, 1990, 2000 and 2010.

GDP per capita and population are separately log-linearly interpolated between adjacent benchmarks. From 2011 through the latest common year, World Bank real GDP growth at constant 2015 US dollars is chained to the 2010 historical GDP level, with World Bank annual population observations. The current 305 annual rows contain 17 published benchmark years, 273 interpolated years through 2010 and 15 World Bank growth-linked years from 2011 to 2025. Interpolated and growth-linked values are not independently observed annual GDP in 1990 international dollars. The output's `data_class` distinguishes `benchmark`, `log_interpolated` and `wdi_growth_linked`.

## 2. Factor inputs and growth accounting, 1937–1970

Annual observations for 1937–1970 are transcribed from Appendix Table 2 of Fukao, Makino and Settsu (2019): chain-linked real GDP (1970 prices), population, working-age population (missing for selected years), gainfully occupied persons, capital stock (1970 prices), arable land, labour/capital/land income shares and TFP indices. Missing working-age observations remain missing.

Annual contributions are recalculated from adjacent-year log changes and average factor shares. GDP growth is compared with capital-share-weighted capital growth, labour-share-weighted employment growth, land-share-weighted arable-land growth and published TFP growth. The accounting residual is retained rather than forced to zero; it includes aggregation, sectoral reallocation, definitional and measurement differences.

The RIETI JIP 2015 workbook provides annual labour-input, man-hours, labour-quality, capital-services, capital-stock and capital-quality indices for 1970–2012 (2000=1.0). It also publishes eight period-average growth-accounting decompositions from 1970–75 through 2005–12 for the macro economy excluding housing and activities not elsewhere classified. These TFP and factor contributions are retained at their published period frequency; they are not interpolated into annual TFP observations.

The official RIETI JIP 2026 workbook is also transcribed for the macro aggregate code 201 (excluding housing and unclassified industries), covering 1994–2023. It provides real value added in 2015 chained prices, labour input, man-hours, labour quality, capital input, capital stock, capital quality and labour share. The complete capital/TFP panel covers 1994–2022; 2023 includes value added and labour input only. For 1995–2022, published value-added growth is decomposed into man-hours, labour quality, capital-stock, capital-quality and TFP contributions. The accounting residual is retained and checked; the components reconcile closely to published growth.

Appendix Table 1 of the same paper covers 1874–1940 and provides important early observations, but its full 37-column, 67-year table has not yet been completely transcribed into machine-readable form. The model does not claim full factor coverage for 1874–1940. For 1971–1993, JIP 2015 supplies annual factor-input indices and period-average growth accounting, but not annual TFP contributions. The period averages are not decomposed into annual values. JIP 2015 and JIP 2026 overlap in 1994–2012 and remain separate vintages rather than being level-spliced.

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

The 1721–2010 GDP benchmarks are expressed in 1990 international dollars; post-2010 levels are chained by World Bank real GDP growth rates to the 2010 anchor. The 1937–1970 factor panel uses 1970-price yen, JIP 2015 indices use a 2000 base, and JIP 2026 uses 2015 chained-price yen. Historical sources also differ in territorial coverage, population reference dates, treatment of Okinawa, employment definitions and GDP concepts across prewar and postwar periods. These panels are retained separately; no direct level splice is performed. They are also not directly spliced to modern SNA chain-volume GDP.

## 5. Automation and outputs

`scripts/refresh_wdi_data.py` refreshes GDP and population from the World Bank API; `scripts/refresh_jip2015_data.py` extracts annual factor indices and period accounting from RIETI JIP 2015; `scripts/refresh_jip2026_data.py` extracts annual factors and TFP from JIP 2026. `scripts/build_long_run.py` reconstructs historical GDP, calculates annual growth-accounting diagnostics for 1937–1970 and 1995–2022, plus JIP 2015 period averages, and generates a conditional path from the year after the latest historical observation. Outputs are `data/estimated/long_run_model.json`, `long_run_annual.csv`, `growth_accounting_1937_1970.csv`, `jip2015_growth_accounting_periods.csv` and `jip_growth_accounting.csv`. GitHub Actions refreshes WDI monthly, validates data, runs unit tests, rebuilds estimates, checks JavaScript syntax and commits revised inputs/outputs to main.

The scheduled workflow automatically refreshes World Bank GDP and population series through its API. It does not yet automatically ingest or vintage-track the complete LTES and SNA source series. Source adapters will be added only after workbook columns, price bases and publication vintages are verified.


## 6. Cohort-based population and labour scenario
The forecast splits the base population into children, working-age people and older people. Each year, one fifteenth of children move into the working-age group and one fiftieth of working-age people move into the older group. Group-specific mortality is applied; births are added to children; net migration is allocated 10%, 75% and 15% across the three groups. Labour input is derived from the working-age population relative to its base level, multiplied by a participation/hours adjustment index, and passed to the Cobb–Douglas production function. This is a simplified grouped-cohort scenario: it has no within-group age distribution and assumes uniform 15- and 50-year transitions. It is not an official population projection.

Births, mortality and migration are scenario assumptions, not observed future population values.