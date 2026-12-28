const baseUrl = new URL("../data/derived/", document.currentScript.src);
const definitions = {
 gdp_index:["実質GDP指数","指数（2025年=100）","Real GDP index","Index (2025=100)"],
 capital:["純資本ストック","指数（2025年GDP=100基準）","Net capital stock","Index (2025 GDP=100)"],
 investment:["総投資","GDP指数相当","Gross investment","GDP-index units"],
 investment_share:["投資率","%","Investment share","%"],
 consumption:["民間消費","GDP指数相当","Consumption","GDP-index units"],
 government:["政府支出","GDP指数相当","Government spending","GDP-index units"],
 labour:["有効労働","指数","Effective labour","Index"],
 population_index:["人口指数","2025年=100","Population index","2025=100"],
 tfp:["全要素生産性","指数","Total factor productivity","Index"],
 inflation:["インフレ率","%","Inflation","%"],
 policy_rate:["政策金利","%","Policy rate","%"],
 debt_to_gdp:["政府債務比率","%","Public debt / GDP","%"]
};
let modelRows=[],activeKey="gdp_index";
const NS="http://www.w3.org/2000/svg",W=1100,H=430,L=92,R=35,T=28,B=76;
const svgEl=(name,attrs,text)=>{const n=document.createElementNS(NS,name);Object.entries(attrs||{}).forEach(([k,v])=>n.setAttribute(k,String(v)));if(text!==undefined)n.textContent=text;return n;};
function label(key,en){return definitions[key]?.[en?2:0]||key;}
function unit(key,en){return definitions[key]?.[en?3:1]||"";}
function formatValue(key,value){if(["investment_share","inflation","policy_rate","debt_to_gdp"].includes(key))return (Number(value)*100).toFixed(2)+"%";return Number(value).toFixed(2);}
async function loadModel(){
 for(const file of ["baseline_historical_calibrated.json","baseline.json"]){try{const r=await fetch(new URL(file,baseUrl));if(r.ok)return await r.json();}catch(e){}}
 throw new Error("No generated model output");
}
function drawChart(){
 const svg=document.querySelector("#chart");if(!svg||!modelRows.length)return;
 const en=document.documentElement.lang==="en",values=modelRows.map(r=>Number(r[activeKey])).filter(Number.isFinite);
 if(!values.length)return;
 let lo=Math.min(...values),hi=Math.max(...values);if(lo===hi){lo-=Math.abs(lo*.05)||1;hi+=Math.abs(hi*.05)||1;}
 const first=Number(modelRows[0].year),last=Number(modelRows[modelRows.length-1].year);
 const x=i=>L+i/Math.max(1,modelRows.length-1)*(W-L-R),y=v=>T+(hi-v)/(hi-lo)*(H-T-B);
 svg.setAttribute("viewBox","0 0 "+W+" "+H);svg.replaceChildren();
 svg.append(svgEl("title",{},label(activeKey,en)+" "+first+"–"+last));
 const grid=svgEl("g",{stroke:"#e3e9ef","stroke-width":"1"}),labels=svgEl("g",{fill:"#425466","font-size":"14","font-family":"system-ui,sans-serif"});
 for(let i=0;i<=5;i++){const v=lo+(hi-lo)*i/5,yy=y(v);grid.append(svgEl("line",{x1:L,y1:yy,x2:W-R,y2:yy}));labels.append(svgEl("text",{x:L-12,y:yy+5,"text-anchor":"end"},formatValue(activeKey,v)));}
 const ticks=Math.min(8,modelRows.length);
 for(let i=0;i<ticks;i++){const idx=Math.round(i*(modelRows.length-1)/Math.max(1,ticks-1)),xx=x(idx);grid.append(svgEl("line",{x1:xx,y1:T,x2:xx,y2:H-B,stroke:"#edf1f4"}));labels.append(svgEl("text",{x:xx,y:H-B+24,"text-anchor":"middle"},String(modelRows[idx].year)));}
 svg.append(grid);
 const d=modelRows.map((row,i)=>(i?"L":"M")+x(i).toFixed(2)+","+y(Number(row[activeKey])).toFixed(2)).join(" ");
 svg.append(svgEl("path",{d:d,fill:"none",stroke:"#236b82","stroke-width":"3","stroke-linejoin":"round","stroke-linecap":"round"}));
 const points=svgEl("g",{fill:"#fff",stroke:"#236b82","stroke-width":"2"});
 modelRows.forEach((row,i)=>{const c=svgEl("circle",{cx:x(i),cy:y(Number(row[activeKey])),r:4});c.append(svgEl("title",{},row.year+": "+formatValue(activeKey,row[activeKey])));points.append(c);});
 svg.append(points,labels);
 svg.append(svgEl("text",{x:(L+W-R)/2,y:H-12,"text-anchor":"middle","font-size":"15","font-family":"system-ui,sans-serif",fill:"#25384a"},en?"Year":"年"));
 svg.append(svgEl("text",{x:18,y:(T+H-B)/2,transform:"rotate(-90 18 "+((T+H-B)/2)+")","text-anchor":"middle","font-size":"14","font-family":"system-ui,sans-serif",fill:"#25384a"},unit(activeKey,en)));
 const tip=document.querySelector("#chart-point");
 svg.onmousemove=event=>{const rect=svg.getBoundingClientRect(),px=(event.clientX-rect.left)/rect.width*W,idx=Math.max(0,Math.min(modelRows.length-1,Math.round((px-L)/(W-L-R)*(modelRows.length-1)))),row=modelRows[idx];if(tip)tip.textContent=row.year+" | "+label(activeKey,en)+": "+formatValue(activeKey,row[activeKey]);};
}
function renderAnnualTable(){
 const body=document.querySelector("#annual-data");if(!body)return;
 const en=document.documentElement.lang==="en";
 body.innerHTML=modelRows.map(r=>"<tr><td>"+r.year+"</td><td>"+formatValue("gdp_index",r.gdp_index)+"</td><td>"+formatValue("capital",r.capital)+"</td><td>"+formatValue("investment",r.investment)+"</td><td>"+formatValue("population_index",r.population_index)+"</td></tr>").join("");
 const title=document.querySelector("#annual-table-title");if(title)title.textContent=(en?"Annual model values (":"年次モデル値（")+modelRows[0].year+"–"+modelRows[modelRows.length-1].year+")";
}
async function init(){
 const status=document.querySelector("#status"),en=document.documentElement.lang==="en";
 try{
  const data=await loadModel();
  modelRows=(data.series||[]).filter(r=>Number.isFinite(Number(r.year))&&Number.isFinite(Number(r.gdp_index)));
  if(!modelRows.length)throw new Error("No annual model rows");
  const years=modelRows.map(r=>Number(r.year));
  status.textContent=data.calibration_source==="historical"?(en?"Historical-data calibration loaded. Annual model path: ":"歴史データ較正を読み込みました。年次モデル経路：")+years[0]+"–"+years[years.length-1]:(en?"Baseline calibration loaded; historical calibration pending. Annual model path: ":"基準較正を読み込みました。歴史較正は未完了です。年次モデル経路：")+years[0]+"–"+years[years.length-1];
  document.querySelector("#terminal").textContent=Number(modelRows[modelRows.length-1].gdp_index).toFixed(2);
  const selector=document.querySelector("#series-select");if(selector)selector.addEventListener("change",()=>{activeKey=selector.value;drawChart();});
  renderAnnualTable();drawChart();window.addEventListener("resize",drawChart);
 }catch(error){status.textContent=en?"No generated model output. Run the UK historical-data workflow.":"計算結果が未生成です。英国歴史データ更新ワークフローを実行してください。";}
}
init();