# Japan Economic Model

[日本語](README.md) | [English](README.en.md)

A compact macroeconometric prototype that estimates potential GDP and the output gap from Japan's real GDP history and computes conditional forecasts incorporating demographic scenarios.

## Interactive pages
- [Japanese version](index.html)
- [English version](en/index.html)

The browser UI displays observed GDP, an estimated potential trend and conditional forecasts. Users can change the forecast horizon, productivity-growth add-on, output-gap persistence and HP-filter smoothing parameter. A simplified three-age-group cohort scenario allows adjustments to births, net migration and elderly mortality.

## Implemented components
1. **GDP history**: real, seasonally adjusted quarter-on-quarter GDP growth rates from the Cabinet Office's Second Preliminary Estimates for 2026 Q3, Time Series Table 1, covering 2015 Q1–2026 Q3. The GDP index is reconstructed from growth rates and rebased to 2014 Q4=100; it is not a GDP level in yen.
2. **Potential GDP**: a quarterly HP filter (initial λ=1600) estimates the trend of log real GDP.
3. **Business cycle**: the deviation from trend is treated as the output gap; an AR(1) process is estimated and forecast.
4. **Demographics**: initial age-group stocks use Statistics Bureau estimates as of July 1, 2026. A simplified model applies ageing transitions, births, mortality and net migration. Future demographic inputs are scenario assumptions.
5. **Python estimation core**: `src/estimation/trend.py` implements the HP filter and AR(1) estimation. `scripts/run_model.py` exports historical estimates and forecasts as JSON.

## Run
```bash
cd japan
python -m pip install -r requirements.txt
python scripts/run_model.py
```
Serve the browser UI over HTTP. It can be published through GitHub Pages or served locally.

## Data refresh
`python scripts/refresh_gdp.py` downloads the latest Cabinet Office GDP time-series CSV into `data/raw/`. Since seasonal adjustment revises historical observations with each release, inspect the downloaded schema and definitions before updating `data/processed/gdp_growth.csv`. The raw file is not applied blindly.

## Limitations
- The HP filter has endpoint bias and is not an official potential-GDP estimate.
- The AR(1) output-gap forecast is a compact conditional scenario, not an official government or BOJ forecast.
- Forecast bands are approximations based on historical output-gap estimation errors, not confidence intervals from a fully specified state-space likelihood.
- The three-group population model is not a detailed age-sex cohort-component model and does not reproduce the official IPSS projection.
- The GDP history represents the current published vintage. A real-time backtest using the vintages available at each historical release date has not yet been implemented.

## Data sources
- Cabinet Office, ESRI, Quarterly GDP Estimates, Second Preliminary Estimates for 2026 Q3, Time Series Table 1: https://www.esri.cao.go.jp/jp/sna/data/data_list/sokuhou/files/2026/qe263_2/pdf/jikei_1.pdf
- Statistics Bureau of Japan, Population Estimates (July 2026 final estimates): https://www.stat.go.jp/data/jinsui/new.htm
