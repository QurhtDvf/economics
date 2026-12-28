async function loadHistoricalGDPChart() {
  const ja = document.documentElement.lang === "ja";
  const canvas = document.querySelector("#historical-gdp-chart");
  const select = document.querySelector("#historical-gdp-series");
  const note = document.querySelector("#historical-gdp-note");
  const point = document.querySelector("#historical-gdp-point");
  if (!canvas || !select) return;
  const ctx = canvas.getContext("2d");
  let payload;
  try {
    const response = await fetch(new URL("../data/historical/historical_gdp_series.json", document.currentScript.src));
    if (!response.ok) throw new Error("historical GDP series unavailable");
    payload = await response.json();
  } catch (error) {
    if (note) note.textContent = ja
      ? "歴史GDP系列はデータ更新ワークフローの生成待ちです。"
      : "Historical GDP series is awaiting the data-refresh workflow.";
    return;
  }

  const labels = ja
    ? {real_gdp_index:"実質GDP指数（2025年=100）", nominal_english_gdp_million_gbp:"イングランド名目GDP（百万ポンド）"}
    : {real_gdp_index:"Real GDP index (2025=100)", nominal_english_gdp_million_gbp:"Nominal GDP of England (£ million)"};

  function draw() {
    const key = select.value;
    const rows = key === "real_gdp_index" ? payload.real_gdp_index : payload.nominal_english_gdp_million_gbp;
    const w = Math.max(320, Math.floor(canvas.clientWidth * devicePixelRatio));
    const h = Math.floor(360 * devicePixelRatio);
    canvas.width = w; canvas.height = h;
    ctx.clearRect(0, 0, w, h);
    const pad = {l:76*devicePixelRatio,r:22*devicePixelRatio,t:24*devicePixelRatio,b:48*devicePixelRatio};
    const values = rows.map(d => d.value);
    const min = Math.min(...values), max = Math.max(...values);
    const lo = key === "nominal_english_gdp_million_gbp" ? 0 : min - (max-min)*0.06;
    const hi = max + (max-min)*0.08;
    const x = i => pad.l + i/(rows.length-1)*(w-pad.l-pad.r);
    const y = v => h-pad.b-(v-lo)/(hi-lo)*(h-pad.t-pad.b);
    ctx.font = `${12*devicePixelRatio}px system-ui`;
    ctx.strokeStyle = "#e2e8ee"; ctx.fillStyle = "#526477"; ctx.lineWidth = devicePixelRatio;
    for(let i=0;i<=5;i++){
      const v=lo+(hi-lo)*i/5, yy=y(v);
      ctx.beginPath();ctx.moveTo(pad.l,yy);ctx.lineTo(w-pad.r,yy);ctx.stroke();
      const label = key === "real_gdp_index" ? v.toFixed(0) : (v/1000).toFixed(0)+"k";
      ctx.textAlign="right";ctx.fillText(label,pad.l-9*devicePixelRatio,yy+4*devicePixelRatio);
    }
    const ticks = 8;
    for(let i=0;i<ticks;i++){
      const idx=Math.round(i*(rows.length-1)/(ticks-1)), xx=x(idx);
      ctx.textAlign="center";ctx.fillText(String(rows[idx].year),xx,h-15*devicePixelRatio);
    }
    ctx.strokeStyle="#23677d";ctx.lineWidth=2.2*devicePixelRatio;ctx.beginPath();
    rows.forEach((d,i)=>{if(i===0)ctx.moveTo(x(i),y(d.value));else ctx.lineTo(x(i),y(d.value));});
    ctx.stroke();
    ctx.fillStyle="#23677d";
    rows.forEach((d,i)=>{if(i===0||i===rows.length-1||d.year%50===0){ctx.beginPath();ctx.arc(x(i),y(d.value),2.6*devicePixelRatio,0,Math.PI*2);ctx.fill();}});
    ctx.textAlign="left";ctx.fillStyle="#526477";
    ctx.fillText(ja?"年":"Year",w-pad.r-30*devicePixelRatio,h-2*devicePixelRatio);
    if(note) note.textContent = key === "real_gdp_index"
      ? (ja
        ? "実質GDP：1270–2016年はBank of Englandの歴史的複合系列、2017–2025年はONS実質GDP（連鎖数量）を2016年で接続。1086–1269年は一貫した実質価格系列がないため、実質GDPを捏造せず、別欄の名目系列で示す。"
        : "Real GDP: Bank of England historical composite for 1270–2016, linked to ONS real GDP (chained volume) for 2017–2025 at the 2016 overlap. No consistent real-price series is available for 1086–1269, so those years are not fabricated; nominal GDP is shown separately.")
      : (ja
        ? "1086–2016年のイングランド名目GDP（当年価格）。実質GDPとは異なる系列であり、実質GDP指数と連結していない。"
        : "Nominal GDP of England in current prices, 1086–2016. This is not a real-GDP series and is not spliced into the real-GDP index.");
    canvas._rows=rows;canvas._x=x;canvas._y=y;canvas._pad=pad;
  }
  canvas.addEventListener("mousemove", event => {
    if(!canvas._rows)return;
    const rect=canvas.getBoundingClientRect(), px=(event.clientX-rect.left)*devicePixelRatio;
    let best=0,dist=Infinity;
    canvas._rows.forEach((d,i)=>{const dd=Math.abs(canvas._x(i)-px);if(dd<dist){dist=dd;best=i;}});
    const d=canvas._rows[best];
    if(point)point.textContent=`${d.year}: ${d.value.toLocaleString(ja?"ja-JP":"en-US",{maximumFractionDigits:2})}${d.status==="observed"?" ("+(ja?"実績":"observed")+")":""}`;
  });
  select.addEventListener("change",draw);
  window.addEventListener("resize",draw);
  draw();
}
loadHistoricalGDPChart();
