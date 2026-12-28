async function loadColonialData(){
 const root=document.querySelector("#colonial-data");if(!root)return;
 const en=document.documentElement.lang==="en",base=en?"../data/":"./data/";
 const parse=text=>{const lines=text.trim().split(/\r?\n/),rows=[];for(const line of lines.slice(1)){const out=[];let value="",quoted=false;for(let i=0;i<line.length;i++){const ch=line[i];if(ch==='"'){if(quoted&&line[i+1]==='"'){value+='"';i++;}else quoted=!quoted;}else if(ch===","&&!quoted){out.push(value);value="";}else value+=ch;}out.push(value);rows.push(out);}return rows;};
 const fetchRows=async path=>{const r=await fetch(base+path+"?v=1414058");if(!r.ok)throw Error("Missing "+path);return parse(await r.text());};
 const fmt=n=>n===""||n==null?"—":Number(n).toLocaleString(en?"en-US":"ja-JP",{maximumFractionDigits:2});
 const table=(headers,rows)=>'<div class="table-scroll"><table><thead><tr>'+headers.map(x=>'<th>'+x+'</th>').join("")+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>';
 try{
  const [pop,inc,lab,panel,age,laborModel,gdp,ageSex,occupation,race,statusEvidence,colonyStatus,colonyEvidence,archiveInventory,tradeFlows,statusReconciliation,tithables,estateDistribution]=await Promise.all([
   fetchRows("colonial_population_by_region.csv"),fetchRows("colonial_income_per_capita.csv"),
   fetchRows("colonial_labor_income_1774.csv"),fetchRows("colonial_regional_panel.csv"),
   fetchRows("colonial_age_structure.csv"),fetchRows("colonial_labor_force_reconstruction.csv"),
   fetchRows("colonial_gdp_reconstruction.csv"),fetchRows("colonial_age_sex_observations.csv"),
   fetchRows("colonial_occupation_mix_1774.csv"),fetchRows("colonial_population_by_race.csv"),
   fetchRows("colonial_legal_status_observations.csv"),fetchRows("colonial_colony_legal_status_reconstruction.csv"),
   fetchRows("colonial_colony_legal_status_evidence.csv"),fetchRows("colonial_archival_record_inventory.csv"),
   fetchRows("colonial_chesapeake_slave_trade_flows.csv"),fetchRows("colonial_legal_status_reconciliation.csv"),
   fetchRows("colonial_tithable_observations.csv"),fetchRows("colonial_enslaved_estate_distribution.csv")
  ]);
  const regions=["New England","Middle Colonies","South Atlantic"],years=[...new Set(pop.map(r=>r[0]))].sort((a,b)=>+a-+b);
  const pmap=new Map(pop.map(r=>[r[0]+"|"+r[1],r[2]]));
  const popRows=years.map(y=>[y,...regions.map(reg=>fmt(pmap.get(y+"|"+reg)))]);
  const incRows=inc.map(r=>[r[0],r[1],fmt(r[3]),"£ sterling/person",en?"Published benchmark":"歴史的ベンチマーク"]);
  const panelRows=panel.filter(r=>r[4]!=="").map(r=>[r[0],r[1],fmt(r[2]),fmt(r[3]),fmt(r[4])]);
  const labRows=lab.map(r=>[r[1],fmt(r[2]),fmt(r[3]),fmt(r[4]),fmt(r[9]),fmt(r[11]),fmt(r[12])]);
  const ageRows=age.map(r=>[r[0],r[1],r[2],fmt(r[4])+"%",en?"Published benchmark":"歴史的ベンチマーク"]);
  const gdpRows=gdp.map(r=>[r[0],fmt(r[1]),"$"+fmt(r[2]),"$"+fmt(r[3]),r[5]]);
  const ageSexRows=ageSex.map(r=>[r[0],r[1],r[2],r[3],r[4],r[5],fmt(r[6])]);
  const occupationRows=occupation.map(r=>[r[0],r[1],r[2],fmt(r[3])+"%"]);
  const raceRows=race.map(r=>[r[0],r[1],fmt(r[2]),fmt(r[3]),fmt(r[4]),fmt(r[5])+"%"]);
  const statusRows=statusEvidence.map(r=>[r[0],r[1],r[2],r[3],fmt(r[7]),r[8]]);
  const colonyStatusRows=colonyStatus.filter(r=>r[3]==="base"&&["1704","1750","1754","1755","1770","1774"].includes(r[0])).map(r=>[r[0],r[1],r[2],fmt(r[4]),fmt(r[5]),fmt(r[6]),(Number(r[7])*100).toFixed(2)+"%",r[8],r[10],r[15],fmt(r[11]),r[9]]);
  const colonyEvidenceRows=colonyEvidence.filter(r=>r[1]==="colony"&&["enslaved_population","enslaved_adults_16_plus"].includes(r[3])).map(r=>[r[0],r[2],r[3],fmt(r[4]),fmt(r[5]),r[6],r[7],r[10]]);
  const archiveRows=archiveInventory.map(r=>[r[0],r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8],r[10]]);
  const tradeRows=tradeFlows.map(r=>[r[0]+"–"+r[1],r[2],r[3],fmt(r[4]),fmt(r[5]),r[8],r[9]]);
  const reconciliationRows=statusReconciliation.map(r=>[r[0],r[1],fmt(r[2]),fmt(r[3]),fmt(r[4]),r[9],fmt(r[5]),(Number(r[6])*100).toFixed(2)+"%",r[7]+"%",r[8]+"%"]);
  const tithableRows=tithables.map(r=>[r[0],r[1],r[2],r[3],fmt(r[4]),fmt(r[5]),r[6],r[9],r[10]]);
  const estateRows=estateDistribution.map(r=>[r[0],r[1],r[2],r[3],fmt(r[4]),fmt(r[5]),r[9],r[10]]);
  const groups=new Map();laborModel.forEach(r=>{const k=r[0]+"|"+r[1];if(!groups.has(k))groups.set(k,{});groups.get(k)[r[2]]=r;});
  const laborRows=[...groups.values()].map(v=>{const b=v.base,l=v.low,h=v.high;return [b[0],b[1],fmt(l[12]),fmt(b[12]),fmt(h[12]),fmt(b[9]),fmt(b[8]),fmt(b[10]),fmt(b[11]),fmt(b[22]),fmt(b[23]),fmt(b[18]),fmt(b[19]),fmt(b[20])];});
  const L=en?{
   population:"Regional colonial population estimates",populationNote:"HSUS Series Z 1–19 colony estimates aggregated by region. These are decennial historical benchmarks, not annual observations.",
   income:"Regional income-per-capita benchmarks",incomeNote:"Lindert–Williamson Table 7. Nominal current pounds sterling per person; these are period benchmarks, not GDP.",
   age:"Age-structure benchmarks",ageNote:"Under-16 population shares. New York values are colony-level observations, not regional averages; regional 1774 values are published summaries or explicit proxies.",
   race:"Colony-level race population benchmarks",raceNote:"HSUS Series Z 1–19, 1680/1720/1740/1750 only. White is derived from combined White-and-Negro totals less Negro counts. Race is not legal status.",
   ageSex:"Original age/sex/race/legal-status census cells",ageSexNote:"HSUS Series Z 24–132. Original age categories are preserved. Most censuses do not report legal status; Maryland 1755 reports a detailed free/servant/slave cross-tab, and New Hampshire 1775 provides a separate validation count outside the model period.",
   status:"Colony-specific legal-status and census evidence",statusNote:"Maryland uses 1704/1755 legal-status anchors. Connecticut's 1774 census is interpreted as 5,098 enslaved persons; HSUS records 5,101 in the Negro race category, so the three-person discrepancy is retained and neither is treated as a legal-status cross-tab. Massachusetts's 119 preserved 1754 town returns total 2,720 enslaved adults aged 16+. Bowditch gives an alternative 2,570 adult count and derives 3,623 total; an 1890 history reports 4,489 for 1754, a conflicting figure also used for 1654. The New England total conflicts with Lindert–Williamson and is not forced back to it.",
   occupation:"1774 occupational mix among free household heads",occupationNote:"Published household-head shares are not total labor-force shares.",
   derived:"Matched-year approximate nominal personal income",derivedNote:"Computed only where regional population and per-capita income share a benchmark year. This is personal income, not GDP.",
   gdp:"Historical GDP benchmark backcast (comparison series)",gdpNote:"Mechanical backcast from the c.1774 real-GDP-per-capita benchmark using an assumed 0.6% annual trend. It is not an observed annual GDP series and is not the primary 13-colony sectoral value-added model shown below.",
   laborModel:"Integrated labor-force reconstruction, 1650–1774",laborModelNote:"Low/base/high scenarios. Regional population and labor-force totals use Lindert–Williamson benchmarks, but colony-specific census evidence overrides the regional enslaved-population allocation. Connecticut 1774 and Massachusetts 1754 are now explicit anchors/bounds; the New England residual is reported rather than suppressed. Unobserved colonies still use race-weighted proxies. Sex participation and sector mapping remain assumptions.",
   labor:"1774 labor-force and income benchmark",laborNote:"Lindert–Williamson Table 1. Free and total labor force are distinguished; enslaved population and labor force are shown separately.",
   year:"Year",region:"Region",population:"Population",incomePerPerson:"Income per person",unit:"Unit",className:"Class",derivedIncome:"Derived income (million GBP)",geography:"Geography",under16:"Under 16",free:"Non-enslaved population",enslaved:"Enslaved population",laborForce:"Labor force",low:"Low",base:"Base",high:"High",freeLF:"Non-enslaved labor force",ensLF:"Enslaved labor force",maleLF:"Male labor force (model)",femaleLF:"Female labor force (model)",ag:"Agriculture workers",craft:"Craft/manufacturing",trade:"Trade/services"
  }:{
   population:"植民地期の地域別人口推計",populationNote:"HSUS Series Z 1–19の植民地別推計を地域集計した10年刻みの歴史的ベンチマークであり、年次観測ではない。",
   income:"地域別1人当たり所得ベンチマーク",incomeNote:"Lindert–Williamson Table 7。名目ポンド建ての1人当たり所得であり、GDPではない。",
   age:"年齢構成ベンチマーク",ageNote:"16歳未満人口の比率。New Yorkの値は植民地単位の観測であり地域平均ではない。1774年の地域値は公表要約または明示的な代理値である。",
   race:"植民地別の人種人口ベンチマーク",raceNote:"HSUS Series Z 1–19の1680・1720・1740・1750年と1770年の公表推計。White人口はWhite-and-Negro合計からNegro人口を差し引いた導出値。人種区分は法的身分を示さない。",
   ageSex:"年齢・性別・人種・法的身分の原表セル",ageSexNote:"HSUS Series Z 24–132。年齢区分は原表どおり保持。多くの国勢調査は法的身分を記録していないが、Maryland 1755年は明示的に区分する。",
   status:"植民地別の法的身分・人口調査史料",statusNote:"Marylandは1704・1755年の法的身分アンカーを使う。Connecticutの1774年調査は歴史研究の解釈で奴隷人口5,098人とされる一方、HSUSの人種区分Negroは5,101人である。3人差を保持し、いずれも法的身分の直接クロス表とは扱わない。Massachusettsの1754年保存返答は119町合計2,720人（16歳以上）である。Bowditchの代替集計は2,570人、年齢構成を適用した総数推計は3,623人であり、1890年の史書は1754年に4,489人と記すが、1654年の推計値とも重なる史料競合である。New England合計はLindert–Williamson地域値と不一致のまま保持する。",
   occupation:"1774年の自由世帯主の職業構成",occupationNote:"公表値の分母は自由世帯主であり、総労働力の産業構成ではない。",
   derived:"一致年データから算出した名目個人所得の近似値",derivedNote:"地域別人口と1人当たり所得が同じ基準年で一致する場合のみ計算。GDPではない。",
   gdp:"歴史的GDPベンチマークの遡及系列（比較用）",gdpNote:"1774年頃の実質GDP per capitaベンチマークから、年率0.6%という仮定で機械的に遡及した系列である。各年の実測GDPではなく、下段の13植民地・部門別付加価値モデルとは別の比較用系列である。",
   laborModel:"植民地期の労働力統合モデル（1650〜1774年）",laborModelNote:"低位・基準・高位シナリオ。地域別人口・労働力にはLindert–Williamsonのベンチマークを使うが、植民地別調査資料がある場合は地域配分より優先する。Connecticut 1774年とMassachusetts 1754年を反映した結果、New Englandの地域残差は不一致として表示する。未観測植民地には黒人人口ウェイトの代理推計が残る。性別参加率と部門構成には仮定がある。",
   labor:"1774年の労働力・所得ベンチマーク",laborNote:"Lindert–Williamson Table 1。自由労働力と総労働力を区別し、奴隷化された人口・労働力を別表示する。",
   year:"年",region:"地域",population:"人口",incomePerPerson:"1人当たり所得",unit:"単位",className:"区分",derivedIncome:"推計所得（百万ポンド）",geography:"地理単位",under16:"16歳未満",free:"非奴隷人口",enslaved:"奴隷人口",laborForce:"労働力",low:"低位",base:"基準",high:"高位",freeLF:"非奴隷労働力",ensLF:"奴隷労働力",maleLF:"男性労働力（モデル）",femaleLF:"女性労働力（モデル）",ag:"農業従事者",craft:"工芸・製造業",trade:"商業・サービス"
  };
  root.innerHTML='<div class="colonial-section"><h3>'+L.gdp+'</h3><p class="muted">'+L.gdpNote+'</p>'+table([L.year,L.population,'Real GDP per capita (2003 USD)','Real GDP (2003 USD)',L.className],gdpRows)+'</div>'+
   '<div class="colonial-section"><h3>'+L.population+'</h3><p class="muted">'+L.populationNote+'</p>'+table([L.year,...regions],popRows)+'</div>'+
   '<div class="colonial-section"><h3>'+L.income+'</h3><p class="muted">'+L.incomeNote+'</p>'+table([L.year,L.region,L.incomePerPerson,L.unit,L.className],incRows)+'</div>'+
   '<div class="colonial-section"><h3>'+L.age+'</h3><p class="muted">'+L.ageNote+'</p>'+table([L.year,L.geography,L.region,L.under16,L.className],ageRows)+'</div>'+
   '<div class="colonial-section"><h3>'+L.race+'</h3><p class="muted">'+L.raceNote+'</p>'+table([L.year,L.region,'White (derived)','Negro (source)','Combined total','Negro share'],raceRows)+'</div>'+
   '<div class="colonial-section"><h3>'+L.ageSex+'</h3><p class="muted">'+L.ageSexNote+'</p>'+table([L.year,L.region,'Race/descent','Legal status','Original age category','Sex',L.population],ageSexRows)+'</div>'+
   '<div class="colonial-section"><h3>'+L.status+'</h3><p class="muted">'+L.statusNote+'</p>'+table([L.year,L.region,'Race/descent','Legal status',L.population,L.className],statusRows)+'</div>'+
   '<div class="colonial-section"><h3>'+(en?"Colony-level legal-status reconstruction":"植民地別の法的身分推計")+'</h3><p class="muted">'+(en?"Base-scenario snapshots. 1704/1755 Maryland anchors, 1750/1770 colony estimates and 1774 extrapolations are distinguished in the downloadable series.":"基準シナリオの主要年。Maryland 1704・1755年のアンカー、1750・1770年の植民地別推計、1774年への外挿を区別している。")+'</p>'+table([L.year,en?"Colony":"植民地",L.region,L.population,"Enslaved","Non-enslaved","Enslaved share","Evidence class",en?"Direct legal-status cross-tab":"法的身分の直接クロス表",en?"Census anchor":"植民地調査アンカー",en?"Adult lower bound":"成人下限","Source IDs"],colonyStatusRows)+'</div>'+
   '<div class="colonial-section"><h3>'+(en?"Colony-level published and archival anchors":"植民地別の公表推計・史料アンカー")+'</h3>'+table([L.year,"Colony","Count type","Count","Population denominator","Estimate class","Source ID","Notes"],colonyEvidenceRows)+'</div>'+
   '<div class="colonial-section"><h3>'+(en?"1774 legal-status reconciliation":"1774年法的身分推計の照合")+'</h3><p class="muted">'+(en?"Lindert–Williamson's regional enslaved-population residual is shown as a comparison, not imposed as a hard constraint.":"Lindert–Williamsonの地域別奴隷人口残差は比較値として表示し、強制的な較正条件にはしていない。")+'</p>'+table([L.year,L.region,"Colony model","LW regional anchor","Difference","Benchmark conflict","Black population 1774","Enslaved / Black","Colony share","LW share"],reconciliationRows)+'</div>'+
   '<div class="colonial-section"><h3>'+(en?"Archival record inventory":"税簿・農園会計・港湾記録の史料台帳")+'</h3>'+table(["Record ID","Colony/port","Record type","Coverage","Archive","Collection","Variables","Model use","Access status","Limitations"],archiveRows)+'</div>'+
   '<div class="colonial-section"><h3>'+(en?"Chesapeake port and slave-trade flow evidence":"Chesapeakeの港湾・奴隷貿易フロー史料")+'</h3>'+table(["Period","Geography","Flow type","Voyages","Disembarked","Model use","Notes"],tradeRows)+'</div>'+
   '<div class="colonial-section"><h3>'+(en?"Tithable and tax-list observations":"tithables・税簿の観測値")+'</h3><p class="muted">'+(en?"Taxable units are not total population or enslaved-only counts; rules vary by jurisdiction and date.":"課税対象者数は総人口でも奴隷人口のみでもない。対象年齢・性別・身分の規則は地域・時期により異なる。")+'</p>'+table(["Year","Geography","Locality","Colony","Taxables/tithables","Population estimate","Record type","Definition/coverage","Use"],tithableRows)+'</div>'+
   '<div class="colonial-section"><h3>'+(en?"Estate-size distribution of enslaved holdings":"奴隷保有農園の規模別分布")+'</h3><p class="muted">'+(en?"County-level evidence is used to validate plantation scale and concentration, not to infer colony-wide totals.":"郡単位の史料を農園規模・集中度の検証に用いる。植民地全体の人口推計には外挿しない。")+'</p>'+table(["Year","Geography","Colony","Estate size","Estates","Enslaved persons","Use","Notes"],estateRows)+'</div>'+
   '<div class="colonial-section"><h3>'+L.occupation+'</h3><p class="muted">'+L.occupationNote+'</p>'+table([L.year,L.region,'Occupation group','Share'],occupationRows)+'</div>'+
   '<div class="colonial-section"><h3>'+L.derived+'</h3><p class="muted">'+L.derivedNote+'</p>'+table([L.year,L.region,L.population,L.incomePerPerson,L.derivedIncome],panelRows)+'</div>'+
   '<div class="colonial-section"><h3>'+L.laborModel+'</h3><p class="muted">'+L.laborModelNote+'</p>'+table([L.year,L.region,L.low+" LF",L.base+" LF",L.high+" LF",L.free,L.enslaved,L.freeLF,L.ensLF,L.maleLF,L.femaleLF,L.ag,L.craft,L.trade],laborRows)+'</div>'+
   '<div class="colonial-section"><h3>'+L.labor+'</h3><p class="muted">'+L.laborNote+'</p>'+table([L.region,"Free labor force","Total labor force","Enslaved labor force","Gross income (USD millions)","Enslaved population",L.population],labRows)+'</div>'+
   '<p class="status">'+(en?"Colonial data loaded: ":"植民地データを読み込みました： ")+pop.length+(en?" regional population rows / ":" 地域別人口行／")+inc.length+(en?" income benchmarks / ":" 所得ベンチマーク／")+laborModel.length+(en?" integrated labor rows / ":" 統合労働力行／")+colonyStatus.length+(en?" colony-level legal-status rows.":" 植民地別法的身分行。")+'</p>';
 }catch(e){root.innerHTML='<p class="status">'+(en?"Could not load colonial data: ":"植民地データを読み込めませんでした: ")+e.message+'</p>';}
}
loadColonialData();
