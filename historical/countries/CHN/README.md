# China (CHN) — Historical Macroeconomic Data Archive

This archive preserves China's long-run GDP, population, capital-stock and labour-input series with their source vintages, price bases and estimation classes.

## Source architecture

- **Maddison Project Database 2023 (MPD 2023):** historical GDP per capita and population estimates. The original workbook is retained in data/raw; the China-only extract is data/historical/mpd2023_china.csv. The workbook's complete Sources sheet is preserved as data/historical/mpd2023_sources.csv.
- **Penn World Table 11.0 (PWT 11.0):** modern national-accounts output, capital stock, population, employment, hours, human capital and factor shares, 1952–2023. The original workbook is retained in data/raw; the China-only extract is data/historical/pwt110_china.csv.
- **National Bureau of Statistics of China (NBS):** 2023 GDP revised after the Fifth National Economic Census, 2024 and 2025 final-verified GDP, and official year-end population/employment observations for 2023–2025, and total fixed-asset investment for 2024–2025. These are recorded in `data/historical/nbs_official_annual.csv` and overlaid in the annual panel as distinct official-statistics fields. The 2025 final verification is the 1400573 hundred-million-yuan value published on 2026-12-28.

## Interpretation and limits

1. MPD values are historical reconstructions, not direct annual statistical observations. The source extract preserves the published non-missing anchor years. The derived annual panel uses log-linear interpolation only between published MPD anchors, never extrapolates beyond the first or last anchor, and marks GDP-per-capita and population classifications separately.
2. MPD GDP per capita and population are in 2011 international dollars and thousands of persons. GDP is derived as GDP per capita multiplied by population and converted to million international dollars.
3. PWT national-accounts GDP (rgdpna) and capital stock (rnna) are kept in their own constant 2021 national-price units (millions of 2021 US dollars). They are not spliced onto the MPD series.
4. PWT population and employment are in millions; average annual hours, human-capital index, depreciation rate and factor shares retain PWT definitions. PWT rkna is the capital-services index (2021=1), not the capital stock.
5. No pre-1952 capital stock is fabricated. The archive records the modern capital-stock series only where PWT supplies it.
6. NBS official GDP values are current-price RMB; real growth is a separate official statistic. They are not mechanically chained to PWT constant-price GDP or MPD international-dollar GDP. NBS population and employment are retained as independent official observations and do not overwrite PWT series. Total fixed-asset investment is also stored separately; it is not the same concept as national-accounts gross fixed capital formation (GFCF).
7. The NBS overlay currently contains a revised 2023 GDP value, final-verified 2024–2025 GDP, and year-end population/employment for 2023–2025 and fixed-asset investment for 2024–2025. This is not yet a complete annual NBS historical panel. The official Yearbook tables contain longer historical runs and must be transcribed/imported before the archive can claim full official-statistics coverage. Missing NBS years remain missing and must not be represented as zero or silently filled from PWT/MPD.

## Reproducibility

Run:

```bash
python -m pip install -r historical/countries/CHN/scripts/requirements.txt
python historical/countries/CHN/scripts/build_data.py
```

The build downloads the fixed MPD 2023 and PWT 11.0 workbooks from DataverseNL, verifies the MPD SHA-1 published by DataverseNL, retains the original workbooks, extracts China rows and writes checksummed outputs to data/manifest.json.

## Citations

MPD 2023 is licensed CC BY 4.0 and requires the original country papers to be cited when charting a country-specific series. The MPD workbook's Sources sheet is preserved in data/historical/mpd2023_sources.csv. Its China-specific references include:

- Broadberry, Stephen, Hanhui Guan and David Daokui Li (2018), “China, Europe, and the Great Divergence: A Study in Historical National Accounting, 980–1850,” *The Journal of Economic History*, 78(4), 955–1000. [https://doi.org/10.1017/S0022050718000529](https://doi.org/10.1017/S0022050718000529).
- Xu, Yi, Zhihong Shi, Bas van Leeuwen, Yuping Ni, Zipeng Zhang and Ye Ma (2017), “Chinese National Income, ca. 1661–1933,” *Australian Economic History Review*, 57(3), 368–393. [https://doi.org/10.1111/aehr.12127](https://doi.org/10.1111/aehr.12127).
- Wu, Harry X. (2014), “China’s Growth and Productivity Performance Debate Revisited: Accounting for China’s Sources of Growth with a New Data Set,” The Conference Board Economics Program Working Paper Series, EPWP #14-01. [Working paper](https://www.conference-board.org/pdf_free/workingpapers/EPWP1401.pdf).

Database references:

- Bolt, Jutta and Jan Luiten van Zanden (2024), “Maddison style estimates of the evolution of the world economy: A new 2023 update,” *Journal of Economic Surveys*. DOI: [10.1111/joes.12618](https://doi.org/10.1111/joes.12618). MPD 2023, CC BY 4.0.
- Feenstra, Robert C., Robert Inklaar and Marcel P. Timmer (2015), “The Next Generation of the Penn World Table,” *American Economic Review*, 105(10), 3150–3182. PWT 11.0, CC BY 4.0.
- National Bureau of Statistics of China, “Bulletin on the Revision of Annual GDP Data for 2023,” 2024-12-27: [NBS 2023 revision](https://www.stats.gov.cn/english/PressRelease/202412/t20241231_1958128.html).
- National Bureau of Statistics of China, “Statistical Communiqué on the 2024 National Economic and Social Development,” 2025-02-28: [NBS 2024 communiqué](https://www.stats.gov.cn/english/PressRelease/202502/t20250228_1958822.html).
- National Bureau of Statistics of China, “Announcement on the Final Verification of GDP in 2024,” 2025-12-26: [NBS 2024 release](https://www.stats.gov.cn/sj/zxfb/202512/t20251226_1962144.html).
- National Bureau of Statistics of China, “Announcement on the Final Verification of GDP in 2025,” 2026-12-28: [NBS 2025 release](https://www.stats.gov.cn/sj/zxfb/202612/t20261228_1966164.html).

Data vintages are not silently merged. The original workbooks, source-reference sheet and generated extracts are retained so future model development can reproduce the transformations.
