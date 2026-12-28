[Historical Data Explorer](historical-dashboard.html)

# 英国長期経済モデル
- [長期統計ダッシュボード（GDP・人口・資本）](data.html)

[モデル画面](https://qurhtdvf.github.io/economics/uk/) | [English](README.en.md)

英国経済を人口・労働・資本・生産性・エネルギー・財政・金融・対外部門の相互作用として分析する、実行可能な年次動学モデルである。

## 実装内容
- 家計・企業・政府・金融政策・対外部門を接続した決定論的非線形RBC/DSGE型遷移経路コア
- ONS実績GDP・GFCF・純資本ストック・固定資本減耗を用いた歴史較正
- 基準年の実績投資率を再現し、その後は減耗補填と目標資本産出比への調整によって投資を内生化
- 人口高齢化、生産性、財政、貿易、エネルギー転換のシナリオ計算
- 1086年以降の歴史研究資料、ONS、Bank of England系列を保持する史料復元・データ取込パイプライン
- Level/Shape分解とRidge正則化トレンドを組み合わせた独立した時系列予測実験器

## 実行と再現

Python 3.10以上。コアは標準ライブラリのみ。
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
歴史データ取込には `requirements.txt` の追加依存関係が必要である。取得仕様と史料の扱いは [歴史データ仕様](docs/historical-data-ja.md) を参照。

## 資本蓄積と投資

歴史較正はONSのABMI（実質GDP）、NPQT（総固定資本形成）、MLR3（純資本ストック）、CIHA（固定資本減耗）を共通年で照合する。投資率はGFCF/GDP、資本産出比は純資本ストック/GDP、減耗率は固定資本減耗/純資本ストックである。基準年のモデル投資は実績GFCF/GDPを再現する。

基準年以降は `K(t+1)=(1-delta)K(t)+I(t)` に従い、投資を `I(t)=delta*K(t)+lambda*(kbar*Y(t)-K(t))+investment_shock*Y(t)` とする。減耗補填と資本ストック調整を分離し、一定投資率を機械的に延長しない。lambda（投資調整速度）は現段階では明示的な仮定であり、推計値ではない。

## モデルの範囲と限界

生産関数は `Y=A*K^alpha*L^(1-alpha-nu)*(E*eta)^nu`。財市場は `Y=C+I+G+NX` で閉じ、政府債務・税収・利払いとTaylor型金利ルールを接続する。家計労働供給は簡約的な賃金弾力性で表す。現段階は決定論的遷移経路モデルであり、確率的合理的期待均衡の完全解法、家計Euler方程式の完全解法、Bayesian推定を実装済みとは称さない。産業別付加価値は固定ウェイト配分であり、内生的産業転換やOLG/HANKは今後の拡張である。

1086年はドゥームズデイ・ブックの史料ベンチマークであり、年次GDP観測値ではない。1270–1699年はイングランド、1707–1800年はグレートブリテン、1801–1920年はグレートブリテン及びアイルランド連合王国、1922年以降はアイルランド自由国成立後の英国として扱う。領域・価格基準・分類の異なる系列を無条件に接続しない。データ状態は `observed`、`reconstructed`、`calibrated`、`scenario` に区別し、欠損値をゼロとして扱わない。

## 出典
- [ONS National Accounts](https://www.ons.gov.uk/economy/nationalaccounts)
- [Bank of England research datasets](https://www.bankofengland.co.uk/statistics/research-datasets)
- [Broadberry et al., British Economic Growth 1270–1870](https://www.cambridge.org/core/books/british-economic-growth-12701870/)
- [Maddison Project Database](https://www.rug.nl/ggdc/historicaldevelopment/maddison/)
- [Domesday Book](https://opendomesday.org/)
- [Mellon-Inc/FLAIR](https://github.com/Mellon-Inc/FLAIR)
