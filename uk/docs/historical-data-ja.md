# 英国歴史経済データ：実データ取込・接続仕様

## データ構築の考え方

1086年から現代までを単一の「実績GDP」系列とみなさない。史料ベンチマーク、研究者による歴史復元、当時の公式統計、現代ONS統計を別の観測状態として保持し、地理的範囲・価格基準・産業分類・会計体系・統計ヴィンテージを記録する。

## 主要な原資料と対象期間

| 期間 | 原資料 | 主な変数・用途 |
|---|---|---|
| 1086 | Domesday Book由来のベンチマーク（BoE Millennium / James Walker） | 人口・課税対象資源等の基準点。年次GDPではない |
| 1270–1870 | Broadberry, Campbell, Klein, Overton and van Leeuwen | GDP、人口、農業・工業・サービス生産、労働生産性 |
| 1838–2025 | ONS historical population estimates | 総人口・地域別人口等の長期系列。人口年齢・性別の表構造を確認して抽出 |
| 1841 | Horrell, Humphries and Weale | 産業連関表による産業間投入構造の歴史的基準点 |
| 1842–1920 | Solomou and Thomas | 所得面からのGDP再推計 |
| 1855–1965 | Feinstein (1972) | 国民所得・支出・産出、人口・労働力 |
| 1750–1920 | Feinstein and Pollard | 資本形成、粗・純資本ストック、純貿易 |
| 1920–1990 | Sefton and Weale | バランス済み国民勘定 |
| 1948–1997 | ONS旧体系Blue Book再構成 | 公式国民勘定のESA95以前の接続 |
| 1990年代以降 | ONS Blue Book / UK Economic Accounts | GDP、GVA、投資、雇用、資本ストック |

Bank of England Millennium v3.1は1086年のDomesday由来ベンチマークを含む長期統計コンパイルであり、年次65系列、四半期48系列、月次26系列を収録する。これは複数の研究・公式資料を接続した二次的コンパイルであるため、個別原資料と区別して保持する。

## 自動取得と表抽出

```bash
cd uk
python -m pip install -r requirements.txt
python scripts/ingest_historical_data.py
python scripts/extract_research_workbooks.py
python scripts/build_reconstructed_series.py
python scripts/calibrate_historical_model.py
python scripts/build_historical_model_panel.py
python scripts/run_model.py --scenario baseline --years 40 --calibration historical
python -m unittest discover -s tests -v
```

- `data/historical/raw/`：取得した原CSV・原Excel
- `millennium_annual.csv` 等：BoE系列の頻度別正規化データ
- `ons_series.csv`：取得に成功したONS系列
- `ons_download_status.json`：ONS系列ごとの成功・失敗記録
- `research_workbook_inventory.json`：研究ブックの取得状況
- `research_tables/`：ワークシート単位のセル値抽出CSV
- `reconstructed_observations.csv`：Broadberry、Feinstein、Sefton-Weale、旧ONS Blue Book、ONS人口表から列を明示して復元した系列
- `historical_observations_long.csv`：BoE・ONS・歴史研究資料を出典別に保持した統合台帳
- `historical_calibration.json`：国民所得・資本・労働・人口から推計した較正値と根拠
- `tfp_residual_history.csv`：長期生産性残差の年次推計
- `data/derived/baseline_historical_calibrated.json`：歴史データ較正を適用した40年DSGE経路
- `input_output_1841.csv` / `industry_accounts_1841.csv`：1841年産業連関・産業別付加価値・雇用・資本
- `historical_model_panel.csv` / `historical_model_panel.json`：出典を混ぜずに整理したモデル入力候補パネル
- `research_table_inventory.json`：シート名・行列数・抽出状況
- `observations_long.csv` と `summary.json`：出典情報付き観測台帳・カバレッジ

Excel抽出はセル位置と値を保持する段階であり、列の意味を推測してGDP・雇用・投資の変数へ自動割当てしない。表題、脚注、単位、地域、価格基準を照合した後にモデル変数へマッピングする。

## ONS系列

現行登録系列には実質GDP（ABMI）、実質総固定資本形成（NPQT）、人口（UKPOP）、農業・製造業・建設業・サービスGVA数量指数（L2KL、L2KX、L2N8、L2NC）、産業別GVA実質額（KL8S、KL8V、KL9D）、総GVA実質額（ABMM）、総資本ストック（MLR2）、純資本ストック（MLR3）、固定資本減耗（CIHA）、就業者数（MGRZ）、就業率（LF24）、総実労働時間（YBUS）、平均実労働時間（YBUV）を含む。L2KL等は指数系列、KL8S等は連鎖数量方式による£m実質額であり、現在価格系列と混同しない。資本ストックMLR2は1995年以降であり、1750年以降の資本系列の代替ではない。ONSのアクセス制限や一時障害がある場合、失敗系列を記録して他の原資料の取込を続ける。

## 領域・統計接続

1086年のDomesdayはイングランドの史料ベンチマークである。1270年以降の中世推計は主にイングランドである。BroadberryのGDP・人口表は1700年からGreat Britain集計を掲載しているため、1700～1706年は憲法上の合同年（1707年）と区別し、原資料の集計領域をそのまま保持する。BoEの一般的な領域区分では1707年の合同後をグレートブリテン、1801年の合同後はグレートブリテン及びアイルランド連合王国を対象とする。1920年にはアイルランドを含む旧定義と北アイルランドを対象とする新定義の二つの推計が存在する資料がある。1922年以降の英国系列と機械的に接続せず、原資料の領域定義を保存する。

1841年のHorrell・Humphries・Weale産業連関表を産業間取引構造の歴史的ベンチマークとして取り込む。これは単年の投入構造であり、全期間の産業連関表を意味しない。ONSの1838–2025年人口推計はBoEの長期人口系列を照合する公式統計の基準とする。

Feinsteinの原資料は1920年に二つの定義を掲げ、1922年のアイルランド自由国成立をめぐる統計範囲の変更を明記している。したがって1920年を単一値に潰さず、接続用ブリッジとして扱う。

## モデルへの接続ルール

1. 実質GDPは価格基準・市場価格/要素費用・連鎖方式・基準年を分離する。
2. 産業別付加価値はSIC分類変更を対応表で接続し、指数系列と金額系列を混ぜない。
3. 労働投入は就業者数、労働力人口、労働時間、職業構成を区別する。
4. 資本形成はフロー、資本ストックは期末ストック、減耗は別変数とする。ONSのGFCF/GDP比、純資本ストック/GDP比、ONS固定資本減耗率をそれぞれ区別して較正する。
5. 労働投入は就業者数だけでなく総実労働時間を用いる。就業者数/総人口を労働供給の初期比率、平均実労働時間を基準年の労働時間係数とし、総実労働時間の成長率から人口成長率を差し引いて労働投入成長率を設定する。
6. 1086年はベンチマーク観測として保存し、年次系列を補間して作らない。
7. 欠損をゼロ補完しない。推計・補間を行う場合は元観測と別系列にし、方法・不確実性を記録する。
8. 観測値は `observed`、史料復元値は `reconstructed`、較正値は `calibrated`、シナリオは `scenario` とする。

## 出典

- [Bank of England: Research datasets](https://www.bankofengland.co.uk/statistics/research-datasets)
- [ESCoE: National Accounts](https://www.escoe.ac.uk/research/historical-data/national-accounts-2/)
- [ESCoE: Capital and Productivity](https://www.escoe.ac.uk/research/historical-data/capital-and-productivity/)
- [ESCoE: Population, employment and unemployment](https://www.escoe.ac.uk/research/historical-data/costs-prices-and-the-labour-market/)
- [ESCoE: Industry and the Supply Side](https://www.escoe.ac.uk/research/historical-data/industry-and-the-supply-side/)
- [ONS: UK Economic Accounts](https://www.ons.gov.uk/economy/nationalaccounts/uksectoraccounts/datasets/unitedkingdomeconomicaccountsmainaggregates/current)
