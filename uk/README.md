# 英国長期経済モデル

[モデル画面](https://qurhtdvf.github.io/economics/uk/) | [English](README.en.md)

英国経済を人口・労働・資本・生産性・エネルギー・財政・金融・対外部門の相互作用として分析する、実行可能な年次動学的一般均衡モデルである。

## 実装内容
- 家計・企業・政府・金融政策・対外部門を接続した決定論的DSGE/RBC遷移経路コア
- 人口高齢化、生産性、財政、貿易、エネルギー転換のシナリオ計算
- モデル計算値をJSONへ出力するPython実行系と、結果を読む日英Web画面
- 観測・史料復元・較正・シナリオを分離する歴史データスキーマと出典台帳
- Level/Shape分解とRidgeを使うFLAIR着想の独立予測実験器

## 歴史データの実取込

Bank of England Millennium v3.1、Broadberry・Feinsteinの歴史研究資料、ONSのGDP・人口・投資・産業別GVA・資本ストック系列を取り込むパイプラインを追加した。取得手順と制約は [歴史データ仕様](docs/historical-data-ja.md) を参照。

```bash
cd uk
python scripts/ingest_historical_data.py
python scripts/extract_research_workbooks.py
python scripts/build_reconstructed_series.py
python scripts/calibrate_historical_model.py
python scripts/build_historical_model_panel.py
python scripts/run_model.py --scenario baseline --years 40 --calibration historical
python -m unittest discover -s tests -v
```

## 実行
Python 3.10以上。コアは標準ライブラリのみ。
```bash
cd uk
python scripts/run_model.py --scenario baseline --years 40
python -m unittest discover -s tests -v
```
結果は `data/derived/` に保存する。

## モデルと限界
生産は \(Y_t=A_tK_t^\alpha L_t^{1-\alpha-\nu}(E_t\eta_t)^\nu\)、資本は \(K_{t+1}=(1-\delta)K_t+I_t\)、財市場は \(Y_t=C_t+I_t+G_t+NX_t\)。政府債務・税収・利払いとTaylor型金利ルールを接続する。初期版は決定論的な非線形遷移経路コアであり、確率的合理的期待均衡の完全解法やBayesian推定を実装済みとは称さない。家計Euler方程式の完全解法、内生的産業転換、OLG/HANKは拡張対象である。

FLAIR連携コードは公式FLAIRの移植ではなく、Level/ShapeとRidgeを用いる独立実験器である。公式実装との数値一致を主張しない。

## 歴史系列の領域区分
1086年はイングランドのDomesday史料ベンチマークでGDP年次値ではない。1270–1699年はイングランド、1707–1800年はグレートブリテン、1801–1920年はグレートブリテン及びアイルランド連合王国、1920年の二重定義を保持し、1922年以降はアイルランド自由国成立による領域断絶を明示する。近現代はONS等の国民経済計算を用いる。領域・価格基準・分類の異なる系列を無条件に接続しない。

データ状態は `observed`（観測）、`reconstructed`（史料復元）、`calibrated`（モデル較正）、`scenario`（仮定）に区別する。空欄は欠損でありゼロではない。初期較正値を歴史実績と誤認しない。

## 出典
- [ONS National Accounts](https://www.ons.gov.uk/economy/nationalaccounts)
- [Bank of England research datasets](https://www.bankofengland.co.uk/statistics/research-datasets)
- [Broadberry et al., British Economic Growth 1270–1870](https://www.cambridge.org/core/books/british-economic-growth-12701870/)
- [Maddison Project Database](https://www.rug.nl/ggdc/historicaldevelopment/maddison/)
- [Domesday Book](https://opendomesday.org/)
- [Mellon-Inc/FLAIR](https://github.com/Mellon-Inc/FLAIR)
