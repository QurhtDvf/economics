# 英国歴史経済データ：実データ取込・接続仕様

## 取込対象

実データを再取得し、原系列を保持したうえで長形式の観測台帳へ変換する。取得元・系列ID・単位・頻度・領域・状態・価格基準・取得時点を各観測に付与する。

| 期間 | 中核資料 | 収録対象 |
|---|---|---|
| 1086 | Bank of England Millennium of Macroeconomic Data | Domesday Book由来のベンチマーク推計。GDPの年次実績ではない |
| 1270–1870 | Broadberry et al. British Economic Growth 1270–1870 | GDP、人口、農業・工業・サービス生産、実質賃金等の研究推計 |
| 1750–1920 | Feinstein / Pollard, Studies in Capital Formation | 資本形成、資本ストック等 |
| 1855–1965 | Feinstein (1972) | 国民所得・支出・産出の歴史国民勘定 |
| 近現代 | ONS / Bank of England | GDP、GFCF、人口、産業別GVA、資本ストック等 |

Bank of England Millennium v3.1の年次・四半期・月次CSVを取得する。ONSから実質GDP（ABMI）、実質総固定資本形成（NPQT）、人口（UKPOP）、農林水産業GVA（KL8S）、製造業GVA（KL8V）、建設業GVA（KL9D）、総資本ストック（MLR2）を取得する。

## 実行

```bash
cd uk
python scripts/ingest_historical_data.py
python -m unittest discover -s tests -v
```

出力は `data/historical/` に保存される。原CSVと研究用Excelブックは `raw/`、正規化した長形式データは `observations_long.csv`、系列範囲・件数は `summary.json` に保存する。

Broadberry、Feinstein、資本形成資料は原ファイルを改変せず保存する。シート・列・単位・分類を照合する前に、自動推定で値をDSGE較正へ投入しない。原表の対応付けと単位変換を検証した後、産業別付加価値・労働投入・資本形成をモデル変数へ接続する。

## 領域・接続上の扱い

1086年はイングランドのDomesdayベンチマーク、1270–1699年はイングランド、1700–1800年はグレートブリテン、1801–1920年はグレートブリテン及びアイルランド連合王国、1921年は分割移行期、1922年以降は分割後の英国として初期ラベルを付ける。これは各出典の地理的定義を置き換えるものではなく、原注記の照合が必要である。

歴史推計とONS観測は `reconstructed` と `observed` を分離する。価格基準、季節調整、頻度、産業分類が異なる系列は単純結合しない。欠損をゼロ補完せず、内挿値を史料観測と称さない。Domesdayの1086年ベンチマークを毎年のGDP観測へ展開しない。

## 出典

- [Bank of England: A millennium of macroeconomic data](https://www.bankofengland.co.uk/statistics/research-datasets)
- [ESCoE: National Accounts historical datasets](https://www.escoe.ac.uk/research/historical-data/national-accounts-2/)
- [ESCoE: Capital and Productivity](https://www.escoe.ac.uk/research/historical-data/capital-and-productivity/)
- [ONS: UK Economic Accounts](https://www.ons.gov.uk/economy/nationalaccounts/uksectoraccounts/datasets/unitedkingdomeconomicaccountsmainaggregates/current)
- [ONS: Population estimates](https://www.ons.gov.uk/peoplepopulationandcommunity/populationestimates)
