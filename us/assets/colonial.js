async function loadColonialData(){
 const root=document.querySelector("#colonial-data");
 if(!root)return;
 const parse=text=>{
  const lines=text.trim().split(/\r?\n/); const rows=[];
  for(const line of lines.slice(1)){
   const out=[];let value="",quoted=false;
   for(let i=0;i<line.length;i++){const ch=line[i];if(ch==='"'){if(quoted&&line[i+1]==='"'){value+='"';i++;}else quoted=!quoted;}else if(ch===","&&!quoted){out.push(value);value="";}else value+=ch;}
   out.push(value);rows.push(out);
  }return rows;
 };
 const fetchRows=async path=>{const r=await fetch(path);if(!r.ok)throw Error("Missing "+path);return parse(await r.text());};
 const fmt=n=>n===""||n==null?"—":Number(n).toLocaleString(undefined,{maximumFractionDigits:2});
 const table=(headers,rows)=>'<div class="table-scroll"><table><thead><tr>'+headers.map(x=>'<th>'+x+'</th>').join("")+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>';
 try{
  const [pop,inc,lab]=await Promise.all([
   fetchRows("./data/colonial_population_by_region.csv"),
   fetchRows("./data/colonial_income_per_capita.csv"),
   fetchRows("./data/colonial_labor_income_1774.csv")
  ]);
  const years=[...new Set(pop.map(r=>r[0]))].sort((a,b)=>+a-+b);
  const regions=["New England","Middle Colonies","Upper South","Lower South"];
  const pmap=new Map(pop.map(r=>[r[0]+"|"+r[1],r[2]]));
  const popRows=years.map(y=>[y,...regions.map(reg=>fmt(pmap.get(y+"|"+reg)))]);
  const incRows=inc.map(r=>[r[0],r[1],fmt(r[3]),"£ sterling/person","Historical benchmark"]);
  const labRows=lab.map(r=>[r[1],fmt(r[2]),fmt(r[3]),fmt(r[8]),fmt(r[10])]);
  root.innerHTML='<div class="colonial-section"><h3>植民地期の地域別人口推計</h3><p class="muted">Historical Statistics of the United States Series Z 1–19の植民地別推計を本プロジェクトで地域集計。年次データではなく10年刻みの歴史的推計値である。空欄は資料上の未掲載でありゼロではない。</p>'+table(["年","New England","Middle Colonies","Upper South","Lower South"],popRows)+'</div>'+
   '<div class="colonial-section"><h3>地域別1人当たり所得ベンチマーク</h3><p class="muted">Lindert–Williamson Table 7。名目ポンド建ての期間ベンチマークであり、年次GDPや実質所得系列ではない。</p>'+table(["基準年","地域","所得","単位","区分"],incRows)+'</div>'+
   '<div class="colonial-section"><h3>1774年の労働力・所得ベンチマーク</h3><p class="muted">Lindert–Williamson Table 1。自由労働力と総労働力を区別。奴隷の retained earnings は別項目であり、自由労働者の賃金と同一視しない。</p>'+table(["地域","自由労働力","総労働力","総所得（百万ドル）","人口"],labRows)+'</div>'+
   '<p class="status">植民地データを読み込みました：人口 '+pop.length+' 地域年レコード／所得 '+inc.length+' ベンチマーク／労働力 '+lab.length+' 地域レコード。</p>';
 }catch(e){root.innerHTML='<p class="status">植民地データを読み込めませんでした: '+e.message+'</p>';}
}
loadColonialData();
