# Data conventions / データ管理方針

Keep source observations, transformed series, release vintages, estimates, and forecasts in separate locations. Do not commit personal or licensed data without confirming redistribution rights.

Suggested layout:
- raw/: immutable source files, with source URL and retrieval date
- processed/: normalized quarterly/annual series and documented transformations
- vintages/: snapshots of data available at each release date
- estimated/: model outputs, latent states, and forecast distributions

Every series should have an identifier, unit, frequency, seasonal-adjustment status, price basis (nominal/real), reference period, release date, revision status, source, and transformation notes. GDP series must distinguish chain-linked real values from nominal values and record the benchmark/base-year methodology.

Initial source candidates include Cabinet Office National Accounts, Statistics Bureau population estimates, Ministry of Health, Labour and Welfare vital statistics, and Ministry of Internal Affairs and Communications labor statistics. Exact series and API/download methods must be documented before ingestion.
