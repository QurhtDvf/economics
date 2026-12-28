# UK Long-Run Economic Model
- [Historical data dashboard (GDP, population and capital)](data.html)

[Japanese model](https://qurhtdvf.github.io/economics/uk/) | [English dashboard](https://qurhtdvf.github.io/economics/uk/en/)

An executable annual dynamic model linking UK demographics, labour, capital, productivity, energy, fiscal and monetary policy, and trade.

## Included
- A deterministic nonlinear RBC/DSGE-style transition core connecting households, firms, government, monetary policy and the external sector.
- Historical calibration from observed ONS GDP, gross fixed capital formation (GFCF), net capital stock and consumption of fixed capital.
- The base-year investment share reproduces observed GFCF/GDP; subsequent investment is endogenous to replacement needs and adjustment towards a calibrated capital-output target.
- Scenario runs for ageing, productivity, fiscal expansion, trade disruption and energy transition.
- Historical source ingestion and reconstruction using Domesday-era benchmarks, Broadberry and Feinstein research tables, ONS and Bank of England series.
- An independent Level/Shape and ridge-regularized trend forecasting experiment.

## Reproducible run

Python 3.10+. The model core uses only the Python standard library.
```bash
cd uk
python scripts/ingest_historical_data.py
python scripts/extract_research_workbooks.py
python scripts/build_reconstructed_series.py
python scripts/calibrate_historical_model.py
python scripts/build_historical_model_panel.py
python scripts/run_model.py --scenario baseline --years 40 --calibration historical
python -m unittest discover -s tests -v
```
Historical ingestion requires the additional packages in `requirements.txt`. See [the data protocol](docs/historical-data-en.md).

## Capital accumulation

Annual ONS ABMI GDP, NPQT GFCF, MLR3 net capital stock and CIHA consumption of fixed capital are aligned by year. Historical calibration estimates GFCF/GDP, net capital/GDP and CFC/net capital. The initial model investment reproduces observed GFCF/GDP.

After the base year, investment follows `I(t)=delta*K(t)+lambda*(kbar*Y(t)-K(t))+investment_shock*Y(t)`. This separates replacement investment from adjustment towards the historically calibrated capital-output target rather than mechanically extrapolating a constant investment share. Lambda is currently an explicit assumption, not an estimated parameter. Capital evolves as `K(t+1)=(1-delta)*K(t)+I(t)`.

## Scope and limitations

Production is `Y=A*K^alpha*L^(1-alpha-nu)*(E*eta)^nu`, and the goods market is closed by `Y=C+I+G+NX`. Fiscal debt, taxes, interest payments and a Taylor-type policy rule are connected. Labour supply is represented by a parsimonious wage elasticity. This release is a deterministic transition-path model, not a fully solved stochastic rational-expectations DSGE or Bayesian estimation system. Sectoral value added currently uses fixed weights; endogenous structural change and OLG/HANK remain extensions.

Domesday 1086 is an archival benchmark, not an annual GDP observation. Territorial coverage is kept explicit: England in medieval reconstructions; Great Britain after 1707; the United Kingdom of Great Britain and Ireland after 1801; post-partition UK from 1922. Series with different territories, price bases or classifications are not blindly spliced. Data status is labelled `observed`, `reconstructed`, `calibrated` or `scenario`; missing values are not zero.

Sources: [ONS](https://www.ons.gov.uk/economy/nationalaccounts), [Bank of England](https://www.bankofengland.co.uk/statistics/research-datasets), [Broadberry et al.](https://www.cambridge.org/core/books/british-economic-growth-12701870/), [Maddison Project](https://www.rug.nl/ggdc/historicaldevelopment/maddison/), [Domesday](https://opendomesday.org/), [FLAIR](https://github.com/Mellon-Inc/FLAIR).
