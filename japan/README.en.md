# Japan Economic Model

[日本語](README.md) | [English](README.en.md)

Japan's macroeconomic model, extended from the modern quarterly GDP cycle to a long-run historical supply-side framework.

## Interactive pages
- [Japanese model](index.html)
- [English model](en/index.html)

## Model generations
- **Quarterly cycle model:** real GDP, potential trend, output gap and conditional forecasts from Cabinet Office quarterly data.
- **Long-run historical model:** population benchmarks from 1721; annual GDP, labour, capital and TFP target series from 1874 onward, subject to source coverage and definition breaks.
- **Supply-side accounting:** production function, capital accumulation and labour input; see [Japanese design](docs/long-run-model-ja.md) and [English design](docs/long-run-model-en.md).

## Historical data
Population benchmarks are in `data/historical/population_benchmarks.csv`. The annual factor panel is `data/historical/annual_factor_panel.csv`; blanks are missing, not zero. See `data/historical/README.md` and `config/historical_sources.json` for source coverage.

The population series reaches back to the Edo period. Historical GDP/factor accounting is targeted from 1874 using Hitotsubashi LTES and published growth-accounting research. This does not mean all factors are observed in every year. Price bases, geography, factor definitions and SNA revisions require explicit bridges.

## Run
```bash
cd japan
python -m pip install -r requirements.txt
python scripts/validate_historical_data.py
python scripts/run_long_run.py 10
```
The model writes `data/estimated/long_run_model.json`. If fewer than two complete factor observations exist, it returns an explicit insufficient-history status instead of inventing a GDP series.

## Automation status
GitHub Actions validates the committed historical panel and re-estimates the conditional forecast on pushes, pull requests, monthly schedule and manual dispatch. It uploads the result as an artifact.

**Important:** fully automatic ingestion and harmonization of LTES/JIP workbooks and historical SNA vintages is not yet enabled. Their workbook layouts and statistical definitions must be verified before adapters can safely update the canonical panel. The scheduled workflow currently re-estimates from the validated panel; it does not claim to refresh every source.
