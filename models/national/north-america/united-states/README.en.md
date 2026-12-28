# United States Economic Model
- [Historical data dashboard (GDP, population and capital)](data.html)

[日本語](README.md) | [Model interface](index.html)

## Overview

A long-run historical, macroeconomic, and structural-model project covering colonial formation from 1607 to the present. 1607 is the historical scope boundary, not the start of observed annual GDP. Quantitative colonial income estimates are concentrated from 1650 onward and use concepts distinct from post-independence national-income reconstructions and modern national accounts.

## Colonial data actually extracted

- `colonial_population_by_colony.csv`: transcribed colony-level values from *Historical Statistics of the United States*, Series Z 1–19, including the scope flag for Vermont, Kentucky, and Tennessee. Maine and Plymouth are kept as separate historical units where the source reports them.
- `colonial_population_by_region.csv`: reproducibly aggregated into New England, Middle Colonies, Upper South, and Lower South by `build_data.py`. Decennial benchmarks cover 1650–1780. Unavailable source values remain blank rather than being converted to zero. `colonial_population_reconciliation.csv` preserves the source-total comparison; colony-row residuals of 5, 5, 6, and 50 persons in 1710, 1730, 1740, and 1750, plus 3 persons in 1770, are not silently forced to zero.
- `colonial_income_per_capita.csv`: regional income benchmarks extracted from Table 7 of Lindert and Williamson (2014), NBER WP 19861. Values are nominal current pounds sterling per person, not real GDP. The table includes period averages and some backward extrapolations.
- `colonial_welfare_ratio.csv`: extracts the paper's real purchasing-power welfare ratios, measured as local-price bare-bones consumption baskets affordable to a family of four. This is not GDP per capita.
- `colonial_age_structure.csv`: extracts under-16 population shares for New York in 1703, 1723, 1746, 1749, 1756, and 1771, plus the 1774 New England, Lower South, and all-colonies summaries. New York observations are not regional averages.
- `colonial_labor_income_1774.csv`: free and total labor force, income, and population by region for 1774 from Table 1 of the same paper. Earlier labor force is reconstructed as low/base/high scenarios with explicit assumptions about population, age structure, population status, and occupations; these are not observed counts.

- `colonial_labor_model_assumptions.csv`: explicit priors for age structure, free/enslaved population shares, labor participation, and occupational composition.
- `colonial_labor_force_reconstruction.csv`: low/base/high regional labor-force scenarios for 1650–1770, including free and enslaved population/labor and agriculture, crafts/manufacturing, and trade/services. These are low-confidence model estimates, not observations.
- `colonial_regional_panel.csv`: derives approximate nominal personal income only where population and per-capita income share the exact same year and region. This is not GDP and no annual interpolation is applied.

Regional aggregation follows the original thirteen-colony geography and excludes Vermont, Kentucky, and Tennessee. Maine is treated according to the source footnote: included with Massachusetts in the specified years and separate where separately reported. Plymouth is added only before its 1691 merger into Massachusetts. Indigenous populations are outside the underlying colonial estimates.

## Colonial archival evidence and real-GDP reconstruction

- `colonial_population_by_race.csv` contains 49 colony-level White-and-Negro total / Negro population cells transcribed and reconciled from HSUS Series Z 1–19 for 1680, 1720, 1740, and 1750. White population is derived as the combined total less the Negro count. These are race categories, not legal-status categories; free Black people and enslaved people are not separated. Other decennial years are withheld pending reconciliation. The source warns that seventeenth-century Negro population estimates are likely too low, so the 1680 benchmark is especially uncertain. `colonial_race_population_reconciliation.csv` records the match to the source Negro totals.
- `colonial_age_sex_observations.csv` transcribes the actual age/sex/race cells available for New York, Rhode Island, and Vermont from HSUS Series Z 24–132. Original age labels such as under 16, children, adults, and 10 years and over are preserved rather than forced into a common band.
- `colonial_occupation_mix_1774.csv` records Lindert–Williamson's 1774 occupational mix among free household heads: farm operators; professions/commerce/crafts; no stated occupation but some wealth; and menial laborers/no wealth. These are not shares of the total population or total labor force.
- `colonial_gdp_reconstruction.csv` adds a source-constrained historical GDP reconstruction based on HSUS Cambridge Edition Chapter Eg, Tables Eg217–222. The published c.1774 real GDP-per-capita benchmark (about $1,430 in 2003 dollars) is projected backward to 1650–1770 at the published 0.6% compound annual rate, then multiplied by the decennial population estimates from HSUS Series Z 1–19. This is a historical benchmark/backcast, not an independently observed GDP value for each year. The source explicitly notes colonial business cycles; 0.6% is a long-run trend, not the growth rate in every interval.
- `scripts/build_historical_evidence.py` generates this panel and is called by the standard `scripts/build_data.py` pipeline.
- `colonial_source_coverage.csv` catalogs the sources and coverage for race, age/sex, legal status, occupation, and GDP. Black population is not treated as synonymous with enslaved population because free Black people may be included.
- `colonial_colony_legal_status_evidence.csv` adds a Connecticut 1774 enslaved-population interpretation of 5,098 (the HSUS racial Negro total is 5,101; the three-person difference is retained) and the Massachusetts 1754 preserved returns from 119 towns, totaling 2,720 enslaved adults aged 16+, as the model's adult lower bound. Bowditch gives an alternative 2,570 adult count and derives 3,623 total by applying the 1654 age structure. An 1890 history attributes 4,489 to 1754, conflicting with the preserved returns and Bowditch's estimates; 4,489 is also Bowditch's 1654 total estimate, so the 1754 claim is retained as a source conflict and not used. Carrying 2,720 forward assumes no decline in the observed adult stock, alongside Maryland's 1704/1755 anchors. These colony-specific records conflict with Lindert–Williamson's New England regional estimate of 3,996. The model no longer forces colony evidence to that regional total; `colonial_legal_status_reconciliation.csv` preserves the residual and conflict flag.
- `colonial_archival_record_inventory.csv` records the coverage and limitations of Virginia county tithables, the Massachusetts 1754 and Connecticut 1774 censuses, New York's 1755 slave census, Rhode Island's 1774 population census, South Carolina's Henry Laurens, John Cordes, and Philip Porcher account books, and New York port records. Six Kings County towns contribute 312 reported enslaved persons over age 14 in 1755; these town counts are not extrapolated to the colony. The New York State Library's 1774 estimate of 21,149 Black residents is added as a race-only weighting benchmark, never as an enslaved-population count.
- `south_carolina_merchant_daybook_transactions.csv` contains seven extracted entries from James Poyas's 1760–1765 Charles Town merchant daybook: Dina's coffee purchase, an unnamed enslaved person's purchase of whipsaw files, blankets and linen for two enslaved girls, Prince's sale, and Primus's hire-out contract. Unknown purchase prices remain blank; £350 and £50 retain an unspecified currency basis. All rows are validation-only, not GDP inputs. Henry Laurens, John Cordes, and Philip Porcher plantation-linked account books are catalogued, but full line-by-line transcription and quantity extraction have not yet been completed.

## Implemented foundation

- Modern data: retrieve real GDP, CPI, unemployment, policy rate, and population from public FRED graph CSV endpoints.
- Estimation: transparent log-trend, cyclical component, and conditional scenario baseline.
- Structural theory: DSGE/HANK/OLG, endogenous growth, and financial-friction specifications. A complete HANK-DSGE solver is not claimed.
- Time series: keep FLAIR-inspired Level/Shape forecasting experiments separate from the structural model.
- Validation: preserve provenance, frequency, units, and test the data/model pipeline.

## Run locally

```bash
cd us
python -m pip install -r requirements.txt
python scripts/build_data.py
python -m unittest discover -s tests -v
```

The script rebuilds the colonial panel using exact-year joins before updating public FRED series. If FRED downloads fail, the existing FRED panel is not replaced. Network access is required; the public endpoints normally need no API key.

## Data classes

| Class | Coverage | Treatment |
|---|---|---|
| Historical estimate | Colonial population | Decennial estimates aggregated by region |
| Published benchmark | Regional income and labor | Preserve source periods and definitions |
| Derived estimate | Matched-year income × population | Approximate nominal personal income, not GDP |
| Historical GDP backcast | 1774 GDP-per-capita benchmark and 0.6% long-run trend | Source-constrained backcast, not annual observed GDP |
| Official / published series | FRED series | Preserve frequency, units, seasonal adjustment |
| Scenario | Future paths | Assumptions, never historical observations |

The 1774 Lindert–Williamson social table estimates a total labor force of 800,021, including 538,812 free workers and 261,209 enslaved workers. Of the total population of 2,376,399, 1,959,577 were free and 416,822 were enslaved. Regional total labor forces are 188,230 in New England, 175,655 in the Middle Colonies, and 436,136 in the South Atlantic. Indigenous populations are excluded. Enslaved population and labor force are separated as the differences between total and free counts.

## Sources

- Lindert and Williamson, [NBER Working Paper 19861](https://www.nber.org/papers/w19861).
- [Historical Statistics of the United States: Colonial and Pre-Federal Statistics, Series Z 1–19](https://fraser.stlouisfed.org/files/docs/publications/histstatus/pages/1995-1999/61075_1995-1999.pdf).
- [Global Price and Income History Group: American incomes ca. 1650–1870](https://gpih.ucdavis.edu/tables.htm).
- [FRED](https://fred.stlouisfed.org/).

## Limitations and next steps

Colonial population estimates are decennial, not annual observations. Income values are research benchmarks whose period coverage and estimation methods differ by region. The 1774 labor-force table is detailed, but equivalent regional labor-force observations are not available at the same quality for 1650–1770. The next stage is to transcribe and reconcile colony-level White / Black / Total values from Cambridge HSUS Table Eg1–59, then extract age, sex, race, and free/enslaved-status cells from HSUS Series Z 24–132. Census years differ by colony, so interpolated values must remain model estimates rather than observations. Occupational composition must be assembled from local tax lists, probate inventories, wage records, and agricultural records and linked to the 1774 social table. A first colonial GDP benchmark/backcast has now been added; subsequent work must bridge it to post-independence historical national-income estimates and modern national accounts, preserving GDP/GNI concepts, geography, and price bases.

## Labor-force model, 1650–1770

`scripts/colonial_labor_model.py` generates decennial estimates for four regions under three scenarios. It splits population into free and enslaved groups, adjusts status-specific labor participation for modeled working-age shares using the 1774 benchmark, and allocates workers to agriculture, crafts/manufacturing, and trade/services using explicit assumed shares.

The 1650 status shares, age-65-plus share, and occupational shares are not observations. The 1774 South Atlantic labor benchmark is not split between Upper and Lower South, so the same participation rates are applied to both. Low/high are sensitivity scenarios, not statistical confidence intervals. All outputs are labeled `scenario_model_estimate` with low confidence and must not be treated as observed historical labor counts or definitive GDP inputs. See `docs/model-en.md` for equations and limitations.


## Virginia county-tithable transcriptions

Published transcriptions of Washington's 1760, 1769, and 1770 estate/parish tithable lists, plus selected annual River Farm lists reproduced by the NPS, are recorded in `data/virginia_tithable_observations.csv`. These are samples, not complete county tax rolls; hired/free and enslaved workers may be mixed. Every row is marked `validation_only` and is excluded from direct calibration of Virginia's population, enslaved population, or labor force. Validation is implemented in `scripts/build_virginia_tithables.py`. Full county-roll transcription and coverage estimation remain outstanding.


## Virginia, South Carolina, and New York archival data pipeline

- `virginia_county_tithable_register.csv`: surviving holdings and year coverage for Virginia county tithable records. It is a finding-aid register, not a transcription of county counts.
- `south_carolina_plantation_ledger_entries.csv`: folio-level transcription schema for the 1764 John Cordes Estate Book and 1764-1769 Weston Family Papers. Only source-visible quantities and amounts should be entered; blanks must not be imputed.
- `new_york_naval_office_entries.csv`: transcription schema for New York Naval Office Shipping Lists (1713-1765), including vessels, cargo, enslaved people, and indentured servants.
- `colonial_archival_gdp_value_added_bridge.csv`: gross-value-added bridge from plantation output/services less intermediate inputs. Asset appraisals, valuations/transfers of enslaved people, imported cargo, and re-exports are excluded from GDP.
- `scripts/build_archival_microdata.py`: validates transcription schemas and calculates gross value added from available ledger entries. Empty templates remain empty when the finding aids do not expose item-level figures.

This update clarifies Virginia county holdings, the Cordes/Weston accounting collections, and the coverage/fields of New York port records. Folio-level quantity transcription remains incomplete, and colony GDP has not yet been recalibrated from these archival records. Finding aids must not be mistaken for numeric observations.

## Annual New York slave-trade flow data

- `colonial_new_york_slave_trade_flows.csv`: annual New York port import/export flows transcribed from the published HSUS Series Z 150–154 aggregate table. This is not a direct vessel-manifest transcription; only listed years are retained and missing years are not interpolated.
- `colonial_archival_page_access_status.csv`: exact holdings, online image availability, and next acquisition steps for Virginia county rolls, Cordes/Weston plantation books, and New York Naval Office originals.
- `colonial_annual_population_by_colony.csv`: adds separate New York import/export flow fields. Port arrivals are not added to enslaved-population stocks or GDP.

The only new numeric series currently integrated is the published annual New York aggregate flow table. Virginia manuscript images, South Carolina WPA typescript/ledger pages, and vessel-level New York Naval Office manifests are not exposed by the public web records consulted; their folio-level transcription remains outstanding.

### GDP methodology revision
The primary GDP series now sums sectoral value added in agriculture, crafts/manufacturing, and trade services instead of converting population into GDP. See `data/colonial_sectoral_gdp_model.csv`, `data/colonial_sectoral_gdp_assumptions.csv`, and `scripts/colonial_sectoral_gdp.py`. Existing population, legal-status, tithable, and slave-trade-flow data remain as labor-input, validation, and supporting trade-activity series.

- `colonial_colony_sector_assumptions.csv`: provisional colony-specific labor shares, 1774 value-added shares, productivity growth, and intermediate-input ratios; not observed historical sector shares.
- `colonial_13_colony_sectoral_accounts.csv`: annual colony-year-scenario labor input, gross output, intermediate consumption, and value added for agriculture, manufacturing, trade, and other services. The 1774 regional productivity levels are calibrated to relative gross-income-per-person ratios in Lindert–Williamson Table 1. The national absolute level remains an explicit normalization of $1,430 per person in 2003 dollars; regional differences are source-anchored, but the national level is not a direct observation. Unestablished or unallocated colony-years are blank.
- `colonial_13_colony_national_gdp.csv`: annual 1650–1774 GDP scenarios aggregated from the colony accounts, with explicit colony coverage counts. Early predecessor-colony output is not allocated without evidence.
- `revolutionary_era_income_scenarios.csv`: a 1774=100 real-income-per-capita index scenario for 1774–1790. The low/base/high 1790 endpoints (61–72) reflect the conditional range inferred by Lindert and Williamson in NBER WP 17211 by combining their income estimates with alternative published 1790s growth series; annual values are geometric interpolations. These are not observed annual GDP values and are not level-linked to the 2003-dollar colonial GDP model or the nominal GDP series from 1790 onward.
- `revolutionary_era_source_benchmarks.csv`: preserves separately the nearly 15% aggregate-GDP decline from 1774 to 1781 reported in HSUS Chapter Eg (about -2.2% annualized) and the conditional 28–39% real-income-per-capita decline from 1774 to 1790 inferred by Lindert and Williamson. The two measures are not mixed into one series.
- `colonial_sectoral_gdp_model.csv`: a separate regional three-sector calibration/comparison series, not the primary 13-colony account.
- `colonial_commodity_export_observations.csv`: selected-year HSUS rice, South Carolina/Georgia indigo, and Virginia tobacco export quantities. These validate agricultural output; exports are not added directly to GDP.
- `colonial_regional_trade_benchmarks.csv`: regional exports, imports, shipping earnings, and other invisible earnings for 1768–1772 from HSUS Z 286–290; nominal £ thousands, validation only, not allocated to colonies or added directly to GDP.

Current gross output is back-calculated from modeled value added and assumed intermediate-input ratios; it is not yet a direct aggregation of observed colony-wide quantities and prices. Commodity exports and regional trade earnings are kept as validation series and will replace assumptions only where prices, re-exports, inventories, and intermediate inputs can be reconciled.