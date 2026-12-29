# France (FRA) — historical GDP series

## Coverage and construction

The annual atlas series covers **1276–2025** (750 observations).

- **1276–2022:** Maddison Project Database 2023 (MPD 2023) real GDP per capita in 2011 international dollars multiplied by population (thousands), yielding million 2011 international dollars as the source-level measure (GDP per capita × population in thousands ÷ 1,000).
- MPD population is supplied at benchmarks for 1000, 1500, 1600 and 1700, then annually from 1820. Population for 1276–1819 is log-linearly interpolated between those benchmarks in this project. The MPD source itself notes that its 1825–1860 French population segment is smoothed/interpolated; those years are flagged separately.
- **2023–2025:** INSEE official national-accounts real GDP volume growth (+1.6%, +1.5%, +0.8%) chained from the MPD 2022 endpoint. This is a growth-rate splice, not a direct level conversion between PPP dollars and euros.

The chart displays a country index (1276=100). It is not a common-currency GDP amount or comparable to another country's index level. Early GDP-per-capita estimates and population benchmarks have substantial uncertainty; annual medieval/early-modern fluctuations should be read as historical estimates, not precise annual measurements.

## Files

- `data/historical/mpd2023_france.csv`: filtered MPD 2023 observations for France, preserving missing population values as missing.
- `data/historical/imf_real_gdp_1950_2025.csv`: IMF IFS annual real-GDP levels; growth rates are used for 1951–2022, while 2023–2025 are retained for comparison.
- `data/historical/insee_real_gdp_growth_2023_2025.csv`: official INSEE growth rates used for the final splice.
- `data/derived/france_long_run_annual.csv`: annual derived population and GDP series, source status and splice flags.
- `data/manifest.json`: provenance and construction metadata.

## Sources

- Bolt, J. and van Zanden, J. L. (2024), “Maddison style estimates of the evolution of the world economy: A new 2023 update,” *Journal of Economic Surveys*, doi:10.1111/joes.12618.
- Maddison Project Database 2023, DataverseNL, doi:10.34894/INZBF2. Original France sources cited in the MPD Sources sheet: Ridolfi, L. and Nuvolari, A. (2021), “L'histoire immobile?,” *European Review of Economic History*, 25(3), 405–428, for 1276–1800; other periods draw on the original Maddison database, UN national accounts and Total Economy Database as documented by MPD.
- IMF International Financial Statistics, real GDP for France (FRED series NGDPRXDCFRA): https://fred.stlouisfed.org/series/NGDPRXDCFRA (annual domestic-currency levels; growth rates used for 1951–2022).
- INSEE, *The national accounts in 2025*, GDP volume growth and 2020-base national accounts: https://www.insee.fr/en/statistiques/8988863.

## Reproduction notes

The source extract is a France-only subset of the MPD 2023 “Full data” sheet. For reproducibility, the subset was extracted from the secondary CSV transcription at [nbrosse/ai-field-notes](https://github.com/nbrosse/ai-field-notes/blob/d633658d99054014459859603539123f3a2d371d/manuscripts/data/maddison_gdp_population.csv); that file records the original DataverseNL workbook checksum (SHA-1 1480521f602fbd5df64e108867ac971caa00ed1a; 4,903,804 bytes). The official dataset is MPD 2023, DataverseNL DOI 10.34894/INZBF2. Annual GDP per capita is complete from 1276 to 2022 in the extract. Population is not complete annually before 1820, so this project applies log-linear interpolation only between the documented MPD population benchmarks. IMF IFS growth is chained from 1951 through 2022; INSEE volume growth is chained from 2023 onward. No nominal GDP values or currency conversions are used.
