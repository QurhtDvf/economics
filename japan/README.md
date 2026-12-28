# Japan Economic Model

[日本語](README.md) | [English](README.en.md)

日本のマクロ経済モデルを、現代の四半期GDP循環モデルから歴史的な供給側長期モデルへ拡張する。

## 実行画面
- [日本語版](index.html)
- [English version](en/index.html)

## モデル構成
- **四半期景気循環モデル**：内閣府四半期GDPから実質GDP、潜在トレンド、GDPギャップ、条件付き予測を推計する。
- **長期歴史モデル**：人口は1721年からの歴史推計を収録。GDP・労働・資本・TFPは1874年以降の歴史統計を対象とするが、各変数の年次カバレッジと定義断絶を保持する。
- **供給側成長会計**：生産関数、資本蓄積、労働投入を接続する。詳細は[日本語設計書](docs/long-run-model-ja.md)と[英語設計書](docs/long-run-model-en.md)。

## 歴史データと証拠区分
人口ベンチマークは `data/historical/population_benchmarks.csv`、年次要素投入パネルは `data/historical/annual_factor_panel.csv` に置く。空欄は欠測でありゼロではない。出典と対象期間は `data/historical/README.md` と `config/historical_sources.json` に記録する。

人口は江戸期まで遡る。GDP・要素投入の歴史推計は一橋大学LTESおよび公表済み成長会計研究を基礎に1874年以降を対象とする。すべての変数が全期間で観測されるわけではない。価格基準、地域範囲、要素定義、SNA改定を明示的に接続する。

## 実行方法
```bash
cd japan
python -m pip install -r requirements.txt
python scripts/validate_historical_data.py
python scripts/run_long_run.py 10
```
推計結果は `data/estimated/long_run_model.json` に出力する。完全な要素投入データが2年分未満の場合は、GDP系列を捏造せず不足状態を返す。

## 自動化の現状
GitHub Actionsは、パネルの変更時、PR時、毎月の定期実行、手動実行でデータ検証と再推定を行い、結果をArtifactとして保存する。

**重要：** LTES/JIPワークブックと歴史SNAビンテージの完全自動取得・調和処理はまだ有効化していない。各ファイルの構造と統計定義を検証してから安全なアダプターを実装する。現在の定期処理は検証済みパネルから再推定するものであり、全ソースの自動更新を意味しない。
