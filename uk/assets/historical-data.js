async function loadHistoricalData(){
 const ja=document.documentElement.lang==="ja";
 const sectorLabels={agriculture:"農業",industry:"産業",construction:"建設",services:"サービス"};
 const base=new URL("../data/historical/",document.currentScript.src);
 const derived=new URL("../data/derived/",document.currentScript.src);
 const status=document.querySelector("#historical-data-status");
 const body=document.querySelector("#historical-series");
 const panelStatus=document.querySelector("#historical-model-panel-status");
 const calibrationStatus=document.querySelector("#historical-calibration-status");
 if(!status||!body)return;
 try{
  const response=await fetch(new URL("summary.json",base));
  if(!response.ok)throw new Error("summary unavailable");
  const summary=await response.json();
  const entries=Object.entries(summary.series||{});
  status.textContent=ja
   ? \`基礎観測データ \${summary.row_count.toLocaleString()}件、\${summary.series_count}系列を読み込みました。生成日時：\${summary.generated_at_utc}。\`
   : \`Loaded \${summary.row_count.toLocaleString()} base observations across \${summary.series_count} source series. Generated \${summary.generated_at_utc}.\`;
  body.innerHTML=entries.map(([id,s])=>\`<tr><td>\${escapeHtml(id)}</td><td>\${escapeHtml(s.variable)}</td><td>\${s.first_year}–\${s.last_year}</td><td>\${s.observations.toLocaleString()}</td><td>\${escapeHtml(s.unit)}</td><td>\${escapeHtml(s.statuses.join(", "))}</td></tr>\`).join("");
  const [workbookResponse,panelResponse,reconstructionResponse,calibrationResponse,modelResponse]=await Promise.all([
    fetch(new URL("research_table_inventory.json",base)),
    fetch(new URL("historical_model_panel.json",base)),
    fetch(new URL("reconstruction_summary.json",base)),
    fetch(new URL("historical_calibration.json",base)),
    fetch(new URL("baseline_historical_calibrated.json",derived))
  ]);
  const workbookData=workbookResponse.ok?await workbookResponse.json():[];
  const panelData=panelResponse.ok?await panelResponse.json():null;
  const reconstructionData=reconstructionResponse.ok?await reconstructionResponse.json():null;
  const calibrationData=calibrationResponse.ok?await calibrationResponse.json():null;
  const modelData=modelResponse.ok?await modelResponse.json():null;
  const extracted=workbookData.filter(x=>x.extraction_status==="extracted").length;
  if(panelStatus){
   panelStatus.textContent=panelData
    ? ja
     ? \`研究資料の抽出：\${extracted}/\${workbookData.length}冊。史料復元行：\${reconstructionData?reconstructionData.reconstructed_rows.toLocaleString():"未生成"}。1841年IOセル：\${reconstructionData?reconstructionData.input_output_cells.toLocaleString():"未生成"}。17産業投入係数：\${reconstructionData?reconstructionData.input_output_coefficient_cells.toLocaleString():"未生成"}。4部門投入係数：\${reconstructionData?reconstructionData.four_sector_io_cells.toLocaleString():"未生成"}。モデル入力パネル：\${panelData.rows.toLocaleString()}行。\`
     : \`Research workbooks extracted: \${extracted}/\${workbookData.length}. Explicitly mapped historical rows: \${reconstructionData?reconstructionData.reconstructed_rows.toLocaleString():"pending"}; 1841 I-O cells: \${reconstructionData?reconstructionData.input_output_cells.toLocaleString():"pending"}; 17-sector coefficients: \${reconstructionData?reconstructionData.input_output_coefficient_cells.toLocaleString():"pending"}; 4-sector coefficients: \${reconstructionData?reconstructionData.four_sector_io_cells.toLocaleString():"pending"}. Model-panel rows: \${panelData.rows.toLocaleString()}.\`
    : ja ? \`研究資料の抽出：\${extracted}/\${workbookData.length}冊。モデル入力パネルは未生成です。\` : \`Research workbooks extracted: \${extracted}/\${workbookData.length}. Model panel has not yet been generated.\`;
  }
  if(calibrationStatus){
   const p=calibrationData?.estimated_parameters||{};
   calibrationStatus.textContent=calibrationData
    ? ja
     ? \`歴史較正：資本分配率 \${fmt(p.capital_share?.value)}、減耗率 \${fmt(p.depreciation?.value)}、K/Y \${num(p.capital_output_ratio?.value)}、総投資率 \${fmt(p.gross_investment_share?.value)}、純投資率 \${fmt(p.net_investment_share?.value)}、就業者／総人口 \${fmt(calibrationData.calibration_parameters?.households?.participation)}、平均週労働時間 \${num(calibrationData.calibration_parameters?.households?.hours_per_worker)}、TFP成長率 \${fmt(calibrationData.scenario_growth_inputs?.tfp_growth)}、人口成長率 \${fmt(calibrationData.scenario_growth_inputs?.population_growth)}、労働投入成長率 \${fmt(calibrationData.scenario_growth_inputs?.labour_growth)}。部門GVA構成比：\${Object.entries(p.sector_gva_current_prices?.shares||{}).map(([k,v])=>(sectorLabels[k]||k)+" "+fmt(v)).join("、")||"未算出"}。部門GVAカバレッジ \${fmt(p.sector_gva_current_prices?.coverage_ratio)}。歴史較正DSGE経路：\${modelData?.series?.length||0}年。\`
     : \`Historical calibration: capital share \${fmt(p.capital_share?.value)}, depreciation \${fmt(p.depreciation?.value)}, K/Y \${num(p.capital_output_ratio?.value)}, gross investment share \${fmt(p.gross_investment_share?.value)}, net investment share \${fmt(p.net_investment_share?.value)}, employment/population \${fmt(calibrationData.calibration_parameters?.households?.participation)}, hours/worker \${num(calibrationData.calibration_parameters?.households?.hours_per_worker)}, TFP growth \${fmt(calibrationData.scenario_growth_inputs?.tfp_growth)}, population growth \${fmt(calibrationData.scenario_growth_inputs?.population_growth)}, labour-input growth \${fmt(calibrationData.scenario_growth_inputs?.labour_growth)}. Sector shares: \${Object.entries(p.sector_gva_current_prices?.shares||{}).map(([k,v])=>k+" "+fmt(v)).join(", ")||"not available"}; mapped GVA coverage \${fmt(p.sector_gva_current_prices?.coverage_ratio)}. Historical-calibrated DSGE path: \${modelData?.series?.length||0} years.\`
    : (ja?"歴史較正と較正済みモデル経路は、次回のデータ更新完了を待っています。":"Historical calibration and calibrated model path are awaiting the next successful data refresh.");
  }
 }catch(error){
  status.textContent=ja?"歴史データはまだ生成されていません。取込ワークフローまたは仕様書記載のPythonコマンドを実行してください。":"Historical source data have not yet been generated in this deployment. Run the ingestion workflow or the Python command in the documentation.";
  if(panelStatus)panelStatus.textContent=ja?"研究資料の抽出と歴史モデル入力パネルはデータ更新を待っています。":"Workbook extraction and historical model panel are awaiting the data refresh.";
  if(calibrationStatus)calibrationStatus.textContent=ja?"歴史較正はデータ更新を待っています。":"Historical calibration is awaiting the data refresh.";
 }
}
function fmt(value){return typeof value==="number"?(value*100).toFixed(2)+"%":(document.documentElement.lang==="ja"?"未算出":"not available");}
function num(value){return typeof value==="number"?value.toFixed(2):(document.documentElement.lang==="ja"?"未算出":"not available");}
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
loadHistoricalData();
