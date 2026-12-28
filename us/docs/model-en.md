# Model Specification (English)

## Historical statistical regimes

- 1607 marks the beginning of the historical scope, not the start of observed GDP.
- 1650–1774 contains research estimates of colonial incomes, population, and prices; each retains its own year coverage and geography.
- 1774 is retained as a published benchmark for population and real GDP per capita.
- 1775–1789 is treated as a period of revolution, war, and monetary disruption, not hidden by smooth interpolation.
- From 1790 onward, census and historical national-income reconstructions are bridged to BEA/FRED series only after checking concept, geography, and price basis.

## Core dynamic relationships

Household Euler condition:
\[
1 = \beta E_t\left[\frac{u'(c_{t+1})}{u'(c_t)}\frac{1+r_{t+1}}{1+\pi_{t+1}}\right]
\]

Production:
\[
Y_t=A_t K_t^{\alpha}L_t^{1-\alpha}
\]

Capital accumulation:
\[
K_{t+1}=(1-\delta)K_t+I_t
\]

Government budget:
\[
B_{t+1}=(1+r_t)B_t+G_t-T_t
\]

A full equilibrium solver must also impose labor, goods, and capital market clearing and a monetary policy rule. The currently displayed conditional baseline is a separate transparent trend/growth calculation, not a solved DSGE equilibrium.

## HANK, OLG, growth, and finance

HANK adds heterogeneous household assets, idiosyncratic income/employment risk, borrowing constraints, and heterogeneous marginal propensities to consume. OLG tracks cohorts, age-specific labor, saving, taxes, and transfers. Their integration requires solving the joint transition of household distributions and public debt.

R&D, human capital, and technology adoption are endogenous drivers of productivity. Credit spreads, collateral constraints, and financial intermediation affect investment. Colonial regimes separately represent land expansion, agriculture, terms of trade, coerced labor, migration, and regional market integration. Historical treatment of slavery must preserve the human and institutional context rather than reduce enslaved people to capital stock.

## FLAIR-inspired forecasting

Level/Shape decomposition, SVD, low-rank representations, and Ridge forecasting can be evaluated independently on quarterly GDP and monthly prices/employment. Do not impose periodicity on annual or structurally discontinuous colonial data. Structural models and statistical forecasters require separate rolling-origin evaluation; forecast outputs are not inserted into equilibrium conditions without a coherent mapping.
