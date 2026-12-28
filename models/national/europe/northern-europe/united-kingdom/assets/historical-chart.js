(() => {
  const ja = document.documentElement.lang === "ja";
  const svg = document.querySelector("#historical-gdp-chart");
  const select = document.querySelector("#historical-gdp-series");
  const note = document.querySelector("#historical-gdp-note");
  const point = document.querySelector("#historical-gdp-point");
  if (!svg || !select) return;
  const dataURL = new URL("../data/historical/historical_gdp_series.json", document.currentScript.src);
  const NS = "http://www.w3.org/2000/svg", W=1100,H=430,L=92,R=35,T=28,B=76;
  let payload=null, rows=[];
  const el=(name,attrs,text)=>{const n=document.createElementNS(NS,name);Object.entries(attrs||{}).forEach(([k,v])=>n.setAttribute(k,String(v)));if(text!==undefined)n.textContent=text;return n;};
  const fmt=n=>Number(n).toLocaleString(ja?"ja-JP":"en-GB",{maximumFractionDigits:2});
  function render(){
    if(!payload)return;
    const key=select.value;
    rows=key==="real_gdp_index"?payload.real_gdp_index:payload.nominal_english_gdp_million_gbp;
    if(!rows||rows.length<2){note.textContent=ja?"表示可能な年次データがありません。":"No annual observations are available.";return;}
    const values=rows.map(d=>Number(d.value)).filter(Number.isFinite),max=Math.max(...values),ymax=max*1.08;
    const first=rows[0].year,last=rows[rows.length-1].year;
    const x=yr=>L+(yr-first)/(last-first)*(W-L-R),y=v=>T+(ymax-v)/ymax*(H-T-B);
    svg.setAttribute("viewBox","0 0 "+W+" "+H);svg.replaceChildren();
    svg.append(el("title",{},key==="real_gdp_index"?(ja?"英国実質GDP指数、1270～2025年":"UK real GDP index, 1270–2025"):(ja?"イングランド名目GDP、1086～2016年":"Nominal GDP of England, 1086–2016")));
    const grid=el("g",{stroke:"#e3e9ef","stroke-width":"1"}),labels=el("g",{fill:"#425466","font-size":"14","font-family":"system-ui,sans-serif"});
    for(let i=0;i<=5;i++){const v=ymax*i/5,yy=y(v);grid.append(el("line",{x1:L,y1:yy,x2:W-R,y2:yy}));labels.append(el("text",{x:L-12,y:yy+5,"text-anchor":"end"},key==="real_gdp_index"?fmt(v):fmt(v/1000)+"k"));}
    const years=key==="real_gdp_index"?[1270,1300,1400,1500,1600,1700,1800,1900,2000,2025]:[1086,1200,1300,1400,1500,1600,1700,1800,1900,2000,2016];
    years.filter(yr=>yr>=first&&yr<=last).forEach(yr=>{const xx=x(yr);grid.append(el("line",{x1:xx,y1:T,x2:xx,y2:H-B,stroke:"#edf1f4"}));labels.append(el("text",{x:xx,y:H-B+24,"text-anchor":"middle"},String(yr)));});
    svg.append(grid);
    const d=rows.map((r,i)=>(i?"L":"M")+x(r.year).toFixed(2)+","+y(Number(r.value)).toFixed(2)).join(" ");
    svg.append(el("path",{d:d,fill:"none",stroke:"#176b78","stroke-width":"3","stroke-linejoin":"round","stroke-linecap":"round"}));
    const markers=el("g",{fill:"#fff",stroke:"#176b78","stroke-width":"2"});
    rows.forEach((r,i)=>{if(i===0||i===rows.length-1||r.year%50===0){const c=el("circle",{cx:x(r.year),cy:y(Number(r.value)),r:4});c.append(el("title",{},r.year+": "+fmt(r.value)));markers.append(c);}});
    svg.append(markers,labels);
    svg.append(el("text",{x:(L+W-R)/2,y:H-12,"text-anchor":"middle","font-size":"15","font-family":"system-ui,sans-serif",fill:"#25384a"},ja?"年":"Year"));
    svg.append(el("text",{x:18,y:(T+H-B)/2,transform:"rotate(-90 18 "+((T+H-B)/2)+")","text-anchor":"middle","font-size":"14","font-family":"system-ui,sans-serif",fill:"#25384a"},key==="real_gdp_index"?(ja?"実質GDP指数（2025年=100）":"Real GDP index (2025=100)"):(ja?"名目GDP（百万ポンド）":"Nominal GDP (£ million)")));
    note.textContent=key==="real_gdp_index"?(ja?"実質GDP：1270～2016年はBank of England歴史的複合系列、2017～2025年はONS実質GDPを2016年で接続。":"Real GDP: Bank of England historical composite (1270–2016), linked to ONS real GDP (2017–2025) at the 2016 overlap."):(ja?"イングランド名目GDP（当年価格）。実質GDPとは別系列であり、実質GDP指数には接続していない。":"Nominal GDP of England at current prices. Kept separate from the real-GDP index.");
    point.textContent=(ja?"表示期間：":"Coverage: ")+first+(ja?"～":"–")+last+(ja?"年｜年次観測数：":" | Annual observations: ")+rows.length;
    svg.onmousemove=event=>{const rect=svg.getBoundingClientRect(),px=(event.clientX-rect.left)/rect.width*W,yr=first+(px-L)/(W-L-R)*(last-first);let lo=0,hi=rows.length-1;while(lo<hi){const m=(lo+hi)>>1;if(rows[m].year<yr)lo=m+1;else hi=m;}const a=rows[Math.max(0,lo-1)],b=rows[lo],r=Math.abs(a.year-yr)<=Math.abs(b.year-yr)?a:b;point.textContent=r.year+": "+fmt(r.value)+(r.status==="observed"?" ("+(ja?"実績":"observed")+")":"");};
  }
  select.addEventListener("change",render);
  fetch(dataURL).then(r=>{if(!r.ok)throw new Error("HTTP "+r.status);return r.json();}).then(data=>{payload=data;render();}).catch(err=>{note.textContent=ja?"歴史GDPデータを読み込めません。":"Could not load historical GDP data.";point.textContent=String(err);});
  window.addEventListener("resize",render);
})();