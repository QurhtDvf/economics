# Historical series and coverage

The extension begins with the earliest defensible observations, not a fabricated annual backcast.

- Population: Edo-period benchmarks from 1721, 1786, 1792 and 1846; annual estimates for 1847–1870; official historical estimates from 1872; census benchmarks thereafter.
- GDP, employment, capital and TFP: Hitotsubashi historical national accounts and growth-accounting research provide a coherent annual framework from 1874 to 1940, with important early-year gaps in individual variables. The canonical panel preserves missing values.
- 1940–1970: linked historical estimates and LTES.
- 1970 onward: official SNA and JIP productivity/capital series, retaining benchmark and revision metadata.
- Modern quarterly GDP: retain the existing Cabinet Office series and its vintage.

annual_factor_panel.csv is a normalized import target. Empty cells mean not observed or not yet transcribed; they must never be silently filled with zero. quality_flag records the evidence class. Sources:

- IPSS, Population Statistics of Japan 2003, Tables 1.5–1.6: https://www.ipss.go.jp/p-info/e/psj2003/psj2003.pdf
- Statistics Bureau, 2015 Population Census, Table 1.1: https://www.stat.go.jp/english/data/kokusei/2015/poj/pdf/2015poj.pdf
- Hitotsubashi University LTES database: https://d-infra.ier.hit-u.ac.jp/Japanese/ltes/a000.html
- Fukao, Makino & Settsu (2019), Structural Change, Capital Deepening, and TFP Growth in Japan: 1885–1970: https://www.ier.hit-u.ac.jp/Common/publication/DP/DPS-A693.pdf
