async function loadHistoricalData(){
 const ja=document.documentElement.lang==="ja";
 const status=document.querySelector("#historical-data-status"),body=document.querySelector("#historical-series");
 const panelStatus=document.querySelector("#historical-model-panel-status"),calibrationStatus=document.querySelector("#historical-calibration-status");
 if(!status||!body)return;
 const base=new URL("../data/historical/",document.currentScript.src),derived=new URL("../data/derived/",document.currentScript.src);
 const get=async url=>{const r=await fetch(url);if(!r.ok)throw new Error("HTTP "+r.status+" "+url);return r.json();};
 try{
  const summary=await get(new URL("summary.json",base)),entries=Object.entries(summary.series||{});
  status.textContent=ja?"基礎観測データ "+Number(summary.row_count).toLocaleString()+"件、"+summary.series_count+"系列。生成日時："+summary.generated_at_utc+"." :"Source observations: "+Number(summary.row_count).toLocaleString()+" across "+summary.series_count+" series. Generated: "+summary.generated_at_utc+".";
  body.innerHTML=entries.map(([id,s])=>"<tr><td>"+escapeHtml(id)+"</td><td>"+escapeHtml(s.variable)+"</td><td>"+s.first_year+"–"+s.last_year+"</td><td>"+Number(s.observations).toLocaleString()+"</td><td>"+escapeHtml(s.unit)+"</td><td>"+escapeHtml((s.statuses||[]).join(", "))+"</td></tr>").join("");
  const [inventory,panel,reconstruction,calibration,model]=await Promise.all([
   get(new URL("research_table_inventory.json",base)).catch(()=>[]),get(new URL("historical_model_panel.json",base)).catch(()=>null),
   get(new URL("reconstruction_summary.json",base)).catch(()=>null),get(new URL("historical_calibration.json",base)).catch(()=>null),
   get(new URL("baseline_historical_calibrated.json",derived)).catch(()=>null)]);
  const extracted=Array.isArray(inventory)?inventory.filter(x=>x.extraction_status==="extracted").length:0;
  if(panelStatus)panelStatus.textContent=panel?(ja?"研究資料抽出 "+extracted+"/"+inventory.length+"冊。史料復元行 "+(reconstruction?.reconstructed_rows??"未算出")+"行。モデル入力パネル "+panel.rows+"行.":"Research workbooks extracted: "+extracted+"/"+inventory.length+". Reconstructed source rows: "+(reconstruction?.reconstructed_rows??"n/a")+". Model panel: "+panel.rows+" rows."):(ja?"歴史モデル入力パネルは未生成です。":"Historical model input panel has not been generated.");
  const p=calibration?.estimated_parameters||{};
  if(calibrationStatus)calibrationStatus.textContent=calibration?(ja?"歴史較正：資本分配率 "+pct(p.capital_share?.value)+"、減耗率 "+pct(p.depreciation?.value)+"、資本産出比率 "+num(p.capital_output_ratio?.value)+"、総投資率 "+pct(p.gross_investment_share?.value)+"。DSGE経路 "+(model?.series?.length??0)+"年.":"Historical calibration: capital share "+pct(p.capital_share?.value)+", depreciation "+pct(p.depreciation?.value)+", K/Y "+num(p.capital_output_ratio?.value)+", gross investment share "+pct(p.gross_investment_share?.value)+". DSGE path: "+(model?.series?.length??0)+" years."):(ja?"歴史較正は未生成です。":"Historical calibration has not been generated.");
 }catch(error){status.textContent=ja?"歴史データの読込に失敗しました。":"Failed to load historical source data.";if(panelStatus)panelStatus.textContent=String(error);if(calibrationStatus)calibrationStatus.textContent=ja?"較正データを読み込めません。":"Could not load calibration data.";}
}
function pct(v){return Number.isFinite(v)?(v*100).toFixed(2)+"%":"—";}
function num(v){return Number.isFinite(v)?v.toFixed(2):"—";}
function escapeHtml(v){return String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
loadHistoricalData();