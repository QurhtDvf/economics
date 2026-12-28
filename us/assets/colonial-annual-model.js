async function loadColonialAnnualModel(){
 const root=document.querySelector("#colonial-annual-model");if(!root)return;
 const en=document.documentElement.lang==="en",base=en?"../data/":"./data/";
 const read=async f=>{const r=await fetch(base+f);if(!r.ok)throw Error("Missing "+f);return r.text();};
 const parse=t=>{const lines=t.trim().split(/\r?\n/);const row=line=>{const a=[];let v="",q=false;for(let i=0;i<line.length;i++){const c=line[i];if(c==='"'){if(q&&line[i+1]==='"'){v+='"';i++;}else q=!q;}else if(c===","&&!q){a.push(v);v="";}else v+=c;}a.push(v);return a;};return {head:row(lines[0]),rows:lines.slice(1).map(row)};};
 try{
  const [popText,colText,natText]=await Promise.all([read("colonial_population_status_reconstruction.csv"),read("colonial_13_colony_sectoral_accounts.csv"),read("colonial_13_colony_national_gdp.csv")]);
  const pop=parse(popText),col=parse(colText),nat=parse(natText),years=[...new Set(nat.rows.map(r=>r[0]))];
  const fmt=n=>n===""||n==null?"—":Number(n).toLocaleString(en?"en-US":"ja-JP",{maximumFractionDigits:0});
  const P=en?{title:"Annual colonial economic reconstruction",note:"GDP is built from colony-level value added in agriculture, manufacturing, trade, and other services. Population and legal status inform labor supply only; they are not multiplied by per-capita GDP. Colony structure, productivity, and intermediate-input ratios remain explicit calibration assumptions. Value added is labor input times assumed productivity; gross output is back-calculated from value added and the intermediate-input ratio, not independently observed commodity output. Blank colony-years mean no separately supported allocation, not zero output.",year:"Year",scenario:"Scenario",base:"Base",low:"Low",high:"High",colony:"Colony",region:"Region",population:"Population context",labor:"Labor input",ag:"Agriculture VA",man:"Manufacturing VA",trade:"Trade VA",other:"Other services VA",gdp:"GDP (value added)",coverage:"Colonies estimated",total:"National GDP by sector",gross:"Gross output",inputs:"Intermediate inputs",va:"Value added",missing:"not separately estimated"}:
  {title:"植民地別・年次経済復元",note:"GDPは農業・製造業・交易・その他サービスの植民地別付加価値を合計する。人口・法的身分は労働供給の推計にのみ使い、一人当たりGDPを掛けていない。植民地別の部門構成、生産性、中間投入率は明示的な較正仮定である。植民地別の空欄は別個の推計を支える資料がないことを示し、産出ゼロを意味しない。",year:"年",scenario:"シナリオ",base:"基準",low:"低位",high:"高位",colony:"植民地",region:"地域",population:"人口（参考）",labor:"労働投入",ag:"農業VA",man:"製造業VA",trade:"交易VA",other:"その他サービスVA",gdp:"GDP（付加価値）",coverage:"推計対象植民地数",total:"全国部門別GDP",gross:"総産出",inputs:"中間投入",va:"付加価値",missing:"個別推計なし"};
  root.innerHTML='<div class="colonial-section"><h3>'+P.title+'</h3><p class="muted">'+P.note+'</p><div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center"><label>'+P.year+' <select id="colony-gdp-year">'+years.map(y=>'<option>'+y+'</option>').join("")+'</select></label><label>'+P.scenario+' <select id="colony-gdp-scenario"><option value="base">'+P.base+'</option><option value="low">'+P.low+'</option><option value="high">'+P.high+'</option></select></label></div><h3>'+P.total+'</h3><div id="colony-national-sector-table" class="table-scroll"></div><h3>'+P.colony+'</h3><div id="colony-sector-table" class="table-scroll"></div></div>';
  const draw=()=>{const y=document.querySelector("#colony-gdp-year").value,s=document.querySelector("#colony-gdp-scenario").value;
   const nr=nat.rows.find(r=>r[0]===y&&r[1]===s);
   const nh=[P.coverage,P.ag+" "+P.va,P.man+" "+P.va,P.trade+" "+P.va,P.other+" "+P.va,P.gdp];
   document.querySelector("#colony-national-sector-table").innerHTML='<table><thead><tr>'+nh.map(x=>'<th>'+x+'</th>').join("")+'</tr></thead><tbody><tr><td>'+nr[3]+'/13</td><td>'+fmt(nr[7])+'</td><td>'+fmt(nr[10])+'</td><td>'+fmt(nr[13])+'</td><td>'+fmt(nr[16])+'</td><td><b>'+fmt(nr[19])+'</b></td></tr></tbody></table>';
   const rows=col.rows.filter(r=>r[0]===y&&r[3]===s);
   const heads=[P.colony,P.region,P.population,P.labor,P.ag,P.man,P.trade,P.other,P.gdp];
   document.querySelector("#colony-sector-table").innerHTML='<table><thead><tr>'+heads.map(x=>'<th>'+x+'</th>').join("")+'</tr></thead><tbody>'+rows.map(r=>'<tr><td>'+r[1]+'</td><td>'+r[2]+'</td><td>'+fmt(r[4])+'</td><td>'+fmt(r[6])+'</td><td>'+fmt(r[10])+'</td><td>'+fmt(r[16])+'</td><td>'+fmt(r[22])+'</td><td>'+fmt(r[28])+'</td><td><b>'+fmt(r[33])+'</b></td></tr>').join("")+'</tbody></table>';
  };
  document.querySelector("#colony-gdp-year").value="1774";document.querySelector("#colony-gdp-year").addEventListener("change",draw);document.querySelector("#colony-gdp-scenario").addEventListener("change",draw);draw();
 }catch(e){root.textContent=(en?"Could not load colony accounts: ":"植民地別勘定を読み込めませんでした: ")+e.message;}
}
loadColonialAnnualModel();
