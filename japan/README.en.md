# Japan Economic Model

[日本語](README.md) | [English](README.en.md)

## Objective
Build a macroeconometric model of Japan anchored in observed real GDP and linked to demographic dynamics, labor input, productivity, capital accumulation, aggregate demand, prices, and financial conditions. The model is designed to update estimated states as new statistical releases arrive and to extend its forecast horizon sequentially.

This is an initial model foundation, not yet a fully estimated forecasting system calibrated to official Japanese statistics.

## Architecture
The initial system combines a cohort-component population model with a semi-structural macro state-space model.
1. **Demographics:** Track age-sex cohorts, births, deaths, cohort aging, and net migration.
2. **Labor input:** Apply labor-force participation, employment, and working-hours profiles to population structure.
3. **Potential output:** Construct potential output from labor input, capital stock, and productivity.
4. **Business cycle:** Separate the real-GDP trend from the output gap and estimate gap persistence and shocks.
5. **Sequential updates:** Preserve release vintages and update latent states as observations arrive. Re-estimate structural parameters periodically or when structural breaks warrant it.

## Initial relationships
\[
N_{a+1,s,t+1}=N_{a,s,t}(1-m_{a,s,t})+M_{a+1,s,t}
\]
Births are calculated from female population and age-specific fertility rates. A baseline production function defines potential output:
\[
Y_t^*=A_t K_t^\alpha L_t^{1-\alpha}
\]
The output gap is:
\[
x_t=\log Y_t-\log Y_t^*
\]
The gap initially follows an autoregressive process. This is a starting specification; filters and error structures should be revised in light of estimation diagnostics.

## Data updates and forecasts
- Keep raw observations, transformed series, estimates, and forecasts separate.
- Preserve release-date vintages for pseudo-real-time evaluation.
- When a new quarterly GDP observation is added, update the estimated state and extend the forecast endpoint by one quarter.
- Distinguish latent-state updates from structural-parameter re-estimation.
- Configure the forecast horizon rather than hard-coding a terminal year.

## Limitations
The current code provides cohort calculations and the initial model structure. It does not yet produce an estimated forecast for Japan based on official statistical data. Official data integration, parameter estimation, and forecast backtesting are prerequisites for publishing forecast values.
