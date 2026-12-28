# 植民地期統合モデル（1650–1774年）：植民地別法的身分・人口・労働力・GDP

## 1. 人口と地理単位

人口の基礎系列はHSUS Series Z 1–19の植民地別10年推計である。New England、Middle Colonies、South Atlanticの3地域に集計し、観測年の間を対数線形補間する。1771～1774年の植民地別人口は、1770年の植民地別構成比を用いてLindert–Williamson Table 1の地域別総人口へ配分する。Marylandの1755年については、国勢調査総数153,505人を直接人口アンカーとして保持する。

## 2. 法的身分推計と史料階層

人種区分と法的身分を同一視しない。Negro／Black人口は自由黒人を含み得るため、法的身分の直接観測がない限り奴隷人口として扱わない。

植民地別の奴隷人口アンカーは次の階層で構成する。

- Maryland 1704年：5,659人。National Park Serviceの歴史資料報告がMenardのMaryland国勢調査研究を再掲する値であり、原簿そのものの新規転写ではなく、二次史料に基づく植民地全体の推計である。
- 1750年・1770年：13植民地別の公表値は黒人人口（Black population）であり、自由黒人を含み得るため法的身分のアンカーには使わない。MarylandとVirginiaの合計はNPS報告の同年の黒人人口推計とほぼ一致する。1770年Georgiaは公表黒人人口15,000人と印刷された45%比率から総人口33,333人を逆算した代替分母を人口アンカーに採用し、HSUS分母23,375人との差を分母注意フラグとして保持する。これらは奴隷人口ではなく、人種別人口の分布ウェイト・上限情報としてのみ使用する。
- Maryland 1755年：153,505人の人口中、Mulatto enslaved 2,148人とNegro/African enslaved 41,347人、合計43,495人。自由・奉公・奴隷の区分がある直接の植民地人口表であり、高信頼度の法的身分アンカーである。
- Connecticut 1774年：CT Mirrorは植民地調査に基づく奴隷人口を5,098人と報告する。一方、HSUS Series Z 24–62は人種区分「Negro」を5,101人、Indianを1,363人、Whiteを191,378人と記録する。5,098人と5,101人の3人差を保持する。調査表は法的身分クロス表そのものではないため、5,098人は歴史研究による奴隷人口解釈値、5,101人は人種別人口ウェイトとして別々に扱う。
- Massachusetts 1754年：保存された119町の返答合計は、16歳以上の奴隷化された人々2,720人である。返答のない町が多いため、これは不完全な成人下限である。Bowditchは代替集計2,570人を示し、1654年の年齢構成を適用して総数3,623人を推計する。さらに1890年の史書は4,489人を1754年の総数として記すが、保存された町別返答およびBowditchの推計と矛盾し、4,489人はBowditchの1654年総数とも一致する。この4,489人は1754年のモデル値には採用せず、史料競合として保存する。モデルは2,720人を成人下限として1754年以降に適用し、成人ストック非減少を仮定する。
- New York 1755年：O'Callaghanによる植民地奴隷調査の転写に加え、Kings CountyのBrooklyn 50、Bushwick 43、Flatlands 30、Flatbush 35、New Utrecht 67、Newtown 87の6町計312人を追加した。元の調査は14歳超の奴隷を対象とし、州内のAlbany・New York・Suffolk郡の多くが欠落するため、町別検証値としてのみ使用する。
- New York 1774年：New York State Libraryの歴史統計表によるBlack人口21,149人（総人口182,247人）を人種別人口のウェイトとして追加した。1771～1774年の増加率からの推計であり、同資料自身がBlack人口と奴隷人口は同義ではないと注意しているため、法的身分アンカーにはしない。
- Virginia 1749年Fairfax CountyはNPS報告本文が奴隷化された人々906人／総人口2,013人と記す一方、同報告のTable 3.10は189 estateに1,812人と記す。内部矛盾を解消できないため両方を保存し、モデル較正には使わない。1760年Loudoun Countyは992人／132 estateである。いずれも郡単位の検証値であり、Virginia植民地全体へ外挿しない。
- Virginiaのtithables、Washington estateの課税対象者リスト、South Carolinaのestate book・plantation ledger、New YorkのNaval Office shipping returnsは史料台帳に登録する。個人名・職業・資産・貨物を確認できる資料でも、原簿・転写の全数抽出が済んでいないものは植民地全体の人口数に変換しない。

Marylandは1704年の5,659人、1755年の43,495人を法的身分アンカーとして使う。Connecticutは1774年の5,098人の植民地調査値を優先し、以前の年はConnecticut固有の黒人人口系列を使って遡及する。Massachusettsは1754年の成人（16歳以上）奴隷2,570人を不完全な返答から得られた下限として保持する。Bowditchの総数3,623人は1654年の年齢構成を適用した二次推計であり、モデルの成人下限には用いない。4,489人は1654年の推計値である。その他の植民地では黒人人口を法的身分と同一視せず、1774年の地域ベンチマークを黒人人口ウェイトで配分する。ただしConnecticutの直接値とMassachusettsの成人下限を優先するため、New Englandの合計はLindert–Williamsonの地域値3,996人を上回る。これはモデルの計算誤差ではなく、異なる史料・定義の間にある実質的な不整合である。`colonial_legal_status_reconciliation.csv` に差額と不整合フラグを残し、地域値へ無理に再調整しない。

## 3. 税簿・tithables・農園会計・港湾記録

Virginiaのtithableは、16歳以上の白人男性、奴隷化された人々、先住民の奉公人などを対象とする人頭課税記録であり、対象者の法的・性別・年齢範囲は時期によって変わった。したがってtithablesは総人口ではなく、年齢・性別・身分別の課税対象労働力を検証する観測として扱う。Library of VirginiaのNorfolk、Westmoreland、Prince Edward、Chesterfield、Orange、Lunenburg等の郡記録を台帳化した。Maryland州全体の1700年taxables 13,149人、VirginiaのStafford County 1724年tithables 1,554人、Dettingen Parish 1745年tithables 977人、WashingtonのFairfax County 1760年リスト49 taxable、1770年Truro Parishリストは控除後67 tithablesを追加した。ただし、奴隷化された労働者と雇用労働者等が混在するため、奴隷人口総数には使わない。

Maryland・Virginiaの人口・農園記録については、NPSの歴史資料報告が再掲する1700～1712年のMaryland census、1749年Fairfax Countyと1760年Loudoun Countyのestate分布を追加した。South CarolinaではJohn Cordes estate book（1764年目録）とWeston family papers（1764～1769年会計）を登録し、奴隷化された人々の名簿・評価額、米・藍・家畜・資材・販売・費用の抽出候補とした。Philip Porcher account bookは1776年開始のため、1650～1774年モデルの直接較正には使わず、期間外の検証資料とする。

港湾・交易ではNew YorkのNaval Office shipping lists（1713～1765年）を登録する。船名、出港・入港、船主、船長、トン数、乗組員、貨物（奴隷化された人々・年季奉公人を含む）が記録対象である。NPS報告からChesapeakeの18世紀奴隷貿易到着フローも10年単位で追加した。ただしNCA（National Capital Area）の域内到着数はMaryland・Virginia全域の総数ではなく、ストック人口へ単純加算しない。18世紀Chesapeakeの大西洋横断到着94,573人という集計も、航海年・港・死亡・再輸出を分解できるまで年次人口フローには加えない。

## 4. 1774年ベンチマークの照合

Lindert–Williamson Table 1の1774年地域別人口・労働力は比較ベンチマークとして保持するが、法的身分の地域値を絶対制約にはしない。直接の植民地調査が地域値と矛盾する場合、Connecticut 1774年とMassachusetts 1754年の史料アンカーを優先し、差額を明示する。未観測植民地のみ黒人人口ウェイトで配分する。

## 5. 労働力とGDP

労働力は、非奴隷人口と奴隷人口に別々の参加率を適用し、年齢構成によって調整する。65歳以上人口比率4%、男女別相対参加ウェイト男性1.25・女性0.75は仮定である。1774年の総労働力・奴隷労働力はLindert–Williamsonの公表値に接続する。

1774年の職業表はfree household headsの構成であり、総労働力の産業別構成ではない。farm operatorsとmenial/no-wealthの半分を農業、professions/commerce/craftsを工芸製造と商業サービスに半分ずつ配分する写像を代理仮定として用いる。

実質GDPは地域別Cobb–Douglas型生産関数
[
Y_{r,t}=A_{r,t}K_{r,t}^{0.30}(L^{eff}_{r,t})^{0.70}
]
で推計する。実効労働は農業・工芸製造・商業サービスに1.00、1.20、1.35の相対生産性ウェイトを付ける。資本・土地容量は人口比の0.85乗で近似し、TFP成長率は低位0.1%、基準0.25%、高位0.4%とする。GDPは史料の直接観測ではなく、植民地別人口・労働力と明示的な生産関数仮定に基づく条件付き推計である。

## 6. データの読み方と未完了作業

colonial_colony_legal_status_evidence.csvは数値アンカーと史料の性格、colonial_colony_legal_status_reconstruction.csvは年次・植民地別の低位／基準／高位推計、colonial_archival_record_inventory.csvは税簿・農園会計・港湾記録の所蔵・利用可能性、colonial_chesapeake_slave_trade_flows.csvは到着フロー、colonial_legal_status_reconciliation.csvは1774年ベンチマークとの差を記録する。

13植民地すべての年次法的身分が一次史料から直接復元されたわけではない。ただし、Marylandの1704・1755年、Connecticutの1774年、Massachusettsの1754年の植民地別史料をモデルへ取り込み、地域平均の一律配分だけに依存する状態を改めた。New Englandでは直接資料とLindert–Williamsonの地域推計が一致しないため、差額を隠さず記録する。1750・1770年の黒人人口は奴隷人口ではない。Virginiaの郡税簿、South Carolinaの農園帳簿、New York港湾記録は全件転写・数量抽出が未完了であり、残る植民地の年次推計には依然として配分仮定がある。

出典：U.S. Bureau of the Census, *Historical Statistics of the United States: Colonial Times to 1970*, Series Z 1–19 and Z 24–132; Lindert and Williamson, NBER Working Paper 19861 (2014); National Park Service, *African American Experience Before Emancipation: Historic Context Narrative* (2022); Library of Virginia archival finding aids; George Washington Papers, Financial Papers Project; College of Charleston Special Collections; Naval Office Shipping Lists catalog.

## Virginia郡別tithablesの一次史料転写（追加）

公開済みの一次史料転写からVirginiaのtithablesを数量データとして分離した。新規ファイル `data/virginia_tithable_observations.csv` には、George Washington Papersの1760年Fairfax County一覧、1769年・1770年のTruro ParishおよびFairfax Parish一覧、NPS刊行資料に収録されたRiver Farmの1761・1762・1764・1765・1766・1767・1772年の一覧を収録する。1770年Truro Parishは原資料の「In all 69 deduct 2–67」に従い、控除前69人と控除後67人を別レコードにした。

これらは郡全体の完全な税簿ではなく、Washingtonの農園・雇用労働者・教区単位の標本である。49人、74人、67人等の数字をFairfax County全体のtithablesや奴隷人口に読み替えてはならない。雇用労働者と奴隷化された人々が混在し、個々のリストについて法的身分・年齢・性別の完全なクロス集計が得られないため、モデルへの適用区分は `validation_only` とする。

`scripts/build_virginia_tithables.py` は転写行の一意性、数値、出典URL、モデル適用区分を検証し、`data/virginia_tithable_observation_summary.csv` を生成する。標本リストを郡人口へ外挿する処理は実装しない。Library of Virginia所蔵のNorfolk、Westmoreland、Prince Edward等の郡税簿は引き続き未転写原簿として扱う。King George Countyの1724年報告はtithables総数、タバコ従事者、作付株数等を記載する史料であるが、デジタルビューアが現在エラーを返すため、数値は転写していない。

今回の更新はVirginia全体の奴隷人口・労働力配分を郡別税簿で再較正したものではない。直接転写できた標本をモデル検証層へ追加した段階である。郡全体の再較正には、郡裁判所の完全な課税名簿、各年の欠落状況、課税対象規則、白人・奴隷化された人々・先住民奉公人の区分を追加取得し、郡別の捕捉率を評価する必要がある。

## 7. Virginia・South Carolina・New Yorkの原簿転写パイプラインとGDP接続

Virginiaについては、Library of Virginiaの案内が、1782年以前のtithablesについて約36郡の完全または部分的な記録を所蔵すると説明している。一方、同館は税簿画像をデジタル化していない。Norfolk（1732～1781年）、Westmoreland（1729年）、Prince Edward（1750～1787年）、Chesterfield（1747～1821年）、Orange（1736～1755年）、Lunenburg（1748～1752年）の所蔵範囲を `virginia_county_tithable_register.csv` に整理した。現時点でこのファイルは所蔵範囲の登録であり、郡別数量の新規転写ではない。既存の `colonial_tithable_observations.csv` のStafford County 1724年1,554人、Dettingen Parish 1745年977人等はNPS報告に掲載された二次転写値として保持し、原簿直接転写と区別する。

South CarolinaではJohn Cordes Estate Book（Mss 0034-017）の1764年遺産目録と会計、Weston Family Papers（Mss 0055）の1764～1769年事業帳簿を対象とする。College of Charlestonの所蔵目録はCordes資料に奴隷化された人々の氏名・評価額、米・藍・家畜、監督者賃金、医療費、税、農園収入が含まれることを確認している。Weston資料は2冊の事業帳簿と農園日誌を含む。ただし、公開された所蔵目録だけでは個別人数・生産量・金額は得られないため、数値を創作せず `south_carolina_plantation_ledger_entries.csv` を転写用の空テンプレートとして追加した。Cordesの奴隷化された人々の評価額や遺産資産の移転はGDPではなく資産ストックの評価として扱い、農産物の生産・販売額から中間投入を控除した付加価値のみをGDP接続候補とする。

New YorkではNaval Office Shipping Lists（1713～1765年）の記録項目と残存状況を整理した。1713～1743年は比較的連続して残るが、1743～1765年は短期間・欠落を含む。船舶のトン数・乗組員・貨物・奴隷化された人々・年季奉公人を転写する `new_york_naval_office_entries.csv` を追加した。船舶貨物の輸入額・再輸出額は国内生産GDPへ直接加算しない。国内の運送・荷役・保管・仲介サービスの付加価値が別途観測できる場合に限り、サービス生産として計上する。

GDPへの接続は `scripts/build_archival_microdata.py` に実装した。農園会計の生産物売上・サービス産出から中間投入を控除して粗付加価値を計算し、資産評価・奴隷化された人々の売買／評価・土地売却・輸入貨物・再輸出を除外する。労働日数と奴隷化された労働日数は別フィールドで保持する。出力 `colonial_archival_gdp_value_added_bridge.csv` は農園標本の検証値であり、標本の代表性・価格年・通貨換算・中間投入の完全性・地域カバレッジを確認するまでは植民地GDPへ単純外挿しない。

`build_data.py` はこの検証処理を通常の構築工程から呼び出す。ただし、現在のオンライン所蔵目録だけではCordes・Westonの個別ページ、Virginiaの郡税簿原簿、New Yorkの個別船舶返却簿の数値を完全転写できない。従って今回完成したのは、史料所在の郡別登録、転写用スキーマ、GDPの二重計上を防ぐ会計接続、検証パイプラインである。原簿数量の全面転写と植民地別再較正は、原簿画像またはWPAタイプスクリプトのページ単位データ取得後に行う。

## 8. New Yorkの奴隷貿易フローを年次植民地パネルへ追加

New York港への奴隷化された人々の輸入について、HSUS Series Z 150–154（1975年版、p.1173）をAlan Singerが再掲した年次表から、掲載年の総数・出発地域別内訳・New Yorkからの輸出数を転記し、`colonial_new_york_slave_trade_flows.csv` に収録した。1718年517人、1717年334人、1721年205人、1731年309人など、表に掲載された年のみを保持する。欠落年はゼロでも補間値でもない。出発地域別の空欄もゼロとはみなさず「内訳未報告」とする。

この系列はNaval Office原簿の船舶別マニフェストを直接転写したものではなく、HSUSの公表集計表の二次転記である。したがって、データ分類は `published_aggregate_series_not_original_naval_office_manifest` とする。`colonial_integrated_model.py` はこの年次フローをNew Yorkの `colonial_annual_population_by_colony.csv` に別列として結合する。輸入数は港への到着フローであり、New York居住の奴隷人口ストックとは異なる。植民地間再移送、輸出、死亡、出生、地域内移動を照合できないため、これを奴隷人口ストックへ加算せず、法的身分人口やGDPを機械的に増加させない。

VirginiaではNorfolk Countyの1766年Joseph Hutchings作成のEast Division一覧（Box 1, Folder 24）等の具体的なフォルダを特定したが、ARVASの当該コレクションはオンライン画像を公開しておらず、個人別数量は閲覧できない。South CarolinaのCordesは1935～1937年WPAタイプスクリプトが存在すること、Westonは1764～1769年帳簿と館内マイクロフィルムがあることを確認したが、公開検索結果はページ本文・金額・人数を表示しない。New York Naval Officeの原簿はPRO CO 5/1222–1229のマイクロフィルムとして所在を確認したが、閲覧した公開ガイドは画像を含まない。これらの障害と次の取得手順を `colonial_archival_page_access_status.csv` に記録した。

したがって今回、数値を実際にモデルの年次パネルへ追加できたのはNew Yorkの公表集計フローである。Virginiaの郡別tithables、Cordes／Westonの農園会計、New Yorkの船舶別原簿について、未閲覧のページから数値を推測して入力することはしていない。これらの一次史料数量を植民地別人口・労働投入・GDPへ反映するには、所蔵館での複写取得または閲覧可能な原簿画像が必要である。

## 9. GDPを部門別付加価値から積み上げるモデルへ変更

従来の地域別Cobb–Douglas式は、人口を資本・土地容量の代理変数として強く使い、1774年の一人当たりGDPを起点に年次GDPを逆算していた。この方法は人口からGDPを換算するモデルに近く、生産・交易構造を十分に表現していなかったため、GDPの主系列から外した。人口・年齢・法的身分・労働力の既存推計は保持し、労働供給と部門別就業者数を作る入力として再利用する。

新しい主系列 `colonial_sectoral_gdp_model.csv` は、農業、工芸・製造、交易サービスの3部門について、部門別労働投入と部門別労働生産性から付加価値を計算し、GDPを次式で積み上げる。

`GDP(r,t) = VA_agriculture(r,t) + VA_crafts(r,t) + VA_trade_services(r,t)`

各部門の付加価値は、部門別労働投入×部門別労働生産性である。1774年の地域別合計はLindert–Williamsonの地域人口と約1,430ドル（2003年価格）の一人当たりGDPを用いて水準較正するが、これは終点の較正に限る。1650～1773年のGDPを人口に一人当たりGDPを掛けて求めることはしない。年次推移は部門別労働投入と部門別生産性の仮定から算出する。

`colonial_sectoral_gdp_assumptions.csv` は1774年部門別付加価値構成と部門別生産性成長率の較正仮定を明示する。現時点の部門シェア・生産性成長率は一次史料から直接観測した値ではなく、仮置きの較正値である。したがって、現段階の出力は「部門別付加価値モデル推計」であり、実測GDPではない。低位・基準・高位シナリオは部門別生産性成長率の倍率で区別する。

交易サービスは、国内の運送・荷役・保管・仲介等のサービス生産として、交易サービス部門の労働投入から推計する。輸出額・輸入額・再輸出額をそのままGDPに加算しない。New Yorkの奴隷貿易フローも人口ストックやGDPに直接加算せず、港湾活動の補助的な史料系列として保持する。米・藍等の輸出数量は、生産量・価格・再輸出・在庫変動・中間投入を照合できるまで、部門付加価値へ直接加算しない。

次の較正段階では、Virginiaのtithablesから農業・工芸部門の労働投入を標本検証し、South Carolinaの米・藍輸出数量と農園会計から農業産出・中間投入を推定し、New Yorkの港湾貨物・運賃・荷役記録から交易サービス産出を復元する。これらの実測値が得られた部門・年について、現在の仮定値を順次置き換える。

## 10. 13植民地別・年次部門別生産勘定

`colonial_13_colony_sectoral_accounts.csv` はConnecticut、Delaware、Georgia、Maryland、Massachusetts、New Hampshire、New Jersey、New York、North Carolina、Pennsylvania、Rhode Island、South Carolina、Virginiaについて、1650～1774年の年次勘定を作成する。各植民地・年・シナリオごとに農業、製造業、交易、その他サービスの労働投入、総産出、中間投入、付加価値を収録し、`colonial_13_colony_national_gdp.csv` は植民地別勘定を合計する。

部門別の総産出は付加価値と中間投入の合計であり、GDPは4部門の付加価値合計である。輸出額はそのままGDPに加算しない。現段階の部門別労働配分、労働生産性、投入係数は植民地別の明示的な較正仮定である。付加価値は労働投入×仮定生産性で算出し、総産出は付加価値÷（1－中間投入率）で逆算している。したがって総産出も付加価値も、植民地全体の一次史料から直接観測した生産額ではない。本系列は植民地別の構造モデル推計であり、実測GDPではない。商品輸出数量は農業生産の検証用に結合しているが、輸出数量を生産額やGDPへ直接加算していない。

植民地として成立する前、または独立した植民地別人口・労働配分を確認できない年は空欄とし、ゼロを代入しない。初期のCarolina等、境界変更前の統合単位を北・南に機械的に配分しないため、初期年の合計は未配分地域を含まないカバレッジ付き合計である。13植民地を同じ地理単位で全期間に遡及させるには、境界変遷と前身植民地の生産記録の追加照合が必要である。

次の史料較正では、Virginiaのtithables・Washington estate records、South Carolinaのrice・indigo輸出統計とCordes／Weston農園会計、New YorkのNaval Office記録およびHSUS港湾フロー系列を、対応する生産・交易部門の検証変数として利用する。現在の農園会計転写テンプレートが空であること、また港湾奴隷貿易フローが貨物・交易サービス全体を表さないことを保持し、未観測値を実績値として扱わない。

### 史料系列の追加：商品輸出量
HSUS Series Z 481–485の米輸出量（1698～1774年の掲載年）、South Carolina・Georgiaの藍輸出量（1747～1767年）、Virginiaのタバコ輸出量（掲載年のみ）を `colonial_commodity_export_observations.csv` に収録した。これらは農業生産の外部検証系列であり、輸出数量をそのまま生産量や付加価値に読み替えない。米はCarolinas・Georgiaの港湾集計であり、North Carolina産がSouth Carolina経由で含まれる可能性がある。年末日・単位換算・再輸出の問題があるため、植民地別生産への配分には追加調整が必要である。

交易サービスの検証用として、HSUS Series Z 286–290から1768～1772年の地域別輸出入・海運収入・その他無形収入を `colonial_regional_trade_benchmarks.csv` に収録した。単位は当時の名目千ポンドであり、地域内・地域間の沿岸取引を含むため純輸出ではない。海運収入等は交易サービス部門の外部検証に使い、為替・価格基準を統一するまでは2003年ドルGDPへ直接加算しない。植民地別ではなく地域別の観測であるため、植民地へ恣意的に按分しない。

### South Carolinaの商人日記・農園関連帳簿
James PoyasのCharles Town商人日記（1760～1765年）の公開展示から、奴隷化された人々に関係する7件の取引を `south_carolina_merchant_daybook_transactions.csv` に整理した。Dinaによるコーヒー2ポンドの購入、無名の奴隷化された人物によるwhipsaw files 12本の購入、Elias Horryによる少女2人向け毛布2枚・白布10ヤード・衣服製作、Princeの£350での売却、Primusの£50での貸出契約を区別する。金額が記されていない購入は空欄とし、£の通貨基準・貸出期間・労働日数も推定しない。これらは商人日記の選択された記載であり、農園全体の生産勘定ではないため、GDPには加算せず取引・価格の検証用とする。

Henry Laurensの1766～1773年勘定帳、John Cordesの1764年遺産目録・勘定帳、Philip Porcherの1776年以降の農園日記は所蔵情報を台帳へ登録した。Laurens帳簿は一部欠損、Cordes・PorcherはWPAタイプスクリプトの目録情報が中心であり、行単位の数量・金額の完全転写は未実施である。Porcher資料は1776年以降であり、1650～1774年の基準系列へ直接遡及しない。`south_carolina_plantation_ledger_entries.csv` が空であることは、農園会計の数量データが未転写であることを意味し、ゼロ生産を意味しない。