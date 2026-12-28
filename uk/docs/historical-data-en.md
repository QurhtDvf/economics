# UK Historical Economic Data: Ingestion and Integration

The pipeline downloads source observations, preserves raw files and produces a provenance-aware long-format observation ledger.

| Period | Core source | Coverage |
|---|---|---|
| 1086 | Bank of England Millennium of Macroeconomic Data | Domesday-derived benchmark; not an annual GDP observation |
| 1270–1870 | Broadberry et al., British Economic Growth 1270–1870 | Research estimates for GDP, population, agriculture, industry, services and real wages |
| 1750–1920 | Feinstein / Pollard, Studies in Capital Formation | Capital formation and capital stocks |
| 1855–1965 | Feinstein (1972) | Historical national income, expenditure and output accounts |
| Modern period | ONS / Bank of England | GDP, GFCF, population, industry GVA and capital stocks |

The Bank of England Millennium v3.1 annual, quarterly and monthly CSVs form the historical macro backbone. ONS downloads are included for real GDP (ABMI), real gross fixed capital formation (NPQT), population (UKPOP), agriculture GVA (KL8S), manufacturing GVA (KL8V), construction GVA (KL9D) and total gross capital stock (MLR2).

Run:

```bash
cd uk
python scripts/ingest_historical_data.py
python -m unittest discover -s tests -v
```

Outputs are stored under `data/historical/`: raw downloads, normalized frequency files, `observations_long.csv` and `summary.json`. Research workbooks are preserved byte-for-byte. Their tables must be mapped to model variables only after inspecting sheet labels, units, territorial coverage, price bases and classification notes. The ingestion process deliberately does not guess spreadsheet mappings or inject unverified values into DSGE calibration.

Territorial labels initially distinguish England, Great Britain, the United Kingdom of Great Britain and Ireland, the 1921 partition transition and post-partition UK. These labels do not replace source-specific geographical definitions. Historical estimates remain `reconstructed`; ONS series remain `observed`. Do not splice across price bases, seasonal adjustment, frequencies, industrial classifications or territorial definitions without explicit reconciliation. Missing values are not zero. Do not expand the 1086 Domesday benchmark into annual GDP values.

Sources: [Bank of England](https://www.bankofengland.co.uk/statistics/research-datasets), [ESCoE National Accounts](https://www.escoe.ac.uk/research/historical-data/national-accounts-2/), [ESCoE Capital and Productivity](https://www.escoe.ac.uk/research/historical-data/capital-and-productivity/), [ONS](https://www.ons.gov.uk/economy/nationalaccounts/uksectoraccounts/datasets/unitedkingdomeconomicaccountsmainaggregates/current).
