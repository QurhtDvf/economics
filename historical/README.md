# World Historical Economic Statistics

各国モデルから独立した世界歴史経済統計基盤。現在の国家だけを過去へ投影せず、歴史的政治体、地理的領域、経済地域、史料上の観測単位を分けて管理する。GDP、国民所得、人口、労働、産業別付加価値、資本、財政、交易、物価、エネルギーを対象とする。各系列に領域、期間、単位、価格基準、出典、推計区分、方法、不確実性を付与する。観測・史料復元・統計推計・外部ベンチマーク・シナリオを混同しない。Maddison等は比較対象であり、独自推計を一致させる正解値ではない。

Historical statistics are maintained independently of country models. Distinguish historical polities, geographic territories, economic regions, and source-specific observation units. Preserve provenance, territorial scope, units, price basis, estimation class, methods, and uncertainty. External benchmarks are comparisons, not target values.

## Historical GDP Atlas

[国別Historical GDP統合ビュー / Country-by-country Historical GDP Atlas](./)

各国の長期GDPを、実質GDP成長率を連鎖した国別指数として表示する。日本・英国は長期実質GDP系列、フランスはMPD 2023・IMF IFS実質GDP成長率・INSEE公式実質GDP成長率、中国はMPD 2023・Wu（2014）の1950–1952年ブリッジ・NBS公式成長率、ドイツはMPD 2023・Destatis公式連鎖実質GDP成長率を接続した。米国は植民地期の産業別付加価値推計、独立革命期の史料制約付きブリッジ、MeasuringWorthの1790–1928年実質GDP、BEAの1929年以降の実質GDPを接続した。米国の1775–1790年は観測値ではなく、史料上の集計GDP変化と一人当たり実質所得・人口の条件付き推計から作成したシナリオであり、グラフでは破線と幅で区別する。指数は国別の初年=100であり、国際的なGDP水準比較には使用しない。接続の詳細は[統合系列の方法論](./data/processed/linked_real_gdp_index.md)と[統合系列データ](./data/processed/linked_real_gdp_index.csv)を参照。

The atlas presents six country-specific linked real-GDP growth indices. France links MPD 2023 historical GDP (through 1950), IMF IFS real-GDP growth (1951–2022), and INSEE official real-GDP volume growth (2023–2025). China links MPD 2023, a Wu (2014) 1950–1952 bridge and official NBS growth; Germany links MPD 2023 to Destatis chain-linked real-GDP growth at 1970. The US chain combines the colonial sectoral reconstruction, a clearly marked source-constrained Revolutionary-era scenario bridge, Johnston–Williamson / MeasuringWorth real GDP for 1790–1928, and BEA real GDP from 1929. The scenario bridge is shown with a dashed line and a low/high range. Every index starts at 100 in its own first year; indices are not comparable as absolute GDP levels across countries.

## Independent country data archives

- **Japan:** archived long-run GDP, population and factor-input data.
- **France (FRA):** MPD 2023 historical reconstruction through 1950, IMF IFS real-GDP growth for 1951–2022, and INSEE official real-GDP volume growth for 2023–2025, with documented population interpolation.
- **China (CHN):** MPD 2023, PWT 11.0 and NBS official GDP benchmarks, with raw workbooks, country extracts, source register, annual panel and checksums.
- **Germany (DEU):** MPD 2023, PWT 11.0 and Destatis official annual indicators, with raw workbooks, source register, annual panel and checksums.
- **United Kingdom (GBR):** extensive historical reconstruction and national-accounts source archive.
- **United States (USA):** colonial and modern historical reconstruction datasets.

Each country archive is independent of the model's execution paths. Model readers are not silently redirected to the archive; source copies, generated series and model calibration remain separately auditable.
