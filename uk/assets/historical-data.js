async function loadHistoricalData(){
 const root=new URL("../data/historical/summary.json",document.currentScript.src);
 const status=document.querySelector("#historical-data-status");
 const body=document.querySelector("#historical-series");
 if(!status||!body)return;
 try{
  const response=await fetch(root);
  if(!response.ok)throw new Error("not generated");
  const summary=await response.json();
  const entries=Object.entries(summary.series||{});
  status.textContent=`Loaded ${summary.row_count.toLocaleString()} source observations across ${summary.series_count} series. Generated ${summary.generated_at_utc}.`;
  body.innerHTML=entries.map(([id,s])=>`<tr><td>${escapeHtml(id)}</td><td>${escapeHtml(s.variable)}</td><td>${s.first_year}–${s.last_year}</td><td>${s.observations.toLocaleString()}</td><td>${escapeHtml(s.unit)}</td><td>${escapeHtml(s.statuses.join(", "))}</td></tr>`).join("");
 }catch(error){
  status.textContent="Historical source data have not yet been generated in this deployment. Run the ingestion workflow or the Python command in the documentation.";
 }
}
function escapeHtml(value){return String(value).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
loadHistoricalData();
