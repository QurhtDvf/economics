# 植民地期データと推計方法

## 1. 人口

入力データ `data/colonial_population_by_colony.csv` は *Historical Statistics of the United States: Colonial and Pre-Federal Statistics* Series Z 1–19の植民地別数値を転記したものである。`scripts/build_data.py` がこれを `data/colonial_population_by_region.csv` の4地域へ再集計する。対象年は1650年から1780年までの10年刻み。New EnglandはNew Hampshire、Massachusetts、Rhode Island、Connecticutを中心に、MaineとPlymouthを原表の注記に従って加減する。Middle ColoniesはNew York、New Jersey、Pennsylvania、Delaware。Upper SouthはMarylandとVirginia。Lower SouthはNorth Carolina、South Carolina、Georgiaである。

原表の空欄は欠測として保持する。植民地が未成立または推計値が掲載されていない地域をゼロ人口とみなさない。Vermont、Kentucky、Tennesseeは13植民地の集計対象から除外する。先住民人口は基礎統計に含まれない。原表の合計と植民地別行の合計の差は `data/colonial_population_reconciliation.csv` に記録し、1710年・1730年・1740年・1750年の小さな残差（5人・5人・6人・50人）は恣意的に配分せず保持する。

## 2. 所得

`data/colonial_income_per_capita.csv` はLindert and Williamson (2014) NBER Working Paper 19861 Table 7から転記した。値は現在ポンド sterlingで表した1人当たり名目所得であり、GDP per capitaではない。1650、1675、1700、1725、1750、1770、1774などの研究ベンチマークであり、年次時系列ではない。

同表の注記に従い、Lower Southのc1725値は実際には1720年、c1750値は1740年の推計である。c1700のMiddle Colonies、Lower South、13植民地全体は後方外挿を含む。これらを同品質の観測値として扱わない。

## 3. 労働力と1774年社会表

`data/colonial_labor_income_1774.csv` は同論文Table 1から抽出した。1774年の総労働力は800,021人、自由労働力は538,812人、奴隷化された労働力は261,209人。自由人口は1,959,577人、奴隷化された人口は416,822人。New Englandは総労働力188,230人、Middle Coloniesは175,655人、South Atlanticは436,136人である。South AtlanticはUpper SouthとLower Southをまとめた原表の区分である。

奴隷化された労働力・人口は総数と自由人口・労働力の差として分離する。奴隷のretained earningsも独立した所得項目として保存する。原資料は先住民人口を除外する。労働年の換算にはフルタイム313日仮定とパートタイム仮定があり、両者の所得額を区別する。

## 4. 年齢構成と労働力の識別

`data/colonial_age_structure.csv` には16歳未満人口比率を収録した。New York植民地の1703、1723、1746、1749、1756、1771年のベンチマークに加え、1774年のNew England（46%）、Lower South（52%）、13植民地全体（50%）の要約値を含む。New Yorkの数値は植民地単位の資料でありMiddle Colonies全体の平均ではない。これらは従属人口比率が高かったことを示すが、1650〜1770年の地域別労働力系列を直接確定するものではない。

1774年の労働力推計では、Thomas Weissによる1800年の地域・性別・人種・自由／奴隷身分・年齢別労働参加率を、1774年の人口構成に適用している。1774年以前の年齢構成はほとんど記録されていない。したがって、それ以前の労働力は人口構成に関する仮定と不確実性幅を明示して再構成する必要がある。1774年の労働参加率を一定として遡及適用する方法は感度シナリオに限り、歴史的観測値として扱わない。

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


## 7. 1650〜1770年の労働力再構成モデル

今回追加した `scripts/colonial_labor_model.py` は、植民地別人口を4地域に集計した10年刻みの人口系列を入力し、低位・基準・高位の3シナリオで自由人口、奴隷化された人口、労働力、職業別労働力を推計する。出力は `data/colonial_labor_force_reconstruction.csv` である。

計算は、地域人口 (P_{r,t})、16歳未満比率 (u_{r,t})、65歳以上比率 (e_{r,t})、奴隷化された人口比率 (s_{r,t})、身分別労働参加率 (a^F_r,a^S_r) を用いる。自由人口と奴隷化された人口は (P^F=P(1-s))、(P^S=Ps)。労働可能年齢人口比率は (w=1-u-e) とし、1774年基準の年齢構成に対する相対比 (w/w_{1774}) で参加率を調整する。したがって、身分別労働力は (L^F=P^F a^F(w/w_{1774}))、(L^S=P^S a^S(w/w_{1774}))、総労働力は (L=L^F+L^S) である。

職業別には農業、手工業・製造業、商業・サービスの3区分を置き、地域・年ごとの仮定シェアを総労働力へ配分する。これは職業別史料から直接集計した観測ではない。職業構成の時間変化を扱うための初期構造仮定であり、後続作業で植民地別税簿、職業名簿、港湾・商業記録などの数量史料に置き換える必要がある。

`colonial_labor_model_assumptions.csv` に年齢構成、奴隷化された人口比率、労働参加率、職業構成の入力値を明示した。New Yorkの年齢構成は植民地単位の観測であり、Middle Colonies全体の観測値としては扱わない。1774年のSouth Atlantic労働参加率はUpper SouthとLower Southに分割されていないため、両地域へ同じ率を適用している。1650年の身分別人口比率、65歳以上比率、職業別比率は直接観測ではなく、明示的な初期仮定である。

低位・高位シナリオは、年齢構成、奴隷化された人口比率、身分別参加率に対する感度を示す。これは統計的な信頼区間ではない。出力の `data_class` は `scenario_model_estimate`、信頼度は `low` としている。特に南部の身分別人口比率の過去への遡及と、職業構成は不確実性が大きい。したがって、この系列を歴史的実測値や確定的なGDP投入労働量として扱ってはならない。

この段階のモデルは、史料の空白を可視化しながら、人口構成から労働供給を計算する再現可能な枠組みを整えたものである。次の改善では、地域別・植民地別の白人人口／黒人人口推計、奴隷人口の内訳、性別・年齢別構成、tithables（課税対象労働者）や職業記録を取り込み、今回の事前仮定を史料ベースの推計へ置き換える。


## 5. 人種別人口の史料入力

`data/colonial_population_by_race.csv` はHSUS 1975 Series Z 1–19の「White and Negro」合計と植民地別Negro人口行を照合し、1680・1720・1740・1750年について49セルを収録した。White人口は合計からNegro人口を差し引いた導出値である。原資料のNegro区分は人種分類であって法的身分分類ではなく、自由黒人と奴隷を区別しない。4年次では植民地別Negro行の合計が公表総計と一致する。その他の年次は植民地別行の照合が完了するまでモデル入力に加えない。

## 6. 年齢・性別・職業の史料入力

`data/colonial_age_sex_observations.csv` はHSUS Series Z 24–132のNew York、Rhode Island、Vermontの年齢・性別・人種別セルを転記したものである。調査年・年齢区分・対象範囲は原表のまま保持する。「children」と「under 16」など異なる定義を同一視しない。自由／奴隷身分を明示しない人種別集計を、奴隷人口の直接観測と解釈してはならない。

`data/colonial_occupation_mix_1774.csv` はLindert–Williamsonが示す1774年の自由世帯主の職業構成である。New England、Middle Colonies、Southern Coloniesの4区分シェアを保持する。これは世帯主ベースの構成比であり、労働力全体の構成比ではない。職業構成の詳細分類には専門職、都市／地方商業、製造業手工業、建築職、農業経営、男女別日雇い労働などがある。未記録労働者・世帯主以外の労働者は別途モデル化する。

## 7. 植民地期GDPベンチマークと遡及推計

`data/colonial_gdp_reconstruction.csv` はHSUS Cambridge Edition Chapter Eg, Tables Eg217–222の記述に基づく。本文は13植民地の1774年頃の実質GDP per capitaを2003年ドルで約1,430ドルとし、年平均複利率0.6%で過去へ投影したと明記する。本実装はこの公表方法を再現し、各10年人口ベンチマークに1人当たりGDPの遡及値を乗じて総GDPを得る。

[
y^{pc}_{t}=1430(1.006)^{t-1774}, qquad GDP_t=y^{pc}_t P_t
]

これは独立したGDP観測値ではなく、出典が明記するトレンド仮定を再現した歴史的バックキャストである。出典は1668〜1789年に短期の景気循環が存在したことも記しているため、0.6%を各10年間の実際の成長率として解釈してはならない。1774年人口2,376,399人と1人当たりGDP約1,430ドルの積は約34.0億2003年ドルとなる。人口範囲・価格基準・GDP概念を独立後の系列と接続する際には再検証が必要である。

## 8. 次段階の史料収集

`data/colonial_source_coverage.csv` に史料の対象期間と利用上の制約を整理した。Cambridge HSUS Table Eg1–59は植民地別のTotal / White / Blackを掲載する。HSUS Series Z 24–132は植民地ごとに年齢・性別・人種、資料によって奴隷／自由身分を記録するが、調査年は植民地間で一致しない。したがって、実際の観測セルのみを史料値とし、間の年はコーホート・人口区分モデルによる推計として別区分にする。Black人口は自由黒人を含む可能性があり、奴隷人口と同義ではない。職業構成は税簿、遺産目録、賃金記録、農業記録を用いて復元し、1774年社会表の自由労働力・奴隷労働力および所得勘定に接続する。
