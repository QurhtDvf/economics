# UK Historical Economic Data: Ingestion and Integration Protocol

## Data architecture

Do not treat 1086–present as one homogeneous observed-GDP series. Preserve archival benchmarks, scholarly reconstructions, contemporary official statistics and modern ONS observations as distinct statuses. Record territory, price basis, industrial classification, accounting system and statistical vintage.

## Principal source material

| Period | Source | Main variables and use |
|---|---|---|
| 1086 | Domesday-derived benchmark (BoE Millennium / James Walker) | Population and taxable-resource benchmark; not annual GDP |
| 1270–1870 | Broadberry, Campbell, Klein, Overton and van Leeuwen | GDP, population, agriculture, industry, services and labour productivity |
| 1838–2025 | ONS historical population estimates | Long-run total and regional population tables; inspect age/sex detail in the workbook |
| 1841 | Horrell, Humphries and Weale | Historical input-output structure |
| 1842–1920 | Solomou and Thomas | Revised income-side GDP estimates |
| 1855–1965 | Feinstein (1972) | National income, expenditure, output, population and labour force |
| 1750–1920 | Feinstein and Pollard | Capital formation, gross/net capital stocks and net trade |
| 1920–1990 | Sefton and Weale | Balanced national accounts |
| 1948–1997 | Reconstructed pre-ESA95 Blue Book | Official historical national accounts |
| 1990s onward | ONS Blue Book / UK Economic Accounts | GDP, GVA, investment, employment and capital stocks |

The Bank of England Millennium v3.1 is a long-run compilation containing a Domesday-derived benchmark. The DataHub mirror provides 65 annual, 48 quarterly and 26 monthly headline series. It combines estimates from different sources and must not be mistaken for a single primary statistical series.

## Download and extraction

```bash
cd uk
python -m pip install -r requirements.txt
python scripts/ingest_historical_data.py
python scripts/extract_research_workbooks.py
python scripts/build_reconstructed_series.py
python scripts/calibrate_historical_model.py
python scripts/build_historical_model_panel.py
python scripts/run_model.py --scenario baseline --years 40 --calibration historical
python -m unittest discover -s tests -v
```

Outputs:
- `data/historical/raw/`: downloaded source CSV and workbooks
- `millennium_annual.csv` and related frequency files: normalized BoE observations
- `ons_series.csv` and `ons_download_status.json`: ONS data and per-series download status
- `research_workbook_inventory.json`: workbook download inventory
- `research_tables/`: cell-preserving CSV extraction by worksheet
- `reconstructed_observations.csv`: explicitly mapped Broadberry, Feinstein, Sefton-Weale, legacy ONS Blue Book and ONS population series
- `historical_observations_long.csv`: merged ledger retaining source-level provenance
- `historical_calibration.json`: auditable parameter estimates from income, capital, labour and population data
- `tfp_residual_history.csv`: annual long-run productivity residual estimates
- `data/derived/baseline_historical_calibrated.json`: 40-year DSGE path using historical-data calibration
- `input_output_1841.csv`, `industry_accounts_1841.csv`, `input_output_coefficients_1841.csv` and `input_output_coefficients_1841_4sector.csv`: 1841 inter-industry matrix and industry accounts
- `historical_model_panel.csv` and `.json`: source-separated candidate model-input panel
- `research_table_inventory.json`: worksheet names, dimensions and extraction status
- `observations_long.csv` and `summary.json`: provenance-aware observation ledger and coverage

Workbook extraction preserves cell values and positions. It does not infer column meanings or silently map arbitrary cells into GDP, employment or investment variables. Titles, notes, units, territory and price basis must be reviewed before mapping to model variables.

## ONS series

The registered modern series include real GDP (ABMI), real gross fixed capital formation (NPQT), population (UKPOP), agriculture, manufacturing, construction and services GVA volume indices (L2KL, L2KX, L2N8, L2NC), industry GVA chained-volume levels (KL8S, KL8V, KL9D), aggregate GVA (ABMM) and gross capital stock (MLR2), net capital stock (MLR3), consumption of fixed capital (CIHA), employment level (MGRZ), employment rate (LF24), total actual weekly hours (YBUS) and average actual weekly hours (YBUV). L2K* codes are volume indices, while KL8S/KL8V/KL9D are chained-volume £m levels, not current-price values. MLR2 begins in 1995 and cannot replace historical capital estimates from 1750. If ONS rate limits or temporary failures occur, record the affected series and continue ingesting other source material.

## Territory and statistical bridges

The 1086 Domesday observation is an England benchmark. Medieval reconstructions from 1270 primarily cover England. Broadberry's GDP and population tables label a Great Britain aggregate from 1700; retain that source-defined aggregation for 1700–1706 without confusing it with the constitutional Union in 1707. For generic Bank of England territory labels, Great Britain begins after the 1707 Union; after the 1801 Union it is the United Kingdom of Great Britain and Ireland. Some sources provide two alternative definitions for 1920, one including all Ireland and another aligned with the later Northern Ireland definition. Do not mechanically splice these to post-1922 UK data.

The 1841 Horrell, Humphries and Weale input-output table is included as a single-year benchmark for inter-industry structure, not as a continuous annual input-output series. ONS population estimates from 1838 to 2025 provide an official benchmark to cross-check the long-run Bank of England population series.

Feinstein explicitly provides two definitions for 1920 and documents the statistical consequences of the Irish Free State transition. Preserve both definitions as a bridge rather than collapsing them into a single value.

## Model integration rules

1. Keep real-GDP price bases, market-price/factor-cost concepts, chain-volume methods and reference years distinct.
2. Map industrial GVA across SIC revisions using an explicit concordance; never mix index and monetary-level series.
3. Distinguish employment, labour force, hours worked and occupational composition.
4. Treat gross fixed capital formation as a flow, capital stock as a stock, and depreciation separately. Calibrate the GFCF/GDP ratio, net-capital-stock/GDP ratio and ONS depreciation rate as distinct quantities.
5. Labour input uses total actual hours as well as headcount. Employment/population sets the initial effective labour-supply ratio, average actual hours sets the base-year hours factor, and labour-input growth is total-hours growth less population growth.
6. Preserve 1086 as a benchmark; do not interpolate it into an annual time series.
7. Missing values are not zero. Any interpolation or imputation must be a separate derived series with method and uncertainty documented.
8. Label data as `observed`, `reconstructed`, `calibrated` or `scenario`.

## Sources

- [Bank of England research datasets](https://www.bankofengland.co.uk/statistics/research-datasets)
- [ESCoE National Accounts](https://www.escoe.ac.uk/research/historical-data/national-accounts-2/)
- [ESCoE Capital and Productivity](https://www.escoe.ac.uk/research/historical-data/capital-and-productivity/)
- [ESCoE Population, Employment and Unemployment](https://www.escoe.ac.uk/research/historical-data/costs-prices-and-the-labour-market/)
- [ESCoE Industry and the Supply Side](https://www.escoe.ac.uk/research/historical-data/industry-and-the-supply-side/)
- [ONS UK Economic Accounts](https://www.ons.gov.uk/economy/nationalaccounts/uksectoraccounts/datasets/unitedkingdomeconomicaccountsmainaggregates/current)
