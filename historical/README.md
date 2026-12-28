# World Historical Economic Statistics

各国モデルから独立した世界歴史経済統計基盤。現在の国家だけを過去へ投影せず、歴史的政治体、地理的領域、経済地域、史料上の観測単位を分けて管理する。GDP、国民所得、人口、労働、産業別付加価値、資本、財政、交易、物価、エネルギーを対象とする。各系列に領域、期間、単位、価格基準、出典、推計区分、方法、不確実性を付与する。観測・史料復元・統計推計・外部ベンチマーク・シナリオを混同しない。Maddison等は比較対象であり、独自推計を一致させる正解値ではない。

Historical statistics are maintained independently of country models. Distinguish historical polities, geographic territories, economic regions, and source-specific observation units. Preserve provenance, territorial scope, units, price basis, estimation class, methods, and uncertainty. External benchmarks are comparisons, not target values.

Subdirectories: database, countries, historical-regions, economic-regions, data, sources, methods, validation, schemas. Existing model datasets will be migrated only after references and automated refresh workflows are verified.


## Independent country data archives

The existing Japan, UK and US model data are archived independently. China (CHN) has a source-based historical archive built from MPD 2023, PWT 11.0 and the NBS 2025 final GDP release. The original workbooks, China extracts, annual bridge, source metadata and checksums are retained. Each archive has a `manifest.json` with exact source-to-copy paths and original blob SHAs. The country-model folders provide interactive `data.html` dashboards that read from these copied archives. The copies are independent archives; model execution paths have not yet been switched to them.
