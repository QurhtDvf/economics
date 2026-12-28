[Historical Data Explorer](historical-dashboard.html)

# 米国経済モデル
- [長期統計ダッシュボード（GDP・人口・資本）](data.html)

[English](README.en.md) | [モデル画面](index.html)

## 概要

1607年の植民地形成から現代までを対象とする歴史統計・マクロ経済・構造モデルの統合プロジェクトである。1607年は歴史対象期間の起点であり、1607年から年次GDPが観測されているという意味ではない。定量的な植民地所得推計は主として1650年以降であり、独立後の国民所得推計や近代国民経済計算とは統計概念が異なる。

## 植民地期データの実抽出状況

- `colonial_population_by_colony.csv`：Historical Statistics of the United StatesのSeries Z 1–19から植民地別の数値を転記。Vermont、Kentucky、Tennesseeは対象範囲外フラグを付け、MaineとPlymouthは原表の歴史的区分のまま保持。
- `colonial_population_by_region.csv`：上記の植民地別データから、build_data.pyでNew England、Middle Colonies、Upper South、Lower Southの4地域に再集計。1650〜1780年の10年刻み。元資料に存在しない値は空欄としゼロに置き換えない。`colonial_population_reconciliation.csv` で原表の合計と植民地別行の合計を照合し、1710年・1730年・1740年・1750年の5人・5人・6人・50人の残差に加え、1770年の3人の残差も消さずに保存する。
- `colonial_income_per_capita.csv`：Lindert–Williamson (2014) NBER WP 19861 Table 7から、1650〜1774年の地域別所得ベンチマークを抽出。現在ポンド建ての1人当たり名目所得であり、実質GDPではない。期間平均と後方外挿を含む。
- `colonial_welfare_ratio.csv`：Lindert–Williamson Table 7(B)から、現地価格で4人家族が購入できる最低限の生活必需品バスケット数を抽出。実質購買力の厚生指標でありGDP per capitaではない。
- `colonial_age_structure.csv`：New Yorkの1703、1723、1746、1749、1756、1771年の16歳未満人口比率と、1774年のNew England・Lower South・全植民地の要約値を抽出。New Yorkの値を地域平均として扱わない。
- `colonial_labor_income_1774.csv`：同論文Table 1から1774年の地域別自由労働力・総労働力・所得・人口を抽出。1774年以前は、人口・年齢構成・人口区分・職業構成の仮定を明示した低位・基準・高位シナリオとして再構成。実測値ではない。

- `colonial_labor_model_assumptions.csv`：1650年の人口区分・年齢構成・職業構成の初期仮定、1774年の基準値、参加率を明示したモデル入力。
- `colonial_labor_force_reconstruction.csv`：1650〜1770年の地域別労働力を低位・基準・高位で再構成。自由人口・奴隷化された人口・労働力・農業／手工業・製造業／商業・サービス別の推計を収録。観測値ではなく、信頼度の低いシナリオ推計である。
- `colonial_regional_panel.csv`：所得と人口が同一年・同一地域で一致する場合のみ、1人当たり所得×人口で名目個人所得の近似値を算出。これはGDPではなく、年次補間も行わない。

地域集計は本プロジェクトによる再集計であり、元資料の地理的範囲に合わせてVermont、Kentucky、Tennesseeを除外する。Maineは元表の注記に従い、Massachusettsに含まれる期間と独立行の期間を区別する。Plymouthは1691年のMassachusetts編入前まで別途加算する。先住民人口は元推計の対象外である。

## 植民地期の追加史料・実質GDP再構成

- `colonial_population_by_race.csv`：HSUS Series Z 1–19から植民地別のWhite-and-Negro合計とNegro行を照合し、1680・1720・1740・1750年の49セルを収録。White人口は合計からNegro人口を差し引いた導出値である。これらは人種区分であり、自由黒人と奴隷を分離しない。ほかの10年刻みは植民地別行と総計の照合が完了するまで未収録とする。`colonial_race_population_reconciliation.csv` でNegro総計との一致を確認する。
- `colonial_age_sex_observations.csv`：HSUS Series Z 24–132からNew York、Rhode Island、Vermontの実際に掲載された年齢・性別・人種別セルを転記。年齢区分は原表の「under 16」「children」「adults」「10 years and over」等を維持し、共通年齢区分へ無理に変換しない。
- `colonial_occupation_mix_1774.csv`：Lindert–Williamsonの1774年自由世帯主の職業構成を地域別に収録。農業経営者、専門職・商業・手工業、職業不詳だが資産あり、日雇い労働者・資産なしの4区分。全人口や総労働力の構成比ではない。
- `colonial_gdp_reconstruction.csv`：HSUS Cambridge Edition Chapter Eg, Tables Eg217–222の公表ベンチマークに基づく実質GDP再構成。1774年頃の実質GDP per capita約1,430ドル（2003年価格）を起点に、公表された年率0.6%の複利率で1650〜1770年へ遡及し、HSUS Series Z 1–19から復元した10年刻み人口を乗じる。これは史料に基づくベンチマーク遡及推計であり、各年の独立したGDP観測値ではない。植民地経済にも景気循環があったため、0.6%は長期トレンドであって各期間の成長率を表さない。
- `scripts/build_historical_evidence.py` がGDP系列を生成し、通常の `scripts/build_data.py` からも呼び出す。
- `colonial_source_coverage.csv`：人種別人口・年齢性別人口・自由／奴隷身分・職業資料の所在と収録範囲を整理。Black人口は自由黒人を含み得るため奴隷人口と同一視しない。
- `colonial_colony_legal_status_evidence.csv`：Maryland 1704・1755年の法的身分アンカーに加え、Connecticut 1774年の奴隷人口解釈値5,098人（HSUSの人種別Negro総数は5,101人で、3人差を別記）、Massachusetts 1754年は保存された119町の返答合計2,720人（16歳以上）を成人下限として採用する。Bowditchの2,570人は代替集計、3,623人は1654年の年齢構成を適用した総数推計である。1890年の史書が記す4,489人はこれらと矛盾し、Bowditchの1654年総数とも一致するため、別の史料競合として保存し、モデルには使わない。2,720人を1754年以降に適用するのは成人ストック非減少の仮定である。New EnglandのLindert–Williamson地域推計3,996人とは矛盾するため、地域合計への強制再調整をやめ、`colonial_legal_status_reconciliation.csv` に残差と不整合フラグを保存する。
- `colonial_archival_record_inventory.csv`：Virginia郡tithables、Massachusetts 1754年・Connecticut 1774年の人口調査、New York 1755年奴隷調査、Rhode Island 1774年人口調査、South CarolinaのHenry Laurens・John Cordes・Philip Porcher関連帳簿、New York港湾記録の所蔵範囲・利用可能性・制約を記録する。New YorkではKings Countyの6町で1755年に14歳超の奴隷312人という町別集計を追加したが、州全体の数値には外挿しない。New York State Libraryの1774年Black人口推計21,149人も人種別人口のウェイトとして追加したが、奴隷人口とは扱わない。
- `south_carolina_merchant_daybook_transactions.csv`：James PoyasのCharles Town商人日記（1760～1765年）から、Dinaによるコーヒー購入、無名の奴隷化された人物による鋸用やすり購入、奴隷化された少女2人向けの毛布・布地、Princeの売却、Primusの貸出契約を7件抽出した。価格不明の購入は空欄、£350・£50は通貨基準不明として保持し、すべてGDP投入ではなく検証専用とする。Henry Laurens・John Cordes・Philip Porcherの農園関連帳簿は所蔵情報を追加したが、全行の転写・数量化はまだ行っていない。

## 現在の実装範囲

- 近代：FRED公開CSVから実質GDP、CPI、失業率、政策金利、人口を取得する。
- 推計：実質GDPの対数トレンド、循環成分、条件付きシナリオを計算する透明なベースラインを実装。
- 理論：DSGE/HANK/OLG、内生的成長、金融摩擦を拡張可能な理論仕様として定義。完全なHANK-DSGEソルバーを実装済みとは扱わない。
- 時系列：FLAIR型のLevel/Shape分解を独立予測器として評価する設計とし、構造モデルと予測器を分離する。
- 検証：データの来歴・頻度・単位を保持し、テストとローリング予測評価の基盤を設ける。

## 起動

```bash
cd us
python -m pip install -r requirements.txt
python scripts/build_data.py
python -m unittest discover -s tests -v
```

`build_data.py` はまず植民地期の抽出済みベンチマークを完全一致年で結合し、その後FREDの公開CSVを更新する。FRED更新に失敗した場合は既存のFREDパネルを置き換えない。APIキーは通常不要だがネットワーク接続が必要である。

## データ分類

| 区分 | 対象 | 扱い |
|---|---|---|
| Historical estimate | 植民地別人口推計 | 10年刻み。地域集計値 |
| Published benchmark | 地域別所得・労働力 | 原資料の基準年・定義を保持 |
| Derived estimate | 一致年の所得×人口 | 名目個人所得の近似。GDPではない |
| Historical GDP backcast | 1774年GDP per capitaベンチマークと0.6%長期トレンド | 史料ベンチマークを再現した遡及推計。年次実測ではない |
| Official / published series | FRED配信系列 | 頻度・単位・季節調整を保持 |
| Scenario | 将来経路 | 仮定値。実績と別表示 |

1774年のLindert–Williamson推計では、13植民地の総労働力800,021人のうち自由労働力は538,812人、奴隷化された労働力は261,209人である。総人口2,376,399人のうち自由人口は1,959,577人、奴隷化された人口は416,822人である。地域別総労働力はNew England 188,230人、Middle Colonies 175,655人、South Atlantic 436,136人。先住民人口は含まれない。奴隷化された人口と労働力は自由人口・労働力と分けて保持する。

## 主要資料

- Lindert and Williamson, “American Colonial Incomes, 1650–1774,” [NBER Working Paper 19861](https://www.nber.org/papers/w19861).
- [Historical Statistics of the United States: Colonial and Pre-Federal Statistics, Series Z 1–19](https://fraser.stlouisfed.org/files/docs/publications/histstatus/pages/1995-1999/61075_1995-1999.pdf).
- [Global Price and Income History Group: American incomes ca. 1650–1870](https://gpih.ucdavis.edu/tables.htm).
- [FRED](https://fred.stlouisfed.org/).

## 制約と次の作業

植民地人口は10年刻みの歴史的推計であり、年次観測ではない。所得は研究上の期間ベンチマークであり、地域によって対象年や推計方法が異なる。1774年の労働力は詳細な社会表に基づくが、1650〜1770年の地域別労働力を同じ精度で直接観測できるわけではない。次段階ではCambridge HSUS Table Eg1–59の植民地別White / Black / Totalを原表画像から転記し、Series Z 1–19の総人口との照合表を作る。続いてHSUS Series Z 24–132の各植民地国勢調査から年齢・性別・人種・奴隷／自由身分のセルを取得する。これらは調査年が不揃いであるため、観測年の間を補間した値はモデル推計として分離する。職業構成は税簿・遺産目録・賃金記録・農業記録を地域別に収集し、1774年の社会表と接続する。GDPは今回、植民地期の公表トレンドに基づくベンチマーク遡及推計を追加した。次は独立後の歴史的国民所得系列との接続、価格基準・地理範囲・GDP/GNI概念のブリッジ、1790年以降の国勢調査・国民所得系列への接続を行う。

## 1650〜1770年の労働力モデル

`scripts/colonial_labor_model.py` が人口系列と明示的な仮定表から、10年刻み・4地域・3シナリオの労働力を生成する。年齢構成と自由／奴隷人口の比率を使って人口を分解し、1774年の身分別労働力／人口比を基準に年齢構成で調整する。職業別人数は農業、手工業・製造業、商業・サービスへ仮定シェアで配分する。

この段階での1650年の身分別人口比率、65歳以上比率、職業別比率は観測値ではない。1774年の南部労働力データはSouth Atlantic一括であるため、Upper SouthとLower Southに同一参加率を適用する。低位・高位は統計的信頼区間ではなく感度シナリオである。出力はすべて `scenario_model_estimate`、信頼度 `low` としており、確定した歴史的労働力やGDP投入量として扱わない。モデル式と制約は `docs/model-ja.md` を参照。


## Virginia郡別tithablesの転写データ

公開転写から確認できるWashingtonの1760年・1769年・1770年の教区／農園別tithablesと、NPS刊行資料のRiver Farm年次標本を `data/virginia_tithable_observations.csv` に収録した。これらは郡全体の完全な税簿ではなく、雇用労働者と奴隷化された人々が混在する標本であるため、全件を `validation_only` とし、Virginia全体の人口・奴隷人口・労働力の較正には直接使用しない。検証スクリプトは `scripts/build_virginia_tithables.py`。郡別の完全な税簿の転写と捕捉率推定は未完了である。


## Virginia・South Carolina・New Yorkの史料データ化とGDP接続

- `virginia_county_tithable_register.csv`：Virginia郡別tithablesの所蔵範囲。Norfolk、Westmoreland、Prince Edward、Chesterfield、Orange、Lunenburg等。所蔵目録であり、未転写の郡別数量を示すものではない。
- `south_carolina_plantation_ledger_entries.csv`：John Cordes Estate Book（1764年）とWeston Family Papers（1764～1769年）のページ単位転写用スキーマ。原簿の数量・金額は取得できたものだけを入力し、空欄を推計値で埋めない。
- `new_york_naval_office_entries.csv`：New York Naval Office Shipping Lists（1713～1765年）の船舶・貨物・奴隷化された人々・年季奉公人の転写用スキーマ。
- `colonial_archival_gdp_value_added_bridge.csv`：農園会計から生産物・サービス産出額－中間投入を計算する粗付加価値ブリッジ。資産評価、奴隷化された人々の評価・移転、輸入貨物、再輸出はGDPに加算しない。
- `scripts/build_archival_microdata.py`：転写スキーマを検証し、利用可能な農園会計行から粗付加価値を生成する。現在の所蔵目録だけでは個別原簿の数値が得られないため、空テンプレートは空のまま維持する。

今回、Virginiaの郡別所蔵範囲、South CarolinaのCordes／Weston会計資料、New Yorkの港湾記録の収録項目と残存期間を明確化した。ただし、郡税簿・農園会計・船舶返却簿のページ単位の数量転写は未完了であり、GDPへの植民地別再較正も未実施である。所蔵目録を数値データとして誤用しない。

## New York奴隷貿易フローの年次データ

- `colonial_new_york_slave_trade_flows.csv`：HSUS Series Z 150–154の公表集計表から転記したNew York港の年次輸入・輸出フロー。船舶別原簿の直接転写ではない。掲載年のみを保持し、欠落年は補間しない。
- `colonial_archival_page_access_status.csv`：Virginia郡税簿、Cordes／Weston農園帳簿、New York Naval Office原簿の具体的な所在・オンライン画像の有無・取得すべき次の手順。
- `colonial_annual_population_by_colony.csv`：New Yorkについて輸入・輸出フロー列を追加。港湾到着数を奴隷人口ストックへ加算せず、人口・GDPへの直接加算も行わない。

今回の数値更新はNew Yorkの公表年次集計フローに限定される。Virginiaの原簿画像、South CarolinaのWPAタイプスクリプト／帳簿ページ、New Yorkの船舶別Naval Officeマニフェストは公開ウェブ上で閲覧できず、数量転写は未完了である。

### GDP推計の改訂
GDPの主系列は人口×一人当たりGDP方式ではなく、農業・工芸製造・交易サービスの部門別付加価値を積み上げる方式へ変更した。詳細は `data/colonial_sectoral_gdp_model.csv`、較正仮定は `data/colonial_sectoral_gdp_assumptions.csv`、計算コードは `scripts/colonial_sectoral_gdp.py` を参照。人口・法的身分・tithables・奴隷貿易フロー等の既存データは労働投入・検証・交易活動の補助系列として保持する。

- `colonial_colony_sector_assumptions.csv`：13植民地別の部門労働配分、1774年付加価値構成、生産性成長率、中間投入率の較正仮定。一次史料からの実測構成ではない。
- `colonial_13_colony_sectoral_accounts.csv`：13植民地×年×シナリオの農業・製造業・交易・その他サービス別の労働投入、総産出、中間投入、付加価値。1774年の地域別生産性水準はLindert–Williamson Table 1の地域別総所得／人口比で相対較正し、全国の絶対水準は1人当たり1,430ドル（2003年価格）という明示的な正規化仮定で固定する。したがって地域間の所得差は史料ベンチマークを反映するが、全国絶対水準は直接観測値ではない。未成立・未分離・個別配分未確認の植民地年は空欄。
- `colonial_13_colony_national_gdp.csv`：上記植民地別勘定を合計した1650～1774年の年次GDPシナリオ。初期年は推計対象植民地数を併記し、未配分の前身植民地を含まない。
- `revolutionary_era_income_scenarios.csv`：1774年=100とする実質1人当たり所得指数の1774～1790年シナリオ。Lindert–Williamson NBER WP 17211が既存の1790年代成長系列との条件付き組み合わせから導いた1790年指数61～72を低位・基準・高位の終点とし、年次値は幾何補間する。年次実測GDPではなく、1650～1774年の2003年価格GDP水準や1790年以降の名目GDPとも直接接続しない。
- `revolutionary_era_source_benchmarks.csv`：HSUS Chapter Egが記す1774～1781年の総GDP約15%減（年率約-2.2%）と、Lindert–Williamsonが条件付きで推計した1774～1790年の実質1人当たり所得28～39%減を、対象指標の異なる独立ベンチマークとして保持する。両者を同じ系列として混合しない。
- `colonial_sectoral_gdp_model.csv`：地域別の3部門較正系列。13植民地別勘定とは別の比較・較正系列であり、主系列として混同しない。
- `colonial_commodity_export_observations.csv`：HSUS米輸出、South Carolina・Georgia藍輸出、Virginiaタバコ輸出の掲載年数量。農業生産の検証用であり、輸出量をGDPに直接加算しない。
- `colonial_regional_trade_benchmarks.csv`：HSUS Series Z 286–290から1768～1772年の地域別輸出入・海運収入・その他無形収入を抽出。名目千ポンドの地域別検証系列であり、植民地別に按分せずGDPへ直接加算しない。

現行モデルの総産出は、部門別付加価値と仮定中間投入率から逆算した値であり、全植民地の実際の産出数量・価格を直接集計したものではない。商品輸出量と地域別交易収入は検証系列として別管理し、価格・再輸出・在庫・中間投入を照合できた部分から順次置き換える。