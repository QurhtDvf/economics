# Colonial Data and Reconstruction Method

## 1. Population

`data/colonial_population_by_colony.csv` transcribes the source colony rows from *Historical Statistics of the United States: Colonial and Pre-Federal Statistics*, Series Z 1–19. `scripts/build_data.py` aggregates these into `data/colonial_population_by_region.csv` for four regions at decennial benchmarks from 1650 to 1780. New England covers New Hampshire, Massachusetts, Rhode Island, and Connecticut, with Maine and Plymouth handled according to the source notes. Middle Colonies cover New York, New Jersey, Pennsylvania, and Delaware. Upper South covers Maryland and Virginia. Lower South covers North Carolina, South Carolina, and Georgia.

Source blanks remain missing. A colony not yet established or a value not reported is not treated as zero population. Vermont, Kentucky, and Tennessee are excluded from the original-thirteen-colony aggregation. Indigenous populations are not represented in the underlying estimates. `data/colonial_population_reconciliation.csv` records the difference between printed source totals and colony-row sums; small residuals (5, 5, 6, and 50 persons in 1710, 1730, 1740, and 1750, plus 3 persons in 1770) are retained rather than silently allocated.

## 2. Income

`data/colonial_income_per_capita.csv` transcribes Table 7 of Lindert and Williamson (2014), NBER Working Paper 19861. Values are nominal income per capita in current pounds sterling, not GDP per capita. They are research benchmarks (including 1650, 1675, 1700, 1725, 1750, 1770, and 1774), not an annual time series.

Following the source notes, the Lower South c1725 estimate actually refers to 1720 and c1750 refers to 1740. The c1700 estimates for the Middle Colonies, Lower South, and all thirteen colonies include backward extrapolation and are not treated as equally strong observations.

## 3. Labor force and the 1774 social table

`data/colonial_labor_income_1774.csv` transcribes Table 1 of the same paper. The estimated total labor force in 1774 is 800,021, including 538,812 free workers and 261,209 enslaved workers. The free population is 1,959,577 and the enslaved population is 416,822. Regional total labor force is 188,230 in New England, 175,655 in the Middle Colonies, and 436,136 in the South Atlantic. South Atlantic combines the Upper and Lower South in the source table.

Enslaved population and labor force are derived as the differences between total and free counts and are stored separately. Slave retained earnings are stored as a separate income component. Indigenous populations are excluded. The paper distinguishes full-time-equivalent income using a 313-day labor year from its part-time assumptions; these income measures remain separate.

## 4. Age structure and labor-force identification

`data/colonial_age_structure.csv` records the under-16 population share: New York colony benchmarks in 1703, 1723, 1746, 1749, 1756, and 1771; and 1774 summaries for New England (46%), Lower South (52%), and all thirteen colonies (50%). The New York observations are colony-level evidence, not a Middle Colonies regional average. These data establish that dependency ratios were high but do not identify a complete regional labor-force series for 1650–1770.

The 1774 labor-force table uses detailed participation rates by location, sex, race, free/enslaved status, and age from Thomas Weiss's 1800 estimates applied to 1774 demographic cells. Earlier age structure is largely undocumented. Therefore, earlier labor force must be reconstructed with explicit demographic assumptions and uncertainty bands; a constant 1774 participation ratio is only a sensitivity scenario, not historical observation.

## 4. Derived regional panel

`scripts/build_data.py` computes only exact-year and exact-region matches:

[
I_{r,t}=y_{r,t}^{pc}\times P_{r,t}
]

Here (I) is an approximate nominal personal-income total, (y^{pc}) is nominal income per capita, and (P) is population. Values are converted to millions of pounds. This is not GDP and inherits the conceptual and population-coverage limitations of the sources. No annual interpolation or cross-year population matching is performed.

## 5. Next-stage labor-force reconstruction

The 1774 labor-force ratio is not mechanically applied to 1650–1770 as if it were observed history. Additional evidence on age, sex, free/enslaved status, occupations, migration, and dependency/employment ratios will be assembled. Any reconstructed labor supply will be stored as a scenario/derived estimate with its assumptions and uncertainty.

## 6. Sources

- Lindert and Williamson, “American Colonial Incomes, 1650–1774,” NBER WP 19861, Tables 1 and 7.
- *Historical Statistics of the United States: Colonial and Pre-Federal Statistics*, Series Z 1–19.


## 7. Labor-force reconstruction model, 1650–1770

The new `scripts/colonial_labor_model.py` takes the decennial regional population panel and produces low, base, and high scenarios for free population, enslaved population, labor force, and occupational allocation. Its output is `data/colonial_labor_force_reconstruction.csv`.

The calculation uses regional population (P_{r,t}), under-16 share (u_{r,t}), age-65-plus share (e_{r,t}), enslaved-population share (s_{r,t}), and status-specific labor-participation inputs (a^F_r,a^S_r). Free and enslaved populations are (P^F=P(1-s)) and (P^S=Ps). The modeled working-age share is (w=1-u-e); participation is adjusted by its ratio to the 1774 anchor, (w/w_{1774}). Thus (L^F=P^F a^F(w/w_{1774})), (L^S=P^S a^S(w/w_{1774})), and total labor force is (L=L^F+L^S).

Occupations are allocated to agriculture, crafts/manufacturing, and trade/services. These shares are explicit structural priors, not direct counts from occupational records. They provide a first model layer and must later be replaced or constrained by quantitative evidence from colonial tax lists, occupational listings, port records, and commercial records.

Inputs are exposed in `colonial_labor_model_assumptions.csv`. New York age observations are colony-level evidence, not a Middle Colonies regional observation. The 1774 source reports a combined South Atlantic labor benchmark, not separate Upper and Lower South participation rates; the same South Atlantic rates are therefore applied to both regions. The 1650 status shares, age-65-plus share, and occupational shares are priors rather than observed historical values.

Low and high scenarios vary age composition, enslaved-population share, and status-specific participation. They are sensitivity scenarios, not statistical confidence intervals. Every output is labeled `scenario_model_estimate` with low confidence. Backcasting the regional enslaved-population shares and the occupational composition remains particularly uncertain. These estimates must not be represented as observed labor-force counts or definitive labor inputs for historical GDP.

This stage establishes a reproducible framework that makes missing evidence and assumptions explicit. The next improvement is to incorporate region- and colony-specific white/Black population estimates, enslaved-population composition, sex/age distributions, tithables, and occupational records, replacing the current priors with source-constrained estimates.


## 5. Race-specific population evidence

`data/colonial_population_by_race.csv` reconciles the combined White-and-Negro totals and separate colony-level Negro rows in HSUS 1975 Series Z 1–19, providing 49 cells for 1680, 1720, 1740, and 1750. White population is derived as the combined total less the Negro count. The source's Negro category is racial, not legal status: free Black people and enslaved people are not distinguished. For these four years, colony-level Negro rows sum to the published Negro total. The source cautions that seventeenth-century Negro population estimates are likely too low, so the 1680 benchmark has especially low confidence. Other decades are withheld until the colony rows are reconciled.

## 6. Age, sex, and occupational evidence

`data/colonial_age_sex_observations.csv` transcribes age/sex/race cells for New York, Rhode Island, and Vermont from HSUS Series Z 24–132. Census years, age bands, and coverage are preserved as printed. Categories such as children and under 16 are not treated as equivalent. Race totals that do not specify legal status are not direct observations of enslaved population.

`data/colonial_occupation_mix_1774.csv` records the 1774 occupational composition of free household heads reported by Lindert and Williamson for New England, Middle Colonies, and Southern Colonies. It preserves four published groups. These are household-head shares, not total labor-force shares. The detailed taxonomy includes professionals, urban/rural commerce, manufacturing artisans, building trades, farm operators, and male/female menial laborers. Unrecorded workers and non-household-head workers require separate modeling.

## 7. Colonial GDP benchmark and backcast

`data/colonial_gdp_reconstruction.csv` implements the method described in HSUS Cambridge Edition, Chapter Eg, Tables Eg217–222. The chapter reports c.1774 real GDP per capita of about $1,430 in 2003 dollars for the thirteen continental colonies and says the estimates are projected backward at a 0.6% annual compound rate. The model reproduces that published trend and multiplies the backcast per-capita values by the decennial population benchmarks.

[
y^{pc}_{t}=1430(1.006)^{t-1774}, qquad GDP_t=y^{pc}_t P_t
]

This is a source-constrained historical backcast, not an independent annual GDP observation. The source also describes short-run colonial business cycles, so 0.6% must not be interpreted as the realized growth rate in every decade. The 1774 benchmark population of 2,376,399 multiplied by approximately $1,430 per capita implies aggregate GDP of about $3.40 billion in 2003 dollars. Geography, price basis, and GDP concepts must be checked again when bridging to post-independence series.

## 8. Next-stage archival extraction

`data/colonial_source_coverage.csv` records the source coverage and limitations. Cambridge HSUS Table Eg1–59 reports Total / White / Black population by colony. HSUS Series Z 24–132 provides colony-specific census cells for age, sex, race, and, in some sources, enslaved/free status, but census years differ by colony. Only transcribed source cells should be labeled historical observations; intervening years belong to a separate cohort/demographic model. Black population is not synonymous with enslaved population because free Black people may be included. Occupational composition should be reconstructed from tax lists, probate inventories, wage records, and agricultural records, then reconciled with the 1774 social table's free/enslaved labor and income accounts.
