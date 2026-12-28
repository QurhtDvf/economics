# World Historical Economic Statistics

各国モデルから独立した世界歴史経済統計基盤。現在の国家だけを過去へ投影せず、歴史的政治体、地理的領域、経済地域、史料上の観測単位を分けて管理する。GDP、国民所得、人口、労働、産業別付加価値、資本、財政、交易、物価、エネルギーを対象とする。各系列に領域、期間、単位、価格基準、出典、推計区分、方法、不確実性を付与する。観測・史料復元・統計推計・外部ベンチマーク・シナリオを混同しない。Maddison等は比較対象であり、独自推計を一致させる正解値ではない。

Historical statistics are maintained independently of country models. Distinguish historical polities, geographic territories, economic regions, and source-specific observation units. Preserve provenance, territorial scope, units, price basis, estimation class, methods, and uncertainty. External benchmarks are comparisons, not target values.

## Historical GDP Atlas

[国別Historical GDP統合ビュー / Country-by-country Historical GDP Atlas](./)

各国の長期的な生産規模の推移を、歴史統計・国民経済計算・研究機関による歴史的推計に基づいて可視化する。系列ごとに対象期間、単位、価格基準、出典、推計上の位置づけを明示し、統計概念や価格基準の異なる系列は別々のグラフに表示する。表示値は各系列の初年を100とする指数であり、長期間の成長を読み取れるよう縦軸には対数目盛を用いる。このため、グラフは各系列の期間内の変化を示すものであり、異なる系列間のGDP水準を直接比較するものではない。中国・ドイツでは歴史的ベンチマークと各国公式統計を別々に表示し、米国では植民地期の実質推計と近代の名目GDPを分離する。

The atlas presents long-run output trends using historical estimates and national accounts. Each source series is shown in its own chart with its period, unit, price basis, provenance, and estimation status. Values are indexed to 100 in each series' first year and plotted on a logarithmic scale so long-run changes remain visible. The charts describe within-series movements; they are not intended for direct comparison of GDP levels across series with different concepts or price bases.

## Independent country data archives

- **Japan:** archived long-run GDP, population and factor-input data.
- **China (CHN):** MPD 2023, PWT 11.0 and NBS official GDP benchmarks, with raw workbooks, country extracts, source register, annual panel and checksums.
- **Germany (DEU):** MPD 2023, PWT 11.0 and Destatis official annual indicators, with raw workbooks, source register, annual panel and checksums.
- **United Kingdom (GBR):** extensive historical reconstruction and national-accounts source archive.
- **United States (USA):** colonial and modern historical reconstruction datasets.

Each country archive is independent of the model's execution paths. Model readers are not silently redirected to the archive; source copies, generated series and model calibration remain separately auditable.
