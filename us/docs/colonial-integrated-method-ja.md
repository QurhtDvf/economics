# 植民地期統合モデル（1650–1774年）：植民地別法的身分・人口・労働力・GDP

## 1. 人口と地理単位

人口の基礎系列はHSUS Series Z 1–19の植民地別10年推計である。New England、Middle Colonies、South Atlanticの3地域に集計し、観測年の間を対数線形補間する。1771～1774年の植民地別人口は、1770年の植民地別構成比を用いてLindert–Williamson Table 1の地域別総人口へ配分する。Marylandの1755年については、国勢調査総数153,505人を直接人口アンカーとして保持する。

## 2. 法的身分推計と史料階層

人種区分と法的身分を同一視しない。Negro／Black人口は自由黒人を含み得るため、法的身分の直接観測がない限り奴隷人口として扱わない。

植民地別の奴隷人口アンカーは次の階層で構成する。

- Maryland 1704年：5,659人。National Park Serviceの歴史資料報告がMenardのMaryland国勢調査研究を再掲する値であり、原簿そのものの新規転写ではなく、二次史料に基づく植民地全体の推計である。
- 1750年・1770年：13植民地別の公表歴史推計。教材・研究書の植民地別集計を用いる。原始的な税簿の直接集計ではないため、信頼度を中位とする。1770年Georgiaの公表人口分母と奴隷人口数は同資料間で整合しないため、注意フラグを保持する。
- Maryland 1755年：153,505人の人口中、Mulatto enslaved 2,148人とNegro/African enslaved 41,347人、合計43,495人。自由・奉公・奴隷の区分がある直接の植民地人口表であり、高信頼度の法的身分アンカーである。
- Virginia 1749年Fairfax CountyはNPS報告本文が奴隷化された人々906人／総人口2,013人と記す一方、同報告のTable 3.10は189 estateに1,812人と記す。内部矛盾を解消できないため両方を保存し、モデル較正には使わない。1760年Loudoun Countyは992人／132 estateである。いずれも郡単位の検証値であり、Virginia植民地全体へ外挿しない。
- Virginiaのtithables、Washington estateの課税対象者リスト、South Carolinaのestate book・plantation ledger、New YorkのNaval Office shipping returnsは史料台帳に登録する。個人名・職業・資産・貨物を確認できる資料でも、原簿・転写の全数抽出が済んでいないものは植民地全体の人口数に変換しない。

年次の植民地別奴隷人口は、観測アンカー間を対数補間し、最初のアンカー以前は植民地固有の増加率でバックキャスト、最後のアンカー以後は外挿する。低位・基準・高位は基準値の±15%である。これは年次の直接観測ではなく、植民地別アンカーに条件づけたモデル推計である。自由黒人人口は残差で作らず、直接観測がない場合は欠測とする。

## 3. 税簿・tithables・農園会計・港湾記録

Virginiaのtithableは、16歳以上の白人男性、奴隷化された人々、先住民の奉公人などを対象とする人頭課税記録であり、対象者の法的・性別・年齢範囲は時期によって変わった。したがってtithablesは総人口ではなく、年齢・性別・身分別の課税対象労働力を検証する観測として扱う。Library of VirginiaのNorfolk、Westmoreland、Prince Edward、Chesterfield、Orange、Lunenburg等の郡記録を台帳化した。Maryland州全体の1700年taxables 13,149人、VirginiaのStafford County 1724年tithables 1,554人、Dettingen Parish 1745年tithables 977人、WashingtonのFairfax County 1760年リスト49 taxable、1770年Truro Parishリストは控除後67 tithablesを追加した。ただし、奴隷化された労働者と雇用労働者等が混在するため、奴隷人口総数には使わない。

Maryland・Virginiaの人口・農園記録については、NPSの歴史資料報告が再掲する1700～1712年のMaryland census、1749年Fairfax Countyと1760年Loudoun Countyのestate分布を追加した。South CarolinaではJohn Cordes estate book（1764年目録）とWeston family papers（1764～1769年会計）を登録し、奴隷化された人々の名簿・評価額、米・藍・家畜・資材・販売・費用の抽出候補とした。Philip Porcher account bookは1776年開始のため、1650～1774年モデルの直接較正には使わず、期間外の検証資料とする。

港湾・交易ではNew YorkのNaval Office shipping lists（1713～1765年）を登録する。船名、出港・入港、船主、船長、トン数、乗組員、貨物（奴隷化された人々・年季奉公人を含む）が記録対象である。NPS報告からChesapeakeの18世紀奴隷貿易到着フローも10年単位で追加した。ただしNCA（National Capital Area）の域内到着数はMaryland・Virginia全域の総数ではなく、ストック人口へ単純加算しない。18世紀Chesapeakeの大西洋横断到着94,573人という集計も、航海年・港・死亡・再輸出を分解できるまで年次人口フローには加えない。

## 4. 1774年ベンチマークの照合

Lindert–Williamson Table 1の1774年地域別総人口と労働力は、モデルのマクロベンチマークとして維持する。一方、同表の自由人口と総人口の差額は、植民地別法的身分の直接集計ではないため、奴隷人口の強制較正値としては使わない。植民地別アンカーから外挿した1774年奴隷人口と同表の残差をcolonial_legal_status_reconciliation.csvに並べ、地域別の差を隠さず表示する。1774年の労働力総数は同表に一致させるが、自由・奴隷人口の内訳と参加率は植民地別法的身分推計に応じて再計算する。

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

この段階で13植民地すべての年次法的身分が一次史料から直接復元されたわけではない。1750・1770年の植民地別数値の多くは二次推計であり、Virginiaの郡税簿やSouth Carolinaの農園帳簿、New York港湾記録も全件転写・数量抽出は未完了である。したがって本モデルは従来の地域一律シナリオを植民地別の史料アンカーと地域差のある推計へ置き換えた段階であり、今後は郡・農園・港単位の原簿転写と標本抽出率の推計が必要である。

出典：U.S. Bureau of the Census, *Historical Statistics of the United States: Colonial Times to 1970*, Series Z 1–19 and Z 24–132; Lindert and Williamson, NBER Working Paper 19861 (2014); National Park Service, *African American Experience Before Emancipation: Historic Context Narrative* (2022); Library of Virginia archival finding aids; George Washington Papers, Financial Papers Project; College of Charleston Special Collections; Naval Office Shipping Lists catalog.
