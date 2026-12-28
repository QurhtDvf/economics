# UK Long-Run Economic Model

[Japanese model](https://qurhtdvf.github.io/economics/uk/) | [English dashboard](https://qurhtdvf.github.io/economics/uk/en/)

An executable annual dynamic-equilibrium framework linking UK demographics, labour, capital, productivity, energy, fiscal and monetary policy, and trade.

## Included
- A deterministic nonlinear DSGE/RBC transition-path core connecting households, firms, government, monetary policy and the external sector.
- Scenario runs for ageing, productivity, fiscal expansion, trade disruption and energy transition.
- Python execution that writes model output to JSON, plus bilingual dashboards that read the generated output.
- Historical calibration of gross investment share, net capital-output ratio and depreciation from observed ONS GDP, GFCF, net capital stock and consumption of fixed capital.
- A provenance-aware historical-data schema separating observed, reconstructed, calibrated and scenario values.
- An independent FLAIR-inspired Level/Shape and Ridge forecasting experiment. It is not an official port of Mellon-Inc/FLAIR.

Historical source ingestion is available via `python scripts/ingest_historical_data.py`, followed by `python scripts/extract_research_workbooks.py`; see [the data protocol](docs/historical-data-en.md). It downloads the Bank of England Millennium dataset and current ONS GDP, population, investment, industry GVA and capital-stock series, while preserving source workbooks for explicit mapping.

Run with Python 3.10+:
```bash
cd uk
python scripts/run_model.py --scenario baseline --years 40
python -m unittest discover -s tests -v
```

Production: \(Y_t=A_tK_t^\alpha L_t^{1-\alpha-\nu}(E_t\eta_t)^\nu\). Capital: \(K_{t+1}=(1-\delta)K_t+I_t\). Goods market: \(Y_t=C_t+I_t+G_t+NX_t\). The first release is a deterministic transition-path core, not a fully solved stochastic rational-expectations DSGE or Bayesian estimation system. Full household Euler optimization, endogenous structural change and OLG/HANK remain extensions.

Historical territory must be explicit: England in the medieval/early modern reconstructions; Great Britain after 1707; the United Kingdom of Great Britain and Ireland after 1801; retain both 1920 definitions, and use a post-partition UK from 1922. Domesday is an archival benchmark, not an annual GDP observation. Do not splice series across territorial, price-basis or classification breaks without documenting them.

Data status: `observed`, `reconstructed`, `calibrated`, or `scenario`. Missing values are not zero. Calibration assumptions must never be presented as historical facts.

Sources: [ONS](https://www.ons.gov.uk/economy/nationalaccounts), [Bank of England](https://www.bankofengland.co.uk/statistics/research-datasets), [Broadberry et al.](https://www.cambridge.org/core/books/british-economic-growth-12701870/), [Maddison Project](https://www.rug.nl/ggdc/historicaldevelopment/maddison/), [Domesday](https://opendomesday.org/), [FLAIR](https://github.com/Mellon-Inc/FLAIR).
