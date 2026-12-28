const fmt = (x, d=2) => Number.isFinite(x) ? x.toLocaleString(undefined,{maximumFractionDigits:d}) : "—";
const state = {data:[], series:"GDPHIST", growth:2, shock:0, horizon:10, range:"all"};
async function loadData(){
  const status=document.querySelector("#status");
  try{
    const dataBase=document.documentElement.lang==="en"?"../data/":"./data/";
    const r=await fetch(dataBase+"fred_observations.csv?v=dfcf657");
    if(!r.ok) throw new Error("FRED data file not yet generated. Run scripts/build_data.py.");
    const rows=(await r.text()).trim().split(/\r?\n/).slice(1).map(line=>{const [date,series,value]=line.split(",");return {date,year:+date.slice(0,4),series,value:+value};});
    state.data=rows.filter(x=>Number.isFinite(x.value));
    status.textContent="FRED data loaded · "+state.data.length.toLocaleString()+" observations";
    render();
  }catch(e){status.textContent=e.message;render();}
}
function latest(series){return state.data.filter(x=>x.series===series).at(-1);}
function drawChart(){
  const canvas=document.querySelector("#chart"),ctx=canvas.getContext("2d");
  const w=canvas.width=canvas.clientWidth*devicePixelRatio,h=canvas.height=330*devicePixelRatio;
  ctx.scale(devicePixelRatio,devicePixelRatio);
  const W=canvas.clientWidth,H=330,p={l:58,r:18,t:18,b:35};
  ctx.clearRect(0,0,W,H);
  const rows=state.data.filter(x=>x.series===state.series);
  if(!rows.length){ctx.fillText("No downloaded observations yet. Run the data update script.",p.l,70);return;}
  const annual=new Map();
  for(const x of rows){const a=annual.get(x.year)||[];a.push(x.value);annual.set(x.year,a);}
  const points=[...annual].map(([year,v])=>({year,value:v.reduce((a,b)=>a+b,0)/v.length})).sort((a,b)=>a.year-b.year);
  const recent=state.range==="recent"?points.slice(-45):points,base=recent.at(-1);
  if(!base)return;
  const forecast=Array.from({length:state.horizon+1},(_,i)=>({year:base.year+i,value:base.value*Math.pow(1+(state.growth+state.shock)/100,i)}));
  const all=[...recent,...forecast.slice(1)],logScale=state.series==="GDPHIST";
  const rawMin=Math.min(...all.map(x=>x.value))*0.94,rawMax=Math.max(...all.map(x=>x.value))*1.04;
  const min=logScale?Math.log(rawMin):rawMin,max=logScale?Math.log(rawMax):rawMax;
  const yValue=v=>logScale?Math.log(v):v;
  const X=i=>p.l+i*(W-p.l-p.r)/(all.length-1),Y=v=>p.t+(max-yValue(v))*(H-p.t-p.b)/(max-min||1);
  ctx.strokeStyle="#8885";ctx.fillStyle="currentColor";ctx.font="11px system-ui";
  for(let i=0;i<5;i++){const y=p.t+i*(H-p.t-p.b)/4;ctx.beginPath();ctx.moveTo(p.l,y);ctx.lineTo(W-p.r,y);ctx.stroke();const tick=max-i*(max-min)/4;ctx.fillText(fmt(logScale?Math.exp(tick):tick,logScale?0:1),4,y+4);}
  ctx.beginPath();recent.forEach((d,i)=>i?ctx.lineTo(X(i),Y(d.value)):ctx.moveTo(X(i),Y(d.value)));ctx.strokeStyle="#3478c8";ctx.lineWidth=2;ctx.stroke();
  ctx.setLineDash([5,4]);ctx.beginPath();forecast.forEach((d,i)=>i?ctx.lineTo(X(recent.length-1+i),Y(d.value)):ctx.moveTo(X(recent.length-1),Y(d.value)));ctx.strokeStyle="#d18b35";ctx.lineWidth=2;ctx.stroke();ctx.setLineDash([]);
  ctx.fillStyle="currentColor";ctx.fillText(String(recent[0].year),p.l,H-8);ctx.fillText(String(base.year),X(recent.length-1)-12,H-8);ctx.fillText(String(forecast.at(-1).year),W-p.r-32,H-8);
}
function render(){
  const gdp=latest("GDPC1"),cpi=latest("CPIAUCSL"),un=latest("UNRATE"),rate=latest("FEDFUNDS"),pop=latest("B230RC0A052NBEA");
  document.querySelector("#gdp").textContent=gdp?fmt(gdp.value,1)+" bn 2017 USD":"—";
  if(gdp){const month=+gdp.date.slice(5,7),quarter=Math.floor((month-1)/3)+1;document.querySelector("#latest-date").textContent=gdp.year+" Q"+quarter+" · quarterly SAAR";}else{document.querySelector("#latest-date").textContent="";}
  document.querySelector("#cpi").textContent=cpi?fmt(cpi.value,1):"—";
  document.querySelector("#unrate").textContent=un?fmt(un.value,1)+"%":"—";
  document.querySelector("#rate").textContent=rate?fmt(rate.value,2)+"%":"—";
  document.querySelector("#population").textContent=pop?fmt(pop.value/1000,2)+" million":"—";
  document.querySelector("#growth-value").textContent=state.growth.toFixed(1)+"%";
  document.querySelector("#shock-value").textContent=state.shock.toFixed(1)+" pp";
  document.querySelector("#horizon-value").textContent=state.horizon+" years";
  drawChart();
}
document.querySelector("#series").addEventListener("change",e=>{state.series=e.target.value;render();});
for(const [id,key] of [["growth","growth"],["shock","shock"],["horizon","horizon"]]){
  document.querySelector("#"+id).addEventListener("input",e=>{state[key]=+e.target.value;render();});
}
loadData();
