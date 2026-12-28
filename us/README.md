# 米国経済モデル

[English](README.en.md) | [モデル画面](index.html)

## 概要

1607年の植民地形成から現代までを対象とする、歴史統計・マクロ経済・構造モデルの統合プロジェクトである。1607年は歴史的な対象期間の起点であり、1607年から年次GDPが観測されているという意味ではない。植民地期の定量的な所得推計は主として1650年以降、独立後の国民所得推計は1790年以降、近代的な国民経済計算は20世紀以降でデータの性質が異なる。

## 現在の実装範囲

- 植民地期：Lindert–Williamsonの1650–1774年研究に基づくChesapeake（1675年まで遡及）・New England（1650年まで遡及）の原Excel、1774年・1800年の社会表を取得し、未加工ファイルとして保存する。Historical Statistics of the United Statesの植民地統計も出典レジストリに登録。年次観測値が存在しない期間を補間済みの実績値として表示しない。
- 近代：FRED公開CSVから実質GDP、CPI、失業率、政策金利、人口を取得するデータ更新スクリプトを用意。
- 推計：実質GDPの対数トレンド、循環成分、条件付きシナリオを計算する透明なベースラインを実装。
- 理論：DSGE/HANK/OLG、内生的成長、金融摩擦を拡張可能な理論仕様として定義。現段階で完全なHANK-DSGEを実装済みとは扱わない。
- 時系列：FLAIRのFactored Level And Interleaved Ridgeの考え方を独立予測器として評価できるよう、構造モデルと予測器を分離する。FLAIR公式実装の複製・同梱は行わない。
- 検証：データの来歴・頻度・単位を保持し、テストとローリング予測評価の基盤を設ける。

## 起動

GitHub Pagesでは [日本語モデル画面](https://qurhtdvf.github.io/economics/us/) を開く。英語版は [/us/en/](https://qurhtdvf.github.io/economics/us/en/)。

ローカルでデータを更新する場合：

```bash
python -m pip install -r requirements.txt
python scripts/build_data.py
python -m unittest discover -s tests -v
```

FREDの公開グラフCSVとGPIHの公開研究ワークブックを取得する。通常の取得にAPIキーは不要である。ネットワーク接続が必要。植民地期のExcel原資料は `data/raw/colonial/` に保存し、原表の構造を確認せず自動的に年次GDPへ変換しない。取得不能時に古いデータを最新実績として偽装せず、更新日時と欠損を明示する。

## データの階層

| 区分 | 対象 | 扱い |
|---|---|---|
| Historical benchmark | 植民地期の研究推計 | 原資料の対象年・定義を保持 |
| Official / published series | FRED配信系列 | 頻度・単位・季節調整を保持 |
| Derived estimate | トレンド、GDPギャップ等 | 算出式と入力系列を記録 |
| Scenario | 将来経路 | 仮定値。実績と別表示 |

植民地期の1774年人口2,376,399人、1人当たりGDP約1,430ドル（2003年価格）はHistorical Statistics of the United States掲載値である。Lindert–Williamsonの所得推計は別の概念・価格基準を持つため、GDP系列と無条件に同一視しない。ネイティブアメリカン人口が一部の植民地期推計から除外される点にも注意する。

## 理論体系と拡張計画

1. 最小DSGE：家計Euler方程式、企業の労働・資本需要、価格設定、金融政策、政府予算制約、市場清算。
2. HANK：流動性制約・異質な所得リスク・資産分布を導入し、分布の遷移を解く。
3. OLG：世代別の消費・貯蓄、人口構成、政府債務・年金を統合。
4. 成長・金融：R&D、人的資本、創造的破壊、信用スプレッド、金融仲介を内生化。
5. 開放経済・歴史的構造変化：貿易、移民、奴隷制度、土地開拓、戦争、制度変更を時代別に扱う。

理論方程式とデータの対応、識別可能性、数値解法、推定・校正、均衡条件の検証を満たした機能だけを「実装済み」とする。

## 主要資料

- Lindert, Peter H. and Jeffrey G. Williamson, “American Colonial Incomes, 1650–1774,” [NBER Working Paper 19861](https://www.nber.org/papers/w19861).
- [Historical Statistics of the United States: Colonial Statistics](https://hsus.cambridge.org/HSUSWeb/toc/showEssayPathIdEg.ESS.01.html).
- Lindert and Williamson, “American Incomes before and after the Revolution,” [NBER Working Paper 17211](https://www.nber.org/papers/w17211).
- [Global Price and Income History Group: American incomes ca. 1650–1870](https://gpih.ucdavis.edu/tables.htm).
- [FRED](https://fred.stlouisfed.org/).

## 制約

植民地期は統計的な観測密度が低く、GDP・物価・人口の年次系列が同じ精度で存在するわけではない。史料からの復元値、研究者による推計、後年の公式統計、モデルによる補間を区別する。1774年から1790年、1790年から近代SNAへの接続も、定義・価格基準・地理的範囲を検証してから行う。
