# World Historical Economic Statistics

各国モデルから独立した世界歴史経済統計基盤。現在の国家だけを過去へ投影せず、歴史的政治体、地理的領域、経済地域、史料上の観測単位を分けて管理する。GDP、国民所得、人口、労働、産業別付加価値、資本、財政、交易、物価、エネルギーを対象とする。各系列に領域、期間、単位、価格基準、出典、推計区分、方法、不確実性を付与する。観測・史料復元・統計推計・外部ベンチマーク・シナリオを混同しない。Maddison等は比較対象であり、独自推計を一致させる正解値ではない。

Historical statistics are maintained independently of country models. Distinguish historical polities, geographic territories, economic regions, and source-specific observation units. Preserve provenance, territorial scope, units, price basis, estimation class, methods, and uncertainty. External benchmarks are comparisons, not target values.

## Historical GDP Atlas

[国別Historical GDP統合ビュー / Country-by-country Historical GDP Atlas](./)

各国の長期GDPを、実質成長率を連鎖した国別指数として表示する。日本・英国は既存の長期実質GDP系列、中国はMPD 2023からWu（2014）の1950–1952年ブリッジを経てNBS公式実質GDP成長率へ、ドイツはMPD 2023から1970年を接続点としてDestatis公式連鎖実質GDP成長率へ接続した。米国は植民地期の実質GDP推計、1790年以降の歴史GDP系列、BEA実質GDPの価格基準が異なるため、現時点では別系列を維持し、名目・実質を誤って接続しない。指数は国別の初年=100であり、国際的なGDP水準比較には使用しない。接続の詳細は[統合系列の方法論](./data/processed/linked_real_gdp_index.md)と[統合系列データ](./data/processed/linked_real_gdp_index.csv)を参照。

The atlas presents country-specific linked real-GDP growth indices. Japan and the UK retain their existing long-run real-GDP reconstructions. China links MPD 2023 to an explicitly identified Wu (2014) 1950–1952 bridge and then to official NBS real-GDP growth; Germany links MPD 2023 to Destatis chain-linked real-GDP growth at 1970. The US colonial reconstruction, nominal historical GDP and modern BEA real GDP remain separate until a source-consistent 1790–1928 real-GDP series and colonial bridge are integrated. Every index starts at 100 in its own first year; the indices are not comparable as absolute GDP levels across countries.

## Independent country data archives

- **Japan:** archived long-run GDP, population and factor-input data.
- **China (CHN):** MPD 2023, PWT 11.0 and NBS official GDP benchmarks, with raw workbooks, country extracts, source register, annual panel and checksums.
- **Germany (DEU):** MPD 2023, PWT 11.0 and Destatis official annual indicators, with raw workbooks, source register, annual panel and checksums.
- **United Kingdom (GBR):** extensive historical reconstruction and national-accounts source archive.
- **United States (USA):** colonial and modern historical reconstruction datasets.

Each country archive is independent of the model's execution paths. Model readers are not silently redirected to the archive; source copies, generated series and model calibration remain separately auditable.
