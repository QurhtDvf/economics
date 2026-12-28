[Historical Data Explorer](historical-dashboard.html)

# Japan Economic Model
- [長期統計ダッシュボード（GDP・人口・資本）](data.html)

[日本語](README.md) | [English](README.en.md)

## 実行画面
- [日本語版](index.html)
- [English version](en/index.html)
- [長期GDP・成長会計モデル（日本語）](long-run/index.html)
- [Long-run GDP and growth-accounting model (English)](en/long-run/index.html)

## モデル構成
- **四半期景気循環モデル**：四半期GDPの成長率、トレンド、GDPギャップ、条件付き予測。
- **歴史GDP再構成**：Saito and Settsu (2024) の17ベンチマークから1721年～最新公表年の年次系列を作成。1971～2010年は世界銀行の年次実質GDP・人口成長率をベンチマーク間に配分し、両端の公表ベンチマーク水準を維持する。2011年以降は2010年ベンチマークから世界銀行の実質GDP成長率で接続する。1721～1970年のベンチマーク間は対数線形補間である。
- **統計系列ブリッジ検証**：JIP 2015・JIP 2026・WDI・内閣府SNAの重複期間における成長率差を比較し、価格基準・対象範囲・定義の違いを診断。
- **四半期GDP接続**：2015年第1四半期～最新四半期の内閣府SNA前期比成長率を連鎖し、2025年年次GDP水準に接続した四半期指数を表示。
- **歴史的成長会計**：Fukao, Makino and Settsu (2019) Appendix Table 1から1874～1940年の全37列・全67年分の原表を取り込み、1885～1940年の年次マクロ成長会計を再計算する。Appendix Table 2の1937～1970年、RIETI JIP 2015の1970～2012年、JIP 2026の1994～2023年は、統計ビンテージと公表頻度を保った別パネルとして扱う。
- **条件付き予測**：総務省の最新男女別・5歳階級別人口を初期値とするコーホート要因法で人口を推計し、労働・資本・TFPを通じてGDP指数を予測。
- **最新SNA実績**：内閣府の2026年7–9月期2次速報と2025年度年次推計を、歴史的な1990年国際ドル系列とは別系列で表示。

## データと推計結果
主要データは `data/historical/gdp_per_capita_benchmarks.csv`、`gdp_wdi_link.csv`、`ltes_appendix_table1_1874_1940.csv`、`factor_panel_1885_1940.csv`、`factor_panel_1937_1970.csv`、`factor_panel_jip2015_1970_2012.csv`、`jip2015_growth_accounting_periods.csv`、`factor_panel_jip.csv`、人口系列 `population_benchmarks.csv`、最新SNA実績 `sna_latest_observations.csv` に格納する。推計結果は `data/estimated/` に出力する。Appendix Table 1の原表は `data/historical/ltes_appendix_table1_1874_1940.csv`、派生した成長会計は `data/estimated/growth_accounting_1885_1940.csv` に出力する。単位・出典・系列の定義は `data/historical/README.md` と設計書に記載する。

## 統計系列の読み方
長期GDPの年次系列には、原資料に掲載されたベンチマーク、ベンチマーク間の補間値、世界銀行の実質GDP成長率を基準年に連鎖した値が含まれる。これらは `data_class` で区別し、補間値や成長率接続値を独立した年次実績として扱わない。成長会計についても、原資料が年次で公表する値と期間平均で公表する値を区別し、期間平均を年次値に置き換えない。価格基準・対象地域・統計定義が異なる系列は、定義を確認せずに水準接続しない。各系列の対象期間、単位、出典および接続上の扱いは長期モデル設計書に示す。

## 実行方法
```bash
cd japan
python -m pip install -r requirements.txt
python scripts/refresh_wdi_data.py
python scripts/refresh_jip2015_data.py
python scripts/refresh_jip2026_data.py
python scripts/validate_historical_data.py
python -m unittest discover -s tests -p "test_*.py"
python scripts/build_long_run.py
```

GitHub Actionsは世界銀行APIの1970年以降のGDP・人口系列とFukao et al. Appendix Table 1を取得し、データ検証、テスト、再推計を行って入力データと推計結果をmainへ自動コミットする。JIP 2015/2026は各公式ワークブックから取得する。

## 人口モデル
初期人口は2026年7月1日確定値の男女別21階級（5歳刻み）を使用する。出生率、男女別生存率、年齢別移民配分を明示した5年刻みのコーホート要因法で、年次人口・生産年齢人口を算出する。これらの将来仮定は社人研の公式推計ではない。
