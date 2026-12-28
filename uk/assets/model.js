const baseUrl = new URL("../data/derived/", document.currentScript.src);
const definitions = {
  gdp_index: ["実質GDP指数", "指数（2025年=100）", "Real GDP index", "Index (2025=100)"],
  capital: ["純資本ストック", "指数（2025年GDP=100基準）", "Net capital stock", "Index (2025 GDP=100)"],
  investment: ["総投資", "GDP指数相当", "Gross investment", "GDP-index units"],
  investment_share: ["投資率", "%", "Investment share", "%"],
  consumption: ["民間消費", "GDP指数相当", "Consumption", "GDP-index units"],
  government: ["政府支出", "GDP指数相当", "Government spending", "GDP-index units"],
  labour: ["有効労働", "指数", "Effective labour", "Index"],
  population_index: ["人口指数", "2025年=100", "Population index", "2025=100"],
  tfp: ["全要素生産性", "指数", "Total factor productivity", "Index"],
  inflation: ["インフレ率", "%", "Inflation", "%"],
  policy_rate: ["政策金利", "%", "Policy rate", "%"],
  debt_to_gdp: ["政府債務比率", "%", "Public debt / GDP", "%"]
};
let modelRows = [];
let activeKey = "gdp_index";

async function loadModel() {
  for (const file of ["baseline_historical_calibrated.json", "baseline.json"]) {
    try {
      const response = await fetch(new URL(file, baseUrl));
      if (response.ok) return await response.json();
    } catch (_error) {}
  }
  throw new Error("No generated model output");
}

function label(key, en) { return definitions[key]?.[en ? 2 : 0] || key; }
function unit(key, en) { return definitions[key]?.[en ? 3 : 1] || ""; }
function formatValue(key, value) {
  if (["investment_share", "inflation", "policy_rate", "debt_to_gdp"].includes(key))
    return (value * 100).toFixed(2) + "%";
  return Number(value).toFixed(2);
}

function drawChart() {
  const canvas = document.querySelector("#chart");
  if (!canvas || !modelRows.length) return;
  const en = document.documentElement.lang === "en";
  const ctx = canvas.getContext("2d");
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  const width = Math.max(320, Math.round(rect.width));
  const height = 360;
  canvas.width = Math.round(width * dpr);
  canvas.height = Math.round(height * dpr);
  canvas.style.height = height + "px";
  ctx.scale(dpr, dpr);

  const values = modelRows.map(row => Number(row[activeKey]));
  const valid = values.filter(Number.isFinite);
  if (!valid.length) return;
  let lo = Math.min(...valid), hi = Math.max(...valid);
  if (lo === hi) { lo -= Math.abs(lo * .05) || 1; hi += Math.abs(hi * .05) || 1; }
  const pad = { left: 76, right: 24, top: 24, bottom: 64 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;
  const x = i => pad.left + (modelRows.length <= 1 ? 0 : i / (modelRows.length - 1) * plotW);
  const y = v => pad.top + (hi - v) / (hi - lo) * plotH;

  ctx.clearRect(0, 0, width, height);
  ctx.font = "12px system-ui, sans-serif";
  ctx.textBaseline = "middle";
  ctx.strokeStyle = "#e5eaf0";
  ctx.fillStyle = "#607084";
  ctx.lineWidth = 1;
  for (let tick = 0; tick <= 5; tick++) {
    const value = lo + (hi - lo) * tick / 5;
    const py = y(value);
    ctx.beginPath(); ctx.moveTo(pad.left, py); ctx.lineTo(width - pad.right, py); ctx.stroke();
    ctx.textAlign = "right";
    ctx.fillText(formatValue(activeKey, value), pad.left - 10, py);
  }

  const firstYear = modelRows[0].year, lastYear = modelRows.at(-1).year;
  const tickCount = Math.min(8, modelRows.length);
  const tickIndices = [...new Set(Array.from({length: tickCount}, (_, i) =>
    Math.round(i * (modelRows.length - 1) / Math.max(1, tickCount - 1))))];
  ctx.textAlign = "center";
  ctx.textBaseline = "top";
  tickIndices.forEach(i => {
    const px = x(i);
    ctx.strokeStyle = "#edf0f3";
    ctx.beginPath(); ctx.moveTo(px, pad.top); ctx.lineTo(px, height - pad.bottom); ctx.stroke();
    ctx.fillStyle = "#526274";
    ctx.fillText(String(modelRows[i].year), px, height - pad.bottom + 12);
  });

  ctx.strokeStyle = "#3d8b82";
  ctx.lineWidth = 2.8;
  ctx.lineJoin = "round";
  ctx.beginPath();
  values.forEach((value, i) => {
    if (!Number.isFinite(value)) return;
    if (i === 0) ctx.moveTo(x(i), y(value)); else ctx.lineTo(x(i), y(value));
  });
  ctx.stroke();
  values.forEach((value, i) => {
    if (!Number.isFinite(value)) return;
    ctx.fillStyle = "#fff"; ctx.strokeStyle = "#3d8b82"; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.arc(x(i), y(value), 2.6, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  });

  ctx.fillStyle = "#526274";
  ctx.textAlign = "center";
  ctx.textBaseline = "alphabetic";
  ctx.font = "13px system-ui, sans-serif";
  ctx.fillText(en ? "Year" : "年", pad.left + plotW / 2, height - 8);
  ctx.save();
  ctx.translate(15, pad.top + plotH / 2);
  ctx.rotate(-Math.PI / 2);
  ctx.fillText(unit(activeKey, en), 0, 0);
  ctx.restore();

  canvas.dataset.plotLeft = pad.left;
  canvas.dataset.plotRight = width - pad.right;
  canvas.dataset.plotTop = pad.top;
  canvas.dataset.plotBottom = height - pad.bottom;
  canvas.dataset.plotWidth = plotW;
  canvas.dataset.firstYear = firstYear;
  canvas.dataset.lastYear = lastYear;
  canvas.dataset.lo = lo;
  canvas.dataset.hi = hi;
  canvas.dataset.seriesLength = modelRows.length;
  document.querySelector("#chart-title").textContent = label(activeKey, en);
}

function showChartPoint(event) {
  const canvas = event.currentTarget;
  const rect = canvas.getBoundingClientRect();
  const px = event.clientX - rect.left;
  const left = Number(canvas.dataset.plotLeft), right = Number(canvas.dataset.plotRight);
  if (px < left || px > right) return;
  const n = modelRows.length;
  const i = Math.max(0, Math.min(n - 1, Math.round((px - left) / (right - left) * (n - 1))));
  const row = modelRows[i], en = document.documentElement.lang === "en";
  canvas.title = `${row.year} | ${label(activeKey, en)}: ${formatValue(activeKey, row[activeKey])}`;
  const tip = document.querySelector("#chart-point");
  if (tip) tip.textContent = canvas.title;
}

function renderAnnualTable() {
  const body = document.querySelector("#annual-data");
  if (!body) return;
  const en = document.documentElement.lang === "en";
  body.innerHTML = modelRows.map(row => `<tr><td>${row.year}</td><td>${formatValue("gdp_index", row.gdp_index)}</td><td>${formatValue("capital", row.capital)}</td><td>${formatValue("investment", row.investment)}</td><td>${formatValue("population_index", row.population_index)}</td></tr>`).join("");
  const tableTitle = document.querySelector("#annual-table-title");
  if (tableTitle) tableTitle.textContent = en ? `Annual model values (${modelRows[0].year}–${modelRows.at(-1).year})` : `年次モデル値（${modelRows[0].year}～${modelRows.at(-1).year}）`;
}

async function init() {
  const status = document.querySelector("#status");
  const en = document.documentElement.lang === "en";
  try {
    const data = await loadModel();
    modelRows = (data.series || []).filter(row => Number.isFinite(Number(row.year)) && Number.isFinite(Number(row.gdp_index)));
    if (!modelRows.length) throw new Error("Model series has no annual observations");
    const years = modelRows.map(row => row.year);
    if (years.some((year, i) => i && year !== years[i - 1] + 1))
      status.textContent = en ? "Warning: model years are not consecutive." : "注意：モデル年次に連続していない箇所があります。";
    else status.textContent = data.calibration_source === "historical"
      ? (en ? "Historical ONS calibration loaded. Annual model path: " : "ONS歴史較正を読み込みました。年次モデル経路：") + years[0] + "–" + years.at(-1)
      : (en ? "Baseline calibration loaded; historical calibration pending. Annual model path: " : "基準較正を読み込みました。歴史較正は未完了です。年次モデル経路：") + years[0] + "–" + years.at(-1);
    document.querySelector("#terminal").textContent = Number(modelRows.at(-1).gdp_index).toFixed(2);
    const selector = document.querySelector("#series-select");
    if (selector) {
      selector.addEventListener("change", () => { activeKey = selector.value; drawChart(); });
      activeKey = selector.value;
    }
    const canvas = document.querySelector("#chart");
    canvas.addEventListener("mousemove", showChartPoint);
    canvas.addEventListener("mouseleave", () => {
      const tip = document.querySelector("#chart-point");
      if (tip) tip.textContent = en ? "Move over the chart to inspect an annual value." : "グラフ上にマウスを置くと年次値を確認できます。";
    });
    renderAnnualTable();
    drawChart();
    window.addEventListener("resize", drawChart);
  } catch (_error) {
    status.textContent = en ? "No generated model output. Run the UK historical-data workflow." : "計算結果が未生成です。GitHub Actionsの英国歴史データ更新を実行してください。";
  }
}
init();
