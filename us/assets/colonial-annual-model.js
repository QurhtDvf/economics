async function loadColonialAnnualModel(){
 const root=document.querySelector("#colonial-annual-model"); if(!root)return;
 const en=document.documentElement.lang==="en",base=en?"../data/":"./data/";
 const read=async f=>{const r=await fetch(base+f);if(!r.ok)throw Error("Missing "+f);return r.text();};
 const parse=t=>{const lines=t.trim().split(/\r?\n/);return lines.slice(1).map(line=>{const a=[];let v="",q=false;for(let i=0;i<line.length;i++){const c=line[i];if(c==='"'){if(q&&line[i+1]==='"'){v+='"';i++;}else q=!q;}else if(c===","&&!q){a.push(v);v="";}else v+=c;}a.push(v);return a;});};
 try{
  const [st,lf,gd]=await Promise.all([read("colonial_population_status_reconstruction.csv"),read("colonial_labor_force_reconstruction.csv"),read("colonial_gdp_labor_model.csv")]);
  const status=parse(st),labor=parse(lf),gdp=parse(gd),years=[...new Set(status.map(r=>r[0]))].sort((a,b)=>+a-+b);
  const fmt=n=>n===""||n==null?"—":Number(n).toLocaleString(en?"en-US":"ja-JP",{maximumFractionDigits:0});
  const pct=n=>n===""||n==null?"—":(Number(n)*100).toFixed(1)+"%";
  const L=en?{title:"Annual population, legal status, labor, and GDP model",note:"Population is interpolated from colony-level HSUS decennial estimates and anchored to the 1774 regional social table. Race totals are shown only where historical benchmarks support them (1680–1750). Black/Negro is a race category, not legal status. Enslaved population before 1774 is a scenario estimate; free Black population is left blank unless directly observed. The occupation mix is a proxy derived from 1774 free household-head categories, not a measured labor-force sector distribution. GDP is a Cobb–Douglas scenario calibrated to the approximate 1774 benchmark, not an observed historical series.",year:"Year",scenario:"Scenario",base:"Base",low:"Low",high:"High",region:"Region",pop:"Population",black:"Black population (if supported)",ens:"Enslaved (model)",non:"Non-enslaved (model)",freeblack:"Free Black (observed)",lf:"Labor force",ag:"Agriculture workers",craft:"Craft/manufacturing",trade:"Trade/services",gdp:"Real GDP (2003 USD)",pc:"GDP per capita",tfp:"TFP index",capital:"Capital/land proxy"}:
  {title:"年次人口・法的身分・労働力・GDP統合モデル",note:"人口はHSUSの植民地別10年推計を年次補間し、1774年の地域別社会表に接続。人種別人口は史料ベンチマークのある1680～1750年のみ表示する。Black／Negroは人種区分であり法的身分ではない。1774年以前の奴隷人口はシナリオ推計、自由黒人人口は直接観測がない限り欠測とする。職業構成は1774年の自由世帯主区分から作った代理指標であり、労働力の実測産業構成ではない。GDPは1774年の概算ベンチマークに較正したCobb–Douglas型シナリオで、史料上の実測GDPではない。",year:"年",scenario:"シナリオ",base:"基準",low:"低位",high:"高位",region:"地域",pop:"総人口",black:"Black人口（史料対応時）",ens:"奴隷人口（モデル）",non:"非奴隷人口（モデル）",freeblack:"自由黒人人口（実測）",lf:"労働力",ag:"農業従事者",craft:"工芸・製造",trade:"商業・サービス",gdp:"実質GDP（2003年ドル）",pc:"一人当たりGDP",tfp:"TFP指数",capital:"資本・土地代理指数"};
  root.innerHTML='<div class="colonial-section"><h3>'+L.title+'</h3><p class="muted">'+L.note+'</p><div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center"><label>'+L.year+' <select id="annual-pop-year">'+years.map(y=>'<option>'+y+'</option>').join("")+'</select></label><label>'+L.scenario+' <select id="annual-pop-scenario"><option value="base">'+L.base+'</option><option value="low">'+L.low+'</option><option value="high">'+L.high+'</option></select></label></div><div id="annual-pop-table" class="table-scroll"></div><h3>'+L.gdp+'</h3><div id="annual-gdp-table" class="table-scroll"></div></div>';
  const draw=()=>{const y=document.querySelector("#annual-pop-year").value,s=document.querySelector("#annual-pop-scenario").value;
   const sr=status.filter(r=>r[0]===y&&r[2]===s),lr=labor.filter(r=>r[0]===y&&r[2]===s),gr=gdp.filter(r=>r[0]===y&&r[2]===s);
   const lh=[L.region,L.pop,L.black,L.ens,L.non,L.freeblack,L.lf,L.ag,L.craft,L.trade];
   const body=sr.map(r=>{const l=lr.find(x=>x[1]===r[1]);return '<tr><td>'+r[1]+'</td><td>'+fmt(r[3])+'</td><td>'+fmt(r[4])+'</td><td>'+fmt(r[5])+'</td><td>'+fmt(r[6])+'</td><td>'+fmt(r[7])+'</td><td>'+fmt(l?.[12])+'</td><td>'+fmt(l?.[18])+'</td><td>'+fmt(l?.[19])+'</td><td>'+fmt(l?.[20])+'</td></tr>';}).join("");
   document.querySelector("#annual-pop-table").innerHTML='<table><thead><tr>'+lh.map(x=>'<th>'+x+'</th>').join("")+'</tr></thead><tbody>'+body+'</tbody></table>';
   const gh=[L.region,L.gdp,L.pc,L.capital,L.tfp];
   document.querySelector("#annual-gdp-table").innerHTML='<table><thead><tr>'+gh.map(x=>'<th>'+x+'</th>').join("")+'</tr></thead><tbody>'+gr.map(r=>'<tr><td>'+r[1]+'</td><td>'+fmt(r[10])+'</td><td>'+fmt(r[11])+'</td><td>'+Number(r[6]).toFixed(3)+'</td><td>'+Number(r[7]).toFixed(3)+'</td></tr>').join("")+'</tbody></table>';
  };
  document.querySelector("#annual-pop-year").value="1774";document.querySelector("#annual-pop-year").addEventListener("change",draw);document.querySelector("#annual-pop-scenario").addEventListener("change",draw);draw();
 }catch(e){root.textContent=(en?"Could not load integrated model: ":"統合モデルを読み込めませんでした: ")+e.message;}
}
loadColonialAnnualModel();
