# Data directory

- `processed/gdp_growth.csv`: Cabinet Office real GDP, seasonally adjusted, quarter-on-quarter percentage change. Current published vintage, 2015 Q1–2026 Q3, transcribed from the second preliminary time-series table published in December 2026.
- `processed/population_base.json`: July 1, 2026 final population estimates by broad age group. Births, mortality and net migration are scenario parameters, not official forecasts.
- `raw/`, `vintages/`, `estimated/`: reserved for downloaded source snapshots, release vintages and model outputs.

GDP seasonal adjustment is recalculated with each release. Therefore the current series must not be interpreted as the values known at each historical date. The current release is cited in the project's README.
