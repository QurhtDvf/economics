# 植民地期統合モデル（1650–1774年）

人口はHSUS Series Z 1–19の植民地別10年推計をNew England、Middle Colonies、South Atlanticの3地域に集計し、年次値を隣接ベンチマーク間の対数線形補間で作る。1774年はLindert–Williamsonの地域別人口・労働力・法的身分の社会表をアンカーとする。

HSUSのWhite／Negroは人種区分であり法的身分ではない。人種別人口は1680・1720・1740・1750年のベンチマークがある範囲だけを補間し、それ以外は欠測とする。自由黒人人口をBlack人口と奴隷人口の差額で作らない。Maryland 1755年の原表はwhite free/servant、mulatto free/slave、Negro free/slaveを直接区分するため、独立した史料データとして保存する。

年齢・性別の原表は植民地・年次ごとに分類が異なるため原分類を保持する。Middle Coloniesのunder-16比率はNew Yorkの複数年齢構成観測を地域事前値と50%ずつ混合する。South AtlanticはMaryland 1755年の直接観測（77,444/153,505）を1755年の植民地代理アンカーとしてLower South 1774年値へ接続し、New Englandは1774年地域アンカーを用いる。65歳以上比率4%は仮定である。性比はNew York 1703・1746・1749・1756・1771年の全人口男女別セル、Rhode Island 1755年のchildren/adultsセル、Massachusetts 1764–65年のWhite・Negro/mulattoセルを用いる。観測のない時期・地域は男女同数を仮定する。労働力の男女配分には男性1.25、女性0.75の相対参加ウェイトを置き、合計労働力を変えずに分割する。これらは地域全体の直接観測ではなく、植民地レベルの部分観測を使った代理推計である。労働力は1774年のfree/enslaved人口・労働力比率を基準に、就業年齢人口比で調整する。1774年の人口・労働力は公表値に一致させる。

1774年の職業表はfree household headsの構成であり、総労働力の産業別構成ではない。farm operatorsとmenial/no-wealthの半分を農業、professions/commerce/craftsを工芸製造と商業サービスに半分ずつ配分する写像を明示的な代理仮定として使用する。

実質GDPは地域ごとにCobb–Douglas型 (Y=A K^{0.30}L_{eff}^{0.70}) で推計し、1774年の人口×1,430（2003年ドル/人）に較正する。実効労働は農業・工芸製造・商業サービスに1.00、1.20、1.35の相対生産性ウェイトを付ける。資本・土地容量は人口比の0.85乗で近似し、TFP成長率は低位0.1%、基準0.25%、高位0.4%を仮定する。資本・土地ストックと部門別付加価値の直接史料がないため、GDPは観測値ではなく条件付きモデル推計である。

出典：U.S. Bureau of the Census, *Historical Statistics of the United States: Colonial Times to 1970*, Series Z 1–19 and Z 24–132; Lindert and Williamson, NBER Working Paper 19861 (2014), Table 1 and Appendix; GPIH, American Incomes data tables. 1774年の人口分母は先住民を含まない。