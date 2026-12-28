# United States Economic Model

[日本語](README.md) | [Model interface](index.html)

## Overview

A long-run historical and structural macroeconomic project covering the formation of British America from 1607 through the contemporary United States. 1607 is the historical scope boundary, not a claim that annual GDP observations exist from that year. Quantitative colonial income estimates are concentrated from around 1650; post-independence national-income reconstructions begin around 1790; modern national accounts have different coverage and definitions.

## Implemented foundation

- Colonial history: download and preserve the original GPIH research workbooks for the Chesapeake backcast to 1675, New England backcast to 1650, and the 1774/1800 social tables. Register the *Historical Statistics of the United States* colonial chapter as a benchmark source. Missing annual observations are never presented as observed data.
- Modern data: download real GDP, CPI, unemployment, policy rate, and population series from public FRED graph CSV endpoints.
- Estimation: calculate a transparent log-linear trend, cyclical component, and conditional scenario baseline.
- Structural theory: specify DSGE/HANK/OLG, endogenous growth, and financial-friction extensions. A complete HANK-DSGE solver is not claimed to be implemented at this stage.
- Time series: keep a FLAIR-inspired independent forecasting experiment separate from the structural model. The official FLAIR implementation is neither copied nor bundled.
- Validation: preserve provenance, frequency, units, and test the data/model pipeline.

## Run locally

```bash
python -m pip install -r requirements.txt
python scripts/build_data.py
python -m unittest discover -s tests -v
```

The public FRED graph CSV endpoints and GPIH research workbooks normally require no API key. Network access is required. Original colonial workbooks are preserved under `data/raw/colonial/`; they are not automatically converted into annual GDP without validating their worksheet definitions. A failed download must not be silently represented as a current observation.

## Data layers

| Class | Coverage | Treatment |
|---|---|---|
| Historical benchmark | Colonial research estimates | Preserve source year and definition |
| Official / published series | FRED distributed series | Preserve frequency, units, and seasonal adjustment |
| Derived estimate | Trend and output gap | Record formula and input series |
| Scenario | Future paths | Assumptions, never historical observations |

The *Historical Statistics of the United States* reports a 1774 population of 2,376,399 and real GDP per capita of approximately $1,430 in 2003 dollars. These values are not interchangeable with the separate personal-income estimates by Lindert and Williamson. Some colonial estimates exclude Native Americans.

## Structural roadmap

1. Baseline DSGE: household Euler equation, firm labor/capital demand, price setting, monetary policy, government budget constraint, and market clearing.
2. HANK: idiosyncratic income risk, borrowing constraints, asset distribution, and distributional transition.
3. OLG: cohort consumption/saving, demographic structure, public debt, and pensions.
4. Growth and finance: R&D, human capital, creative destruction, credit spreads, and financial intermediation.
5. Open economy and historical regimes: trade, migration, slavery, land expansion, wars, and institutional changes.

A component is marked implemented only after its equations, data mapping, identification, numerical solution, and equilibrium checks are in place.

## Sources

- Lindert and Williamson, [NBER Working Paper 19861](https://www.nber.org/papers/w19861).
- [Historical Statistics of the United States: Colonial Statistics](https://hsus.cambridge.org/HSUSWeb/toc/showEssayPathIdEg.ESS.01.html).
- Lindert and Williamson, [NBER Working Paper 17211](https://www.nber.org/papers/w17211).
- [Global Price and Income History Group: American incomes ca. 1650–1870](https://gpih.ucdavis.edu/tables.htm).
- [FRED](https://fred.stlouisfed.org/).

## Limitations

Colonial observations are sparse and differ in statistical coverage, geography, price basis, and concept. Archival reconstruction, published estimates, official observations, and model-derived interpolation must remain distinct. Connections between 1774 and 1790 and between early national estimates and modern national accounts require explicit bridge diagnostics.
