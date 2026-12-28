# Japan Economic Model

[日本語](README.md) | [English](README.en.md)

## 実行画面
- [日本語版](index.html)
- [English version](en/index.html)
- [長期GDP・成長会計モデル（日本語）](long-run/index.html)
- [Long-run GDP and growth-accounting model (English)](en/long-run/index.html)

## モデル構成
- **四半期景気循環モデル**：四半期GDPの成長率、トレンド、GDPギャップ、条件付き予測。
- **歴史GDP再構成**：Saito and Settsu (2024) の17ベンチマークから1721～2025年の年次系列を作成。ベンチマーク間は対数線形補間であり、補間値は年次実績ではない。2011～2025年は世界銀行の実質GDP成長率で接続した値。
- **歴史的成長会計**：Fukao, Makino and Settsu (2019) Appendix Table 2から1937～1970年のGDP・労働・資本・土地・TFPを取り込み、寄与度と残差を再計算。
- **条件付き予測**：2026年を基準年として人口・労働・資本・TFPの仮定からGDP指数を予測。

## データと推計結果
主要データは `data/historical/gdp_per_capita_benchmarks.csv`、`factor_panel_1937_1970.csv`、人口系列 `population_benchmarks.csv` に格納する。推計結果は `data/estimated/` に出力する。単位・出典・系列断絶は `data/historical/README.md` と設計書に記載する。

## 実行方法
```bash
cd japan
python -m pip install -r requirements.txt
python scripts/validate_historical_data.py
python -m unittest discover -s tests -p "test_*.py"
python scripts/build_long_run.py
```

GitHub Actionsはpush/PR/月次/手動実行で検証、テスト、再推計を行う。現在の自動処理はリポジトリに格納されたデータの再計算であり、LTES/JIP/SNA原データの完全自動取得ではない。

## 未完了の統計作業
1874～1940年のAppendix Table 1の全行・全列転記、1971年以降のJIP・SNAとの価格基準・領域・定義のブリッジ、現代四半期GDPとの接続は未完了である。未取得期間を実績値として補完したことにはしない。
