# Colonial Data and Reconstruction Method

## 1. Population

`data/colonial_population_by_region.csv` transcribes colony-level estimates from *Historical Statistics of the United States: Colonial and Pre-Federal Statistics*, Series Z 1–19, and aggregates them into four regions at decennial benchmarks from 1650 to 1780. New England covers New Hampshire, Massachusetts, Rhode Island, and Connecticut, with Maine and Plymouth handled according to the source notes. Middle Colonies cover New York, New Jersey, Pennsylvania, and Delaware. Upper South covers Maryland and Virginia. Lower South covers North Carolina, South Carolina, and Georgia.

Source blanks remain missing. A colony not yet established or a value not reported is not treated as zero population. Vermont, Kentucky, and Tennessee are excluded from the original-thirteen-colony aggregation. Indigenous populations are not represented in the underlying estimates.

## 2. Income

`data/colonial_income_per_capita.csv` transcribes Table 7 of Lindert and Williamson (2014), NBER Working Paper 19861. Values are nominal income per capita in current pounds sterling, not GDP per capita. They are research benchmarks (including 1650, 1675, 1700, 1725, 1750, 1770, and 1774), not an annual time series.

Following the source notes, the Lower South c1725 estimate actually refers to 1720 and c1750 refers to 1740. The c1700 estimates for the Middle Colonies, Lower South, and all thirteen colonies include backward extrapolation and are not treated as equally strong observations.

## 3. Labor force and the 1774 social table

`data/colonial_labor_income_1774.csv` transcribes Table 1 of the same paper. The estimated total labor force in 1774 is 800,021, including 538,812 free workers and 261,209 enslaved workers. The free population is 1,959,577 and the enslaved population is 416,822. Regional total labor force is 188,230 in New England, 175,655 in the Middle Colonies, and 436,136 in the South Atlantic. South Atlantic combines the Upper and Lower South in the source table.

Enslaved population and labor force are derived as the differences between total and free counts and are stored separately. Slave retained earnings are stored as a separate income component. Indigenous populations are excluded. The paper distinguishes full-time-equivalent income using a 313-day labor year from its part-time assumptions; these income measures remain separate.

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
