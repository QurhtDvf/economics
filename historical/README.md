# World Historical Economic Statistics

各国モデルから独立した世界歴史経済統計基盤。現在の国家だけを過去へ投影せず、歴史的政治体、地理的領域、経済地域、史料上の観測単位を分けて管理する。GDP、国民所得、人口、労働、産業別付加価値、資本、財政、交易、物価、エネルギーを対象とする。各系列に領域、期間、単位、価格基準、出典、推計区分、方法、不確実性を付与する。観測・史料復元・統計推計・外部ベンチマーク・シナリオを混同しない。Maddison等は比較対象であり、独自推計を一致させる正解値ではない。

Historical statistics are maintained independently of country models. Distinguish historical polities, geographic territories, economic regions, and source-specific observation units. Preserve provenance, territorial scope, units, price basis, estimation class, methods, and uncertainty. External benchmarks are comparisons, not target values.

Subdirectories: database, countries, historical-regions, economic-regions, data, sources, methods, validation, schemas. Existing model datasets will be migrated only after references and automated refresh workflows are verified.

## Independent country data archives

- **Japan:** archived long-run GDP, population and factor-input data.
- **China (CHN):** MPD 2023, PWT 11.0 and NBS official GDP benchmarks, with raw workbooks, country extracts, source register, annual panel and checksums.
- **Germany (DEU):** MPD 2023, PWT 11.0 and Destatis official annual indicators, with raw workbooks, source register, annual panel and checksums.
- **United Kingdom (GBR):** extensive historical reconstruction and national-accounts source archive.
- **United States (USA):** colonial and modern historical reconstruction datasets.

Each country archive is independent of the model's execution paths. Model readers are not silently redirected to the archive; source copies, generated series and model calibration remain separately auditable.
