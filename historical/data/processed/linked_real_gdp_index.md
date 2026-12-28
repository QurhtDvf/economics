# Linked long-run GDP index

The atlas displays country-specific indexed series (first year = 100). Source values, statuses, source labels and splice notes are retained in `linked_real_gdp_index.csv`. These are not common-currency GDP levels and must not be compared as absolute GDP across countries.

## Splicing rules

- **Japan:** existing long-run reconstructed real-GDP series.
- **United Kingdom:** Bank of England historical composite linked to ONS annual GDP chain-volume measures.
- **China:** MPD 2023 real GDP through 1950; 1951–1952 bridge uses Wu (2014) real-GDP index values (1950=68.4, 1951=87.0, 1952=100.0); from 1953 onward NBS constant-price annual real-GDP growth observations are chained. The bridge is a research estimate, not an official NBS GDP level.
- **Germany:** MPD 2023 real GDP through 1970; from 1971 onward Destatis annual chain-linked real-GDP growth is chained to the MPD 1970 level. Destatis covers the former Federal Republic including West Berlin through 1990 and unified Germany from 1991.
- **United States:** colonial real-GDP reconstruction, 1790–2020 nominal GDP, and BEA real GDP are kept as distinct source series where price bases differ. No nominal-to-real splice or unsupported 1775–1789 interpolation is made. A single real-GDP chain requires the annual MeasuringWorth real-GDP observations for 1790–1928 and a documented colonial-to-national bridge.

## Sources

- Maddison Project Database 2023: https://www.rug.nl/ggdc/historicaldevelopment/maddison/
- Wu (2014), Chinese real GDP index bridge, 1952=100.
- National Bureau of Statistics of China: https://www.stats.gov.cn/
- Destatis national accounts, GENESIS table 81000-0001: https://www.destatis.de/
- Bank of England millennium dataset: https://www.bankofengland.co.uk/statistics/research-datasets
- ONS GDP chain-volume measures: https://www.ons.gov.uk/
- Johnston and Williamson, MeasuringWorth: https://www.measuringworth.com/datasets/usgdp/
- BEA real GDP via FRED GDPCA: https://fred.stlouisfed.org/series/GDPCA
