# Model design note (initial specification)

## Principles
Start with a compact semi-structural model centered on real GDP, population, labor, capital, and productivity rather than expanding the set of exogenous variables without discipline. Exogenous inputs should initially be limited to demographic rates and labor-force profiles where endogenous modeling is not yet justified.

## Modules
- Demographics: cohort-component projection with age- and sex-specific fertility, mortality, and migration profiles.
- Labor: translate population structure into labor force, employment, and total hours.
- Production: construct potential GDP with a production function; update capital through investment and depreciation.
- Business cycle: define the output gap relative to potential GDP and estimate it as a persistent latent state.
- Estimation: place quarterly GDP and related observations in measurement equations and update latent states sequentially.
- Forecasting: produce a configurable forward horizon and extend its endpoint as new observations arrive.

## Estimation considerations
Demographic data may be annual or monthly while GDP is quarterly; frequency conversion must be explicit. Do not mix seasonally adjusted and unadjusted series, nominal and real values, or calendar and fiscal years without documented transformations. Preserve GDP benchmark revisions and seasonal-adjustment revisions as data vintages. Potential GDP is unobserved, so no single filter output should be treated as truth; evaluate alternative specifications and forecast errors.

## Development sequence
1. Define the statistical-series catalogue and vintage format.
2. Validate cohort projections against official population estimates.
3. Assemble quarterly real GDP, labor, capital, and productivity series.
4. Implement potential-output and output-gap estimation, then backtest historical forecasts.
5. Add consumption, investment, wages, prices, and interest-rate equations and test system consistency.
