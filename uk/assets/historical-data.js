async function loadHistoricalData(){
 const base=new URL("../data/historical/",document.currentScript.src);
 const status=document.querySelector("#historical-data-status");
 const body=document.querySelector("#historical-series");
 const panelStatus=document.querySelector("#historical-model-panel-status");
 if(!status||!body)return;
 try{
  const response=await fetch(new URL("summary.json",base));
  if(!response.ok)throw new Error("summary unavailable");
  const summary=await response.json();
  const entries=Object.entries(summary.series||{});
  status.textContent=\`Loaded \${summary.row_count.toLocaleString()} base observations across \${summary.series_count} source series. Generated \${summary.generated_at_utc}.\`;
  body.innerHTML=entries.map(([id,s])=>\`<tr><td>\${escapeHtml(id)}</td><td>\${escapeHtml(s.variable)}</td><td>\${s.first_year}–\${s.last_year}</td><td>\${s.observations.toLocaleString()}</td><td>\${escapeHtml(s.unit)}</td><td>\${escapeHtml(s.statuses.join(", "))}</td></tr>\`).join("");
  if(panelStatus){
   const [workbookResponse,panelResponse,reconstructionResponse]=await Promise.all([
    fetch(new URL("research_table_inventory.json",base)),
    fetch(new URL("historical_model_panel.json",base)),
    fetch(new URL("reconstruction_summary.json",base))
   ]);
   const workbookData=workbookResponse.ok?await workbookResponse.json():[];
   const panelData=panelResponse.ok?await panelResponse.json():null;
   const reconstructionData=reconstructionResponse.ok?await reconstructionResponse.json():null;
   const extracted=workbookData.filter(x=>x.extraction_status==="extracted").length;
   panelStatus.textContent=panelData
    ? \`Research workbooks extracted: \${extracted}/\${workbookData.length}. Explicitly mapped historical rows: \${reconstructionData?reconstructionData.reconstructed_rows.toLocaleString():"pending"}; 1841 I-O cells: \${reconstructionData?reconstructionData.input_output_cells.toLocaleString():"pending"}. Model-panel rows: \${panelData.rows.toLocaleString()}. Source series remain separate pending formal splicing/calibration.\`
    : \`Research workbooks extracted: \${extracted}/\${workbookData.length}. Model panel has not yet been generated.\`;
  }
 }catch(error){
  status.textContent="Historical source data have not yet been generated in this deployment. Run the ingestion workflow or the Python command in the documentation.";
  if(panelStatus)panelStatus.textContent="Workbook extraction and historical model panel are awaiting the data refresh.";
 }
}
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
loadHistoricalData();
