const baseUrl=new URL("../data/derived/",document.currentScript.src);
async function loadModel(){
 for(const file of ["baseline_historical_calibrated.json","baseline.json"]){
  try{const response=await fetch(new URL(file,baseUrl));if(response.ok)return await response.json();}catch(_error){}
 }
 throw new Error("No generated model output");
}
async function init(){
 const status=document.querySelector("#status");
 try{
  const data=await loadModel(),rows=data.series,v=rows.map(x=>x.gdp_index);
  status.textContent=data.calibration_source==="historical"?"ONS historical calibration loaded (base-year GDP index = 100).":"Baseline calibration loaded; historical ONS calibration is pending.";
  document.querySelector("#terminal").textContent=v.at(-1).toFixed(2);
  const c=document.querySelector("#chart"),ctx=c.getContext("2d"),w=c.width,h=c.height,p=32,lo=Math.min(...v),hi=Math.max(...v);
  ctx.strokeStyle="#8aa0b8";ctx.beginPath();ctx.moveTo(p,p);ctx.lineTo(p,h-p);ctx.lineTo(w-p,h-p);ctx.stroke();
  ctx.strokeStyle="#3d8b82";ctx.lineWidth=3;ctx.beginPath();v.forEach((x,i)=>{const px=p+i/(v.length-1||1)*(w-2*p),py=h-p-(x-lo)/(hi-lo||1)*(h-2*p);i?ctx.lineTo(px,py):ctx.moveTo(px,py)});ctx.stroke();
 }catch(_error){status.textContent="計算結果が未生成です。GitHub Actionsの英国歴史データ更新を実行してください。 / No generated output: run the UK historical-data workflow.";}
}
init();
