# France (FRA) — historical GDP series

## Coverage and construction

The annual atlas series covers **1276–2025** (750 consecutive observations).

- **1276–1950 — historical reconstruction:** MPD 2023 real GDP per capita in 2011 international dollars multiplied by population (thousands) and divided by 1,000, producing million 2011 international dollars. The MPD French GDP-per-capita estimates for 1276–1800 draw on Ridolfi and Nuvolari (2021).
- **Population before 1820:** MPD supplies population benchmarks for 1000, 1500, 1600 and 1700, then annual values from 1820. Missing annual values from 1276–1819 are log-linearly interpolated between these benchmarks in this project. The MPD source notes that its 1825–1860 French population segment is smoothed/interpolated; these years are flagged separately.
- **1951–2022 — IMF IFS growth splice:** annual growth rates are calculated from IMF International Financial Statistics real GDP for France (FRED series `NGDPRXDCFRA`) and chained from the MPD 1950 endpoint. The IMF level series is in millions of domestic currency; **only growth rates are used**, not its currency levels. Its 1950 observation supplies the first growth-rate denominator.
- **2023–2025 — INSEE official splice:** official national-accounts real GDP volume growth (+1.6%, +1.5%, +0.8%) is chained from the 2022 endpoint. The INSEE figures are expressed as volume growth at previous-year prices, so no conversion from euros to international dollars is attempted.

The chart displays a country index (1276=100), not a common-currency GDP amount. It is not suitable for comparing absolute GDP levels with other countries. Pre-1820 population and GDP estimates are particularly uncertain; medieval and early-modern annual movements should be interpreted as historical reconstructions rather than precise observations.

## Files

- `data/historical/mpd2023_france.csv`: France extract from MPD 2023, including the 1000 population benchmark and annual GDP-per-capita observations from 1276.
- `data/historical/imf_real_gdp_1950_2025.csv`: IMF IFS annual real-GDP levels; growth rates are used for 1951–2022. The 2023–2025 IMF observations are retained for comparison, not used in the final chain.
- `data/historical/insee_real_gdp_growth_2023_2025.csv`: official INSEE real-GDP volume growth rates used for the final splice.
- `data/derived/france_long_run_annual.csv`: annual GDP series, interpolated population, source values, growth rates and splice classifications.
- `data/manifest.json`: provenance and construction metadata.
- `scripts/build_data.py`: offline rebuild script; requires only Python's standard library.

## Sources

- Bolt, J. and van Zanden, J. L. (2024), “Maddison style estimates of the evolution of the world economy: A new 2023 update,” *Journal of Economic Surveys*, doi:10.1111/joes.12618.
- Maddison Project Database 2023, DataverseNL, doi:10.34894/INZBF2. Original France sources cited in the MPD Sources sheet include Ridolfi, L. and Nuvolari, A. (2021), “L'histoire immobile? A reappraisal of French economic growth using the demand-side approach, 1280–1850,” *European Review of Economic History*, 25(3), 405–428, doi:10.1093/ereh/heab012.
- IMF International Financial Statistics, real GDP for France (FRED series NGDPRXDCFRA): https://fred.stlouisfed.org/series/NGDPRXDCFRA. Annual series, 1950–2025, millions of domestic currency; growth rates only are used for 1951–2022.
- INSEE, *The national accounts in 2025*, GDP volume growth and 2020-base national accounts: https://www.insee.fr/en/statistiques/8988863.

## Reproduction and provenance

The MPD extract is a France-only subset of the MPD 2023 “Full data” sheet. For reproducibility, it was extracted from the secondary CSV transcription at [nbrosse/ai-field-notes](https://github.com/nbrosse/ai-field-notes/blob/d633658d99054014459859603539123f3a2d371d/manuscripts/data/maddison_gdp_population.csv); that file records the original DataverseNL workbook checksum (SHA-1 `1480521f602fbd5df64e108867ac971caa00ed1a`, 4,903,804 bytes). The official dataset is MPD 2023, DataverseNL DOI 10.34894/INZBF2. The IMF series was transcribed from the FRED table-data page and preserves the original series ID and units. No nominal GDP series is used.
