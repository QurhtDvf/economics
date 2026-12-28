async function loadColonialData(){
 const root=document.querySelector("#colonial-data");
 if(!root)return;
 const en=document.documentElement.lang==="en";
 const dataBase=en?"../data/":"./data/";
 const parse=text=>{
  const lines=text.trim().split(/\r?\n/); const rows=[];
  for(const line of lines.slice(1)){
   const out=[];let value="",quoted=false;
   for(let i=0;i<line.length;i++){const ch=line[i];if(ch==='"'){if(quoted&&line[i+1]==='"'){value+='"';i++;}else quoted=!quoted;}else if(ch===","&&!quoted){out.push(value);value="";}else value+=ch;}
   out.push(value);rows.push(out);
  }return rows;
 };
 const fetchRows=async path=>{const r=await fetch(dataBase+path);if(!r.ok)throw Error("Missing "+path);return parse(await r.text());};
 const fmt=n=>n===""||n==null?"—":Number(n).toLocaleString(undefined,{maximumFractionDigits:3});
 const table=(headers,rows)=>'<div class="table-scroll"><table><thead><tr>'+headers.map(x=>'<th>'+x+'</th>').join("")+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>';
 try{
  const [pop,inc,lab,panel,age,laborModel,gdp,ageSex,occupation,race]=await Promise.all([
   fetchRows("colonial_population_by_region.csv"),
   fetchRows("colonial_income_per_capita.csv"),
   fetchRows("colonial_labor_income_1774.csv"),
   fetchRows("colonial_regional_panel.csv"),
   fetchRows("colonial_age_structure.csv"),
   fetchRows("colonial_labor_force_reconstruction.csv"),
   fetchRows("colonial_gdp_reconstruction.csv"),
   fetchRows("colonial_age_sex_observations.csv"),
   fetchRows("colonial_occupation_mix_1774.csv"),
   fetchRows("colonial_population_by_race.csv")
  ]);
  const years=[...new Set(pop.map(r=>r[0]))].sort((a,b)=>+a-+b);
  const regions=["New England","Middle Colonies","Upper South","Lower South"];
  const pmap=new Map(pop.map(r=>[r[0]+"|"+r[1],r[2]]));
  const popRows=years.map(y=>[y,...regions.map(reg=>fmt(pmap.get(y+"|"+reg)))]);
  const incRows=inc.map(r=>[r[0],r[1],fmt(r[3]),"£ sterling/person",en?"Published benchmark":"歴史的ベンチマーク"]);
  const panelRows=panel.filter(r=>r[4]!=="").map(r=>[r[0],r[1],fmt(r[2]),fmt(r[3]),fmt(r[4])]);
  const labRows=lab.map(r=>[r[1],fmt(r[2]),fmt(r[3]),fmt(r[4]),fmt(r[9]),fmt(r[11]),fmt(r[12])]);
  const ageRows=age.map(r=>[r[0],r[1],r[2],fmt(r[4])+"%",en?"Published benchmark":"歴史的ベンチマーク"]);
  const gdpRows=gdp.map(r=>[r[0],fmt(r[1]),"$"+fmt(r[2]),"$"+fmt(r[3]),r[5]]);
  const ageSexRows=ageSex.map(r=>[r[0],r[1],r[2],r[3],r[4],fmt(r[5])]);
  const occupationRows=occupation.map(r=>[r[0],r[1],r[2],fmt(r[3])+"%"]);
  const raceRows=race.map(r=>[r[0],r[1],fmt(r[2]),fmt(r[3]),fmt(r[4]),fmt(r[5])+"%"]);
  const laborGroups=new Map();
  laborModel.forEach(r=>{const k=r[0]+"|"+r[1];if(!laborGroups.has(k))laborGroups.set(k,{});laborGroups.get(k)[r[2]]=r;});
  const laborRows=[...laborGroups.values()].map(v=>{const b=v.base,l=v.low,h=v.high;return [b[0],b[1],fmt(l[14]),fmt(b[14]),fmt(h[14]),fmt(b[10]),fmt(b[11]),(Number(b[17])*100).toFixed(1)+"%",(Number(b[18])*100).toFixed(1)+"%",(Number(b[19])*100).toFixed(1)+"%"];});
  const labels=en?{
   population:"Regional colonial population estimates",
   populationNote:"Aggregated from colony-level estimates in Historical Statistics of the United States Series Z 1–19. Decennial estimates, not annual observations. Blank cells mean unavailable source values, not zero.",
   income:"Regional income-per-capita benchmarks",
   incomeNote:"Lindert–Williamson Table 7. Nominal current pounds sterling per person; period benchmarks, not annual GDP or a real-income series.",
   age:"Age-structure benchmarks for labor reconstruction",
   race:"Colony-level race population benchmarks",
   raceNote:"HSUS Series Z 1–19; 1680, 1720, 1740, and 1750 only. White is derived from the combined White-and-Negro total less the Negro count. Race categories do not identify enslaved status.",
   ageSex:"Direct age/sex/race census cells",
   ageSexNote:"Selected original census cells from HSUS Series Z 24–132. Census years and age categories vary by colony; categories are preserved as printed, not harmonized.",
   occupation:"1774 occupational mix among free household heads",
   occupationNote:"Lindert–Williamson published regional shares. Denominator is free household heads, not total population or total labor force.",
   ageNote:"Under-16 population shares. New York values are colony-level observations, not regional averages. 1774 entries are regional/all-colonies summaries reported in the paper.",
   derived:"Matched-year approximate nominal personal income",
   derivedNote:"Computed only where regional population and per-capita income share the same benchmark year. This is personal income, not GDP; no annual interpolation.",
   gdp:"Colonial real GDP reconstruction",
   gdpNote:"Published c.1774 benchmark (about $1,430 per person in 2003 dollars) backcast at the published 0.6% annual compound rate and multiplied by decennial population. Historical benchmark/backcast, not an observed annual GDP series.",
   labor:"1774 labor-force and income benchmark",
   laborModel:"Modeled colonial labor force, 1650–1770",
   laborModelNote:"Low/base/high scenario estimates. Population totals are historical estimates; age structure, free/enslaved population split, labor participation, and occupational shares are explicit model assumptions. These are not observed labor-force counts; confidence is low. The 1774 South Atlantic participation rate is applied to both southern regions because the source does not split the labor-force benchmark.",
   laborNote:"Lindert–Williamson Table 1. Free and total labor force are distinguished. Enslaved population and labor force are shown separately; slave retained earnings are a separate income item.",
   year:"Year",region:"Region",populationCol:"Population",laborForceFree:"Free labor force",laborForceTotal:"Total labor force",laborForceEnslaved:"Enslaved labor force",enslavedPopulation:"Enslaved population",grossIncome:"Gross income (USD millions)",
   incomeValue:"Income per person",unit:"Unit",className:"Class",populationRows:" regional-year population records / ",incomeRows:" income benchmarks / ",laborRows:" labor-force region records.",derivedIncome:"Derived income (million GBP)",geography:"Geography",under16:"Under 16",low:"Low",base:"Base",high:"High",freePop:"Modeled free population",slavePop:"Modeled enslaved population",agriculture:"Agriculture",craft:"Craft/manufacturing",trade:"Trade/services"
  }:{
   population:"植民地期の地域別人口推計",
   populationNote:"Historical Statistics of the United States Series Z 1–19の植民地別推計を地域集計。年次データではなく10年刻みの歴史的推計値である。空欄は資料上の未掲載でありゼロではない。",
   income:"地域別1人当たり所得ベンチマーク",
   incomeNote:"Lindert–Williamson Table 7。名目ポンド建ての1人当たり所得であり、期間ベンチマークであって年次GDPや実質所得系列ではない。",
   age:"労働力再構成に用いる年齢構成ベンチマーク",
   race:"植民地別の人種人口ベンチマーク",
   raceNote:"HSUS Series Z 1–19。1680・1720・1740・1750年のみ。White人口はWhite-and-Negro合計からNegro人口を差し引いた導出値である。人種区分は奴隷／自由の法的身分を示さない。",
   ageSex:"植民地国勢調査の年齢・性別・人種別セル",
   ageSexNote:"HSUS Series Z 24–132から選択した原表の国勢調査セル。調査年・年齢区分は植民地ごとに異なるため、原表の区分を保持する。",
   occupation:"1774年の自由世帯主の職業構成",
   occupationNote:"Lindert–Williamsonの公表地域別構成比。分母は自由世帯主であり、総人口や総労働力ではない。",
   ageNote:"16歳未満人口の比率。New Yorkの値は植民地単位の観測であり地域平均ではない。1774年の値は論文に記載された地域・全植民地の要約値である。",
   derived:"一致年データから算出した名目個人所得の近似値",
   derivedNote:"地域別人口と1人当たり所得が同じ基準年で一致する場合のみ計算。GDPではなく、年次補間も行っていない。",
   gdp:"植民地期の実質GDP再構成",
   gdpNote:"1774年頃の公表ベンチマーク（2003年価格で1人当たり約1,430ドル）を、公表された年率0.6%で遡及し、10年刻み人口を乗じたもの。実測年次GDPではなく、歴史的ベンチマークと遡及推計である。",
   labor:"1774年の労働力・所得ベンチマーク",
   laborModel:"植民地期の労働力モデル推計（1650〜1770年）",
   laborModelNote:"低位・基準・高位のシナリオ推計。人口総数は歴史的推計値だが、年齢構成、自由人／奴隷人口の比率、労働参加率、職業構成は明示的なモデル仮定である。実測された労働力ではなく、信頼度は低い。1774年の原表は南部を一括しているため、South Atlanticの参加率をUpper SouthとLower Southの双方に適用している。",
   laborNote:"Lindert–Williamson Table 1。自由労働力と総労働力を区別。奴隷化された人口・労働力は別項目として表示し、奴隷のretained earningsも独立した所得項目として扱う。",
   year:"年",region:"地域",populationCol:"人口",laborForceFree:"自由労働力",laborForceTotal:"総労働力",laborForceEnslaved:"奴隷化された労働力",enslavedPopulation:"奴隷化された人口",grossIncome:"総所得（百万ドル）",
   incomeValue:"1人当たり所得",unit:"単位",className:"区分",populationRows:" 地域年レコード／所得 ",incomeRows:" ベンチマーク／労働力 ",laborRows:" 地域レコード。",derivedIncome:"推計所得（百万ポンド）",geography:"地理単位",under16:"16歳未満",low:"低位",base:"基準",high:"高位",freePop:"自由人口（モデル）",slavePop:"奴隷人口（モデル）",agriculture:"農業",craft:"手工業・製造業",trade:"商業・サービス"
  };
  root.innerHTML='<div class="colonial-section"><h3>'+labels.gdp+'</h3><p class="muted">'+labels.gdpNote+'</p>'+table([labels.year,labels.populationCol,'Real GDP per capita (2003 USD)','Real GDP (2003 USD)','Class'],gdpRows)+'</div>'+
   '<div class="colonial-section"><h3>'+labels.population+'</h3><p class="muted">'+labels.populationNote+'</p>'+table([labels.year,...regions],popRows)+'</div>'+
   '<div class="colonial-section"><h3>'+labels.income+'</h3><p class="muted">'+labels.incomeNote+'</p>'+table([labels.year,labels.region,labels.incomeValue,labels.unit,labels.className],incRows)+'</div>'+
   '<div class="colonial-section"><h3>'+labels.age+'</h3><p class="muted">'+labels.ageNote+'</p>'+table([labels.year,labels.geography,labels.region,labels.under16,labels.className],ageRows)+'</div>'+
   '<div class="colonial-section"><h3>'+labels.race+'</h3><p class="muted">'+labels.raceNote+'</p>'+table([labels.year,labels.region,'White (derived)','Negro (source)','Combined total','Negro share'],raceRows)+'</div>'+
   '<div class="colonial-section"><h3>'+labels.ageSex+'</h3><p class="muted">'+labels.ageSexNote+'</p>'+table([labels.year,labels.region,'Race/status category','Original age category','Sex',labels.populationCol],ageSexRows)+'</div>'+
   '<div class="colonial-section"><h3>'+labels.occupation+'</h3><p class="muted">'+labels.occupationNote+'</p>'+table([labels.year,labels.region,'Occupation group','Share'],occupationRows)+'</div>'+
   '<div class="colonial-section"><h3>'+labels.derived+'</h3><p class="muted">'+labels.derivedNote+'</p>'+table([labels.year,labels.region,labels.populationCol,labels.incomeValue,labels.derivedIncome],panelRows)+'</div>'+
   '<div class="colonial-section"><h3>'+labels.laborModel+'</h3><p class="muted">'+labels.laborModelNote+'</p>'+table([labels.year,labels.region,labels.low+" LF",labels.base+" LF",labels.high+" LF",labels.freePop,labels.slavePop,labels.agriculture,labels.craft,labels.trade],laborRows)+'</div>'+
   '<div class="colonial-section"><h3>'+labels.labor+'</h3><p class="muted">'+labels.laborNote+'</p>'+table([labels.region,labels.laborForceFree,labels.laborForceTotal,labels.laborForceEnslaved,labels.grossIncome,labels.enslavedPopulation,labels.populationCol],labRows)+'</div>'+
   '<p class="status">'+(en?"Colonial data loaded: ":"植民地データを読み込みました： ")+pop.length+labels.populationRows+inc.length+labels.incomeRows+lab.length+labels.laborRows+'</p>';
 }catch(e){root.innerHTML='<p class="status">'+(en?"Could not load colonial data: ":"植民地データを読み込めませんでした: ")+e.message+'</p>';}
}
loadColonialData();
