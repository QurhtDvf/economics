# 植民地期統合モデル（1650–1774年）：植民地別法的身分・人口・労働力・GDP

## 1. 人口と地理単位

人口の基礎系列はHSUS Series Z 1–19の植民地別10年推計である。New England、Middle Colonies、South Atlanticの3地域に集計し、観測年の間を対数線形補間する。1771～1774年の植民地別人口は、1770年の植民地別構成比を用いてLindert–Williamson Table 1の地域別総人口へ配分する。Marylandの1755年については、国勢調査総数153,505人を直接人口アンカーとして保持する。

## 2. 法的身分推計と史料階層

人種区分と法的身分を同一視しない。Negro／Black人口は自由黒人を含み得るため、法的身分の直接観測がない限り奴隷人口として扱わない。

植民地別の奴隷人口アンカーは次の階層で構成する。

- Maryland 1704年：5,659人。National Park Serviceの歴史資料報告がMenardのMaryland国勢調査研究を再掲する値であり、原簿そのものの新規転写ではなく、二次史料に基づく植民地全体の推計である。
- 1750年・1770年：13植民地別の公表値は黒人人口（Black population）であり、自由黒人を含み得るため法的身分のアンカーには使わない。MarylandとVirginiaの合計はNPS報告の同年の黒人人口推計とほぼ一致する。1770年Georgiaは公表黒人人口15,000人と印刷された45%比率から総人口33,333人を逆算した代替分母を人口アンカーに採用し、HSUS分母23,375人との差を分母注意フラグとして保持する。これらは奴隷人口ではなく、人種別人口の分布ウェイト・上限情報としてのみ使用する。
- Maryland 1755年：153,505人の人口中、Mulatto enslaved 2,148人とNegro/African enslaved 41,347人、合計43,495人。自由・奉公・奴隷の区分がある直接の植民地人口表であり、高信頼度の法的身分アンカーである。
- Virginia 1749年Fairfax CountyはNPS報告本文が奴隷化された人々906人／総人口2,013人と記す一方、同報告のTable 3.10は189 estateに1,812人と記す。内部矛盾を解消できないため両方を保存し、モデル較正には使わない。1760年Loudoun Countyは992人／132 estateである。いずれも郡単位の検証値であり、Virginia植民地全体へ外挿しない。
- Virginiaのtithables、Washington estateの課税対象者リスト、South Carolinaのestate book・plantation ledger、New YorkのNaval Office shipping returnsは史料台帳に登録する。個人名・職業・資産・貨物を確認できる資料でも、原簿・転写の全数抽出が済んでいないものは植民地全体の人口数に変換しない。

Marylandは1704年の奴隷人口5,659人（NPS報告がMenardの国勢調査研究を再掲）と1755年の直接観測43,495人を法的身分アンカーとして使う。その他の植民地では、黒人人口を奴隷人口と同一視せず、1774年Lindert–Williamson地域別奴隷人口ベンチマークを、1774年推計黒人人口の植民地別構成比で配分する。地域別の奴隷／黒人人口比率を各植民地の年次黒人人口系列に適用し、植民地別の年次法的身分推計を作る。Marylandは1704・1755年の法的身分アンカーを経由して1774年配分値へ接続する。低位・基準・高位は1774年以前の基準推計に対する±15%で、1774年は地域ベンチマークに収束する。その他の植民地の法的身分は直接観測ではなく、黒人人口をウェイトとする配分モデルである。自由黒人人口を残差で作らず、直接観測がない場合は欠測とする。

## 3. 税簿・tithables・農園会計・港湾記録

Virginiaのtithableは、16歳以上の白人男性、奴隷化された人々、先住民の奉公人などを対象とする人頭課税記録であり、対象者の法的・性別・年齢範囲は時期によって変わった。したがってtithablesは総人口ではなく、年齢・性別・身分別の課税対象労働力を検証する観測として扱う。Library of VirginiaのNorfolk、Westmoreland、Prince Edward、Chesterfield、Orange、Lunenburg等の郡記録を台帳化した。Maryland州全体の1700年taxables 13,149人、VirginiaのStafford County 1724年tithables 1,554人、Dettingen Parish 1745年tithables 977人、WashingtonのFairfax County 1760年リスト49 taxable、1770年Truro Parishリストは控除後67 tithablesを追加した。ただし、奴隷化された労働者と雇用労働者等が混在するため、奴隷人口総数には使わない。

Maryland・Virginiaの人口・農園記録については、NPSの歴史資料報告が再掲する1700～1712年のMaryland census、1749年Fairfax Countyと1760年Loudoun Countyのestate分布を追加した。South CarolinaではJohn Cordes estate book（1764年目録）とWeston family papers（1764～1769年会計）を登録し、奴隷化された人々の名簿・評価額、米・藍・家畜・資材・販売・費用の抽出候補とした。Philip Porcher account bookは1776年開始のため、1650～1774年モデルの直接較正には使わず、期間外の検証資料とする。

港湾・交易ではNew YorkのNaval Office shipping lists（1713～1765年）を登録する。船名、出港・入港、船主、船長、トン数、乗組員、貨物（奴隷化された人々・年季奉公人を含む）が記録対象である。NPS報告からChesapeakeの18世紀奴隷貿易到着フローも10年単位で追加した。ただしNCA（National Capital Area）の域内到着数はMaryland・Virginia全域の総数ではなく、ストック人口へ単純加算しない。18世紀Chesapeakeの大西洋横断到着94,573人という集計も、航海年・港・死亡・再輸出を分解できるまで年次人口フローには加えない。

## 4. 1774年ベンチマークの照合

Lindert–Williamson Table 1の1774年地域別総人口・自由人口・奴隷人口・労働力を地域ベンチマークとして使う。地域別奴隷人口は植民地別の直接集計ではないため、各植民地への配分は1774年黒人人口ウェイトによるモデル推計である。colonial_legal_status_reconciliation.csvには、地域ベンチマーク、推計黒人人口、奴隷／黒人人口比率、配分結果を記録する。1774年の地域別奴隷人口合計はベンチマークに一致するが、植民地別内訳は直接観測ではない。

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

この段階で13植民地すべての年次法的身分が一次史料から直接復元されたわけではない。法的身分の直接アンカーは主にMarylandであり、他の植民地の内訳は1774年地域ベンチマークと人種別人口ウェイトを用いた配分推計である。1750・1770年の黒人人口は奴隷人口ではない。Virginiaの郡税簿やSouth Carolinaの農園帳簿、New York港湾記録も全件転写・数量抽出は未完了である。したがって本モデルは地域一律の法的身分シナリオを植民地別のウェイト付き配分モデルへ置き換えた段階であり、一次史料からの完全復元ではない。今後は郡・農園・港単位の原簿転写と標本抽出率の推計が必要である。

出典：U.S. Bureau of the Census, *Historical Statistics of the United States: Colonial Times to 1970*, Series Z 1–19 and Z 24–132; Lindert and Williamson, NBER Working Paper 19861 (2014); National Park Service, *African American Experience Before Emancipation: Historic Context Narrative* (2022); Library of Virginia archival finding aids; George Washington Papers, Financial Papers Project; College of Charleston Special Collections; Naval Office Shipping Lists catalog.

## Virginia郡別tithablesの一次史料転写（追加）

公開済みの一次史料転写からVirginiaのtithablesを数量データとして分離した。新規ファイル `data/virginia_tithable_observations.csv` には、George Washington Papersの1760年Fairfax County一覧、1769年・1770年のTruro ParishおよびFairfax Parish一覧、NPS刊行資料に収録されたRiver Farmの1761・1762・1764・1765・1766・1767・1772年の一覧を収録する。1770年Truro Parishは原資料の「In all 69 deduct 2–67」に従い、控除前69人と控除後67人を別レコードにした。

これらは郡全体の完全な税簿ではなく、Washingtonの農園・雇用労働者・教区単位の標本である。49人、74人、67人等の数字をFairfax County全体のtithablesや奴隷人口に読み替えてはならない。雇用労働者と奴隷化された人々が混在し、個々のリストについて法的身分・年齢・性別の完全なクロス集計が得られないため、モデルへの適用区分は `validation_only` とする。

`scripts/build_virginia_tithables.py` は転写行の一意性、数値、出典URL、モデル適用区分を検証し、`data/virginia_tithable_observation_summary.csv` を生成する。標本リストを郡人口へ外挿する処理は実装しない。Library of Virginia所蔵のNorfolk、Westmoreland、Prince Edward等の郡税簿は引き続き未転写原簿として扱う。King George Countyの1724年報告はtithables総数、タバコ従事者、作付株数等を記載する史料であるが、デジタルビューアが現在エラーを返すため、数値は転写していない。

今回の更新はVirginia全体の奴隷人口・労働力配分を郡別税簿で再較正したものではない。直接転写できた標本をモデル検証層へ追加した段階である。郡全体の再較正には、郡裁判所の完全な課税名簿、各年の欠落状況、課税対象規則、白人・奴隷化された人々・先住民奉公人の区分を追加取得し、郡別の捕捉率を評価する必要がある。
