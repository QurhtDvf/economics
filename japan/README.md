# Japan Economic Model

[日本語](README.md) | [English](README.en.md)

## 実行画面
- [日本語版](index.html)
- [English version](en/index.html)
- [長期GDP・成長会計モデル（日本語）](long-run/index.html)
- [Long-run GDP and growth-accounting model (English)](en/long-run/index.html)

## モデル構成
- **四半期景気循環モデル**：四半期GDPの成長率、トレンド、GDPギャップ、条件付き予測。
- **歴史GDP再構成**：Saito and Settsu (2024) の17ベンチマークから1721年～最新公表年の年次系列を作成。ベンチマーク間は対数線形補間であり、補間値は年次実績ではない。2011年以降は世界銀行の実質GDP成長率で接続した値。
- **歴史的成長会計**：Fukao, Makino and Settsu (2019) Appendix Table 2から1937～1970年、RIETI JIP 2015から1970～2012年の年次要素投入指数と期間別TFP、JIP 2026から1994～2023年の要素投入・TFPを取り込む。
- **条件付き予測**：総務省の最新男女別・5歳階級別人口を初期値とするコーホート要因法で人口を推計し、労働・資本・TFPを通じてGDP指数を予測。
- **最新SNA実績**：内閣府の2026年7–9月期2次速報と2025年度年次推計を、歴史的な1990年国際ドル系列とは別系列で表示。

## データと推計結果
主要データは `data/historical/gdp_per_capita_benchmarks.csv`、`gdp_wdi_link.csv`、`factor_panel_1937_1970.csv`、`factor_panel_jip.csv`、人口系列 `population_benchmarks.csv`、最新SNA実績 `sna_latest_observations.csv` に格納する。推計結果は `data/estimated/` に出力する。単位・出典・系列の定義は `data/historical/README.md` と設計書に記載する。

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

GitHub Actionsは月次・手動実行で世界銀行APIからGDP・人口を更新し、データ検証、テスト、再推計を行って入力データと推計結果をmainへ自動コミットする。JIP・LTES・SNAの原資料については、取得元の公表版と統計定義を確認したうえで各更新処理に反映する。

## 人口モデル
初期人口は2026年7月1日確定値の男女別21階級（5歳刻み）を使用する。出生率、男女別生存率、年齢別移民配分を明示した5年刻みのコーホート要因法で、年次人口・生産年齢人口を算出する。これらの将来仮定は社人研の公式推計ではない。
