# Linked long-run real GDP index

The atlas uses country-specific annual real-GDP growth indices (each country's first year = 100). Source levels remain in their own units; indices are not common-currency GDP levels and are not comparable as absolute GDP across countries.

## Country splices

- **Japan (1721–2025):** existing long-run reconstructed real GDP linked to World Bank growth. Original observation classifications remain attached.
- **United Kingdom (1270–2025):** Bank of England historical composite linked to ONS annual GDP chain-volume measures.
- **China (1000–2025):** MPD 2023 real GDP through 1950; Wu (2014) real-GDP index bridge for 1951–1952 (1950=68.4, 1951=87.0, 1952=100.0); NBS constant-price annual real-GDP growth from 1953 onward. The two-year bridge is a research estimate, not an official NBS GDP level.
- **Germany (1500–2025):** MPD 2023 real GDP through 1970; Destatis chain-linked real-GDP growth from 1971 onward, anchored at the MPD 1970 level. Destatis covers the former Federal Republic including West Berlin through 1990 and unified Germany from 1991.
- **United States (1650–2025):** colonial 13-colony sectoral value-added reconstruction through 1774; a source-constrained 1775–1790 bridge; Johnston–Williamson / MeasuringWorth real GDP for 1790–1928; BEA NIPA real GDP for 1929–2025. The bridge first applies the Historical Statistics of the United States aggregate-GDP estimate of a 15% decline from 1774 to 1781. It then interpolates to a 1790 endpoint implied by Lindert–Williamson's conditional real-income-per-capita range (61–72, 1774=100) multiplied by the population ratio between the 1774 colonial reconstruction and the 1790 census estimate. The central path uses the 66.5 midpoint; low/high endpoints are stored in `bridge_lower` and `bridge_upper`. This is a transparent scenario bridge, not observed annual GDP. The 1790–1929 real-GDP series is preserved in `../.. /countries/USA/data/historical/measuringworth_real_gdp_1790_1929_secondary.csv` (path corrected in source tree: `historical/countries/USA/data/historical/measuringworth_real_gdp_1790_1929_secondary.csv`); the transcription is secondary and should be checked against the primary MeasuringWorth export before using absolute levels. The 1929 MeasuringWorth/BEA overlap differs by 0.0020149441692485226%.

## Sources

- Maddison Project Database 2023: https://www.rug.nl/ggdc/historicaldevelopment/maddison/
- Wu (2014), China historical real-GDP index bridge, 1952=100.
- National Bureau of Statistics of China: https://www.stats.gov.cn/
- Destatis national accounts / GENESIS 81000-0001: https://www.destatis.de/
- Bank of England, A millennium of macroeconomic data: https://www.bankofengland.co.uk/statistics/research-datasets
- ONS GDP chain-volume measures: https://www.ons.gov.uk/
- Historical Statistics of the United States, aggregate GDP 1774–1781: https://hsus.cambridge.org/HSUSWeb/essay/pdf/Eg.ESS.01.pdf
- Lindert and Williamson, NBER Working Paper 17211: https://www.nber.org/papers/w17211
- Johnston and Williamson, MeasuringWorth, annual real GDP 1790–present: https://www.measuringworth.com/datasets/usgdp/ ; source-construction notes: https://www.measuringworth.com/datasets/usgdp/sourcegdp.php
- BEA real GDP via FRED GDPCA: https://fred.stlouisfed.org/series/GDPCA

## Output fields

- `linked_index_first_year_100`: linked real-GDP index with the first year represented as 100.
- `display_index_first_year_100`: display index (same as linked index for this export).
- `bridge_lower`, `bridge_upper`: low/high bounds for scenario years only.
- `status`, `source`, `method_note`: observation class, provenance and splice interpretation.
