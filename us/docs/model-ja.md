# 植民地期データと推計方法

## 1. 人口

入力データ `data/colonial_population_by_region.csv` は *Historical Statistics of the United States: Colonial and Pre-Federal Statistics* Series Z 1–19の植民地別人口推計を転記し、4地域へ再集計したものである。対象年は1650年から1780年までの10年刻み。New EnglandはNew Hampshire、Massachusetts、Rhode Island、Connecticutを中心に、MaineとPlymouthを原表の注記に従って加減する。Middle ColoniesはNew York、New Jersey、Pennsylvania、Delaware。Upper SouthはMarylandとVirginia。Lower SouthはNorth Carolina、South Carolina、Georgiaである。

原表の空欄は欠測として保持する。植民地が未成立または推計値が掲載されていない地域をゼロ人口とみなさない。Vermont、Kentucky、Tennesseeは13植民地の集計対象から除外する。先住民人口は基礎統計に含まれない。

## 2. 所得

`data/colonial_income_per_capita.csv` はLindert and Williamson (2014) NBER Working Paper 19861 Table 7から転記した。値は現在ポンド sterlingで表した1人当たり名目所得であり、GDP per capitaではない。1650、1675、1700、1725、1750、1770、1774などの研究ベンチマークであり、年次時系列ではない。

同表の注記に従い、Lower Southのc1725値は実際には1720年、c1750値は1740年の推計である。c1700のMiddle Colonies、Lower South、13植民地全体は後方外挿を含む。これらを同品質の観測値として扱わない。

## 3. 労働力と1774年社会表

`data/colonial_labor_income_1774.csv` は同論文Table 1から抽出した。1774年の総労働力は800,021人、自由労働力は538,812人、奴隷化された労働力は261,209人。自由人口は1,959,577人、奴隷化された人口は416,822人。New Englandは総労働力188,230人、Middle Coloniesは175,655人、South Atlanticは436,136人である。South AtlanticはUpper SouthとLower Southをまとめた原表の区分である。

奴隷化された労働力・人口は総数と自由人口・労働力の差として分離する。奴隷のretained earningsも独立した所得項目として保存する。原資料は先住民人口を除外する。労働年の換算にはフルタイム313日仮定とパートタイム仮定があり、両者の所得額を区別する。

## 4. 地域所得パネルの導出

`scripts/build_data.py` は人口と1人当たり所得が同じ年・同じ地域で一致する場合のみ、

[
I_{r,t}=y_{r,t}^{pc}\times P_{r,t}
]

を計算する。ここで (I) は名目個人所得の近似、(y^{pc}) は名目1人当たり所得、(P) は人口である。単位は百万ポンドに変換する。この値はGDPではなく、所得概念と人口カバレッジの制約を持つ派生推計である。年次補間や異なる年の人口との接続は行わない。

## 5. 次段階の労働力再構成

1650〜1770年の労働力は、1774年の比率をそのまま過去へ適用して観測値のように表示しない。人口を年齢・性別・自由／奴隷身分へ分解できる史料、職業別構成、移民、就業・従属比率を追加収集し、シナリオ別の労働供給推計として別区分で作成する。推計値には使用した比率・仮定・不確実性を保存する。

## 6. 出典

- Lindert and Williamson, “American Colonial Incomes, 1650–1774,” NBER WP 19861, Tables 1 and 7.
- *Historical Statistics of the United States: Colonial and Pre-Federal Statistics*, Series Z 1–19.
