import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
payload = json.loads((BASE_DIR / "outputs" / "dashboard-data.json").read_text(encoding="utf-8"))
data_json = json.dumps(payload, ensure_ascii=False)

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>SWYNEX Technologies — Task 03 Management KPI Dashboard</title>
<style>
  :root {{
    --bg: #f8fafc;
    --card: #ffffff;
    --navy: #0f172a;
    --slate: #475569;
    --muted: #64748b;
    --border: #e2e8f0;
    --blue: #1d4ed8;
    --blue-soft: #eff6ff;
    --teal: #0d9488;
    --teal-soft: #f0fdfa;
    --amber: #d97706;
    --amber-soft: #fffbeb;
    --indigo: #4f46e5;
    --coral: #e11d48;
    --green: #15803d;
    --green-bg: #dcfce7;
    --red: #b91c1c;
    --red-bg: #fee2e2;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Arial, sans-serif;
    background: var(--bg);
    color: var(--navy);
    line-height: 1.45;
  }}
  .container {{
    max-width: 1280px;
    margin: 0 auto;
    padding: 20px 22px 36px;
  }}
  .header {{
    background: var(--navy);
    color: #fff;
    border-radius: 14px;
    padding: 20px 26px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 14px;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.12);
  }}
  .eyebrow {{
    font-size: 11px;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: #93c5fd;
    font-weight: 700;
    margin-bottom: 4px;
  }}
  .header h1 {{
    margin: 0;
    font-size: 24px;
    font-weight: 700;
  }}
  .header-sub {{
    margin: 4px 0 0;
    font-size: 13px;
    color: #cbd5e1;
  }}
  .header-meta {{
    text-align: right;
    font-size: 12.5px;
    color: #e2e8f0;
  }}
  .badge-pill {{
    display: inline-block;
    background: rgba(147, 197, 253, 0.18);
    color: #bfdbfe;
    border: 1px solid rgba(147, 197, 253, 0.35);
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 600;
    margin-bottom: 6px;
  }}
  .controls {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px 18px;
    margin-top: 16px;
    display: flex;
    flex-wrap: wrap;
    align-items: end;
    gap: 14px;
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
  }}
  .filter-group {{
    display: flex;
    flex-direction: column;
    gap: 4px;
    min-width: 155px;
  }}
  .filter-group label {{
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--slate);
  }}
  select {{
    padding: 8px 10px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    background: #fff;
    color: var(--navy);
    font-size: 13.5px;
    font-weight: 600;
    cursor: pointer;
  }}
  select:focus {{
    outline: 2px solid #93c5fd;
    border-color: var(--blue);
  }}
  .btn-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-left: auto;
  }}
  button {{
    border: 1px solid var(--border);
    background: #fff;
    color: var(--navy);
    font-size: 12.5px;
    font-weight: 600;
    padding: 8px 13px;
    border-radius: 8px;
    cursor: pointer;
    transition: background 0.15s, border-color 0.15s;
  }}
  button:hover {{ background: #f1f5f9; border-color: #cbd5e1; }}
  button.primary {{
    background: var(--blue);
    border-color: var(--blue);
    color: #fff;
  }}
  button.primary:hover {{ background: #1e40af; }}
  button.warn {{
    background: var(--amber-soft);
    border-color: #fcd34d;
    color: #92400e;
  }}
  button.warn:hover {{ background: #fef3c7; }}
  .status-bar {{
    margin-top: 12px;
    padding: 10px 14px;
    border-radius: 10px;
    font-size: 12.5px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    background: var(--blue-soft);
    border: 1px solid #bfdbfe;
    color: #1e3a8a;
  }}
  .status-bar.nodata {{
    background: var(--red-bg);
    border-color: #fecaca;
    color: var(--red);
    font-weight: 600;
  }}
  .recon-chip {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 700;
    background: var(--green-bg);
    color: var(--green);
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-top: 16px;
  }}
  .kpi-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 18px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
  }}
  .kpi-card::before {{
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 5px;
    background: var(--accent, var(--blue));
  }}
  .kpi-label {{
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    font-weight: 700;
    color: var(--muted);
  }}
  .kpi-value {{
    font-size: 27px;
    font-weight: 800;
    margin: 6px 0 4px;
    letter-spacing: -0.02em;
  }}
  .kpi-sub {{
    font-size: 12px;
    color: var(--slate);
  }}
  .nodata-panel {{
    display: none;
    background: var(--card);
    border: 1.5px dashed #fca5a5;
    border-radius: 12px;
    padding: 34px 20px;
    text-align: center;
    margin-top: 16px;
  }}
  .nodata-panel h2 {{
    margin: 0 0 6px;
    color: var(--red);
    font-size: 19px;
  }}
  .nodata-panel p {{
    margin: 0 0 14px;
    color: var(--slate);
    font-size: 13.5px;
  }}
  .charts-grid {{
    display: grid;
    grid-template-columns: 1.25fr 1fr;
    gap: 14px;
    margin-top: 16px;
  }}
  .charts-grid-bottom {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 14px;
    margin-top: 14px;
  }}
  .panel {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 18px;
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
  }}
  .panel h3 {{
    margin: 0;
    font-size: 15px;
    font-weight: 700;
  }}
  .panel-desc {{
    margin: 3px 0 12px;
    font-size: 12px;
    color: var(--muted);
  }}
  svg {{
    width: 100%;
    height: auto;
    display: block;
    overflow: visible;
  }}
  .tooltip {{
    position: fixed;
    pointer-events: none;
    background: rgba(15, 23, 42, 0.94);
    color: #fff;
    padding: 8px 11px;
    border-radius: 8px;
    font-size: 12px;
    line-height: 1.4;
    z-index: 999;
    display: none;
    box-shadow: 0 6px 20px rgba(15, 23, 42, 0.25);
  }}
  .tabs {{
    display: flex;
    gap: 8px;
    margin-bottom: 10px;
  }}
  .tab-btn {{
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 12px;
  }}
  .tab-btn.active {{
    background: var(--navy);
    color: #fff;
    border-color: var(--navy);
  }}
  .table-wrap {{
    overflow-x: auto;
    max-height: 290px;
    overflow-y: auto;
    border: 1px solid var(--border);
    border-radius: 8px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
  }}
  th, td {{
    padding: 8px 10px;
    border-bottom: 1px solid var(--border);
    text-align: left;
    white-space: nowrap;
  }}
  th {{
    position: sticky;
    top: 0;
    background: #f1f5f9;
    font-weight: 700;
    color: var(--navy);
    z-index: 1;
  }}
  td.num, th.num {{ text-align: right; }}
  .pill-pass {{
    background: var(--green-bg);
    color: var(--green);
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 11px;
  }}
  .pill-ret {{
    background: #ffe4e6;
    color: #be123c;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 999px;
    font-size: 11px;
  }}
  .recon-strip {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-top: 8px;
  }}
  .recon-box {{
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 10px 12px;
  }}
  .recon-num {{
    font-size: 20px;
    font-weight: 800;
    color: var(--navy);
  }}
  .recon-lbl {{
    font-size: 11.5px;
    color: var(--slate);
  }}
  .footer {{
    margin-top: 18px;
    font-size: 11.5px;
    color: var(--muted);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 8px;
    padding-top: 10px;
    border-top: 1px solid var(--border);
  }}
  @media (max-width: 960px) {{
    .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }}
    .charts-grid, .charts-grid-bottom {{ grid-template-columns: 1fr; }}
    .recon-strip {{ grid-template-columns: repeat(2, 1fr); }}
    .header-meta {{ text-align: left; }}
  }}
</style>
</head>
<body>
<div class="container">
  <header class="header">
    <div>
      <div class="eyebrow">SWYNEX Technologies &nbsp;|&nbsp; Data Analyst Internship &nbsp;|&nbsp; Task 03</div>
      <h1>Management KPI Dashboard</h1>
      <p class="header-sub">Retail profitability analysis &bull; Synthetic practice dataset (525 raw &rarr; 483 valid rows) &bull; Offline interactive HTML</p>
    </div>
    <div class="header-meta">
      <div class="badge-pill" id="dateRangeBadge">Date Range: 2026-01-01 to 2026-05-30</div>
      <div>Units: Currency (&#8377;), Margin &amp; Return Rate (%), Transactions (count)</div>
      <div style="font-size:11px;color:#94a3b8;">Currency note: &#8377; is a display convention; source omits ISO code</div>
    </div>
  </header>

  <section class="controls" aria-label="Dashboard Filters">
    <div class="filter-group">
      <label for="monthFilter">Month</label>
      <select id="monthFilter">
        <option value="All">All Months</option>
        <option value="2026-01">2026-01</option>
        <option value="2026-02">2026-02</option>
        <option value="2026-03">2026-03</option>
        <option value="2026-04">2026-04</option>
        <option value="2026-05">2026-05</option>
        <option value="2026-06">2026-06 (Out-of-range)</option>
      </select>
    </div>
    <div class="filter-group">
      <label for="regionFilter">Region</label>
      <select id="regionFilter">
        <option value="All">All Regions</option>
        <option value="East">East</option>
        <option value="North">North</option>
        <option value="South">South</option>
        <option value="West">West</option>
      </select>
    </div>
    <div class="filter-group">
      <label for="categoryFilter">Category</label>
      <select id="categoryFilter">
        <option value="All">All Categories</option>
        <option value="Accessories">Accessories</option>
        <option value="Electronics">Electronics</option>
        <option value="Home">Home</option>
        <option value="Office">Office</option>
      </select>
    </div>
    <div class="btn-row">
      <button class="warn" id="btnNoData" type="button">Test No-Data State</button>
      <button id="btnZeroSales" type="button">Test Zero-Sales (N/A Margin)</button>
      <button class="primary" id="btnReset" type="button">Reset Filters</button>
    </div>
  </section>

  <div class="status-bar" id="statusBar">
    <span id="statusText">Loading dataset...</span>
    <span class="recon-chip" id="reconBadge">&#10004; Reconciled to Task 02</span>
  </div>

  <section class="kpi-grid">
    <div class="kpi-card" style="--accent: var(--blue);">
      <div class="kpi-label">Net Sales (&#8377;)</div>
      <div class="kpi-value" id="kpiNetSales">&#8377;0.00</div>
      <div class="kpi-sub" id="kpiNetSalesSub">&mdash;</div>
    </div>
    <div class="kpi-card" style="--accent: var(--teal);">
      <div class="kpi-label">Gross Profit (&#8377;)</div>
      <div class="kpi-value" id="kpiGrossProfit">&#8377;0.00</div>
      <div class="kpi-sub" id="kpiGrossProfitSub">&mdash;</div>
    </div>
    <div class="kpi-card" style="--accent: var(--amber);">
      <div class="kpi-label">Gross Margin (%)</div>
      <div class="kpi-value" id="kpiGrossMargin">0.00%</div>
      <div class="kpi-sub" id="kpiGrossMarginSub">&mdash;</div>
    </div>
    <div class="kpi-card" style="--accent: var(--coral);">
      <div class="kpi-label">Return Rate (%)</div>
      <div class="kpi-value" id="kpiReturnRate">0.00%</div>
      <div class="kpi-sub" id="kpiReturnRateSub">&mdash;</div>
    </div>
  </section>

  <section class="nodata-panel" id="noDataPanel">
    <h2>No Data Available for Selected Filters</h2>
    <p id="noDataMessage">Zero valid transactions match this filter combination.</p>
    <button class="primary" id="btnNoDataReset" type="button">Reset All Filters</button>
  </section>

  <section id="chartsWrapper">
    <div class="charts-grid">
      <div class="panel">
        <h3>Monthly Net Sales &amp; Gross Margin Trend</h3>
        <p class="panel-desc" id="monthlyChartDesc">Bars show Net Sales (&#8377; thousands); line shows Gross Margin (%).</p>
        <div id="monthlyChart"></div>
      </div>
      <div class="panel">
        <h3>Category Profitability (Margin % &amp; Net Sales)</h3>
        <p class="panel-desc">Sorted by Gross Margin %. Returned orders are excluded from sales and cost.</p>
        <div id="categoryChart"></div>
      </div>
    </div>

    <div class="charts-grid-bottom">
      <div class="panel">
        <h3>Regional Comparison (Net Sales &amp; Return Rate)</h3>
        <p class="panel-desc">Net Sales (&#8377;), Gross Margin %, and Return Rate % across selected regions.</p>
        <div id="regionChart"></div>
      </div>
      <div class="panel">
        <h3>Data Quality &amp; Task 02 Reconciliation</h3>
        <p class="panel-desc">100% row-level audit: 483 valid + 17 quarantined + 25 duplicates = 525 raw rows.</p>
        <div class="recon-strip">
          <div class="recon-box"><div class="recon-num">525</div><div class="recon-lbl">Raw input rows</div></div>
          <div class="recon-box"><div class="recon-num" style="color:#b91c1c;">&minus;25</div><div class="recon-lbl">Exact duplicates</div></div>
          <div class="recon-box"><div class="recon-num" style="color:#b45309;">&minus;17</div><div class="recon-lbl">Quarantined rows</div></div>
          <div class="recon-box"><div class="recon-num" style="color:#15803d;">483</div><div class="recon-lbl">Valid cleaned rows</div></div>
        </div>
        <div style="margin-top:12px;font-size:12px;color:var(--slate);background:var(--bg);border:1px solid var(--border);border-radius:8px;padding:10px 12px;">
          <strong>Task 02 Benchmark (Unfiltered):</strong> Net Sales <strong>&#8377;699,180.00</strong> &bull;
          Gross Profit <strong>&#8377;244,662.88</strong> &bull; Gross Margin <strong>34.99%</strong> &bull;
          Return Rate <strong>8.07%</strong> (39 / 483 valid orders).<br/>
          <strong>Quarantine breakdown:</strong> 10 invalid YYYY-MM-DD dates + 8 missing unit prices (1 overlap counted once).
        </div>
      </div>
    </div>
  </section>

  <section class="panel" style="margin-top:14px;">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;">
      <div class="tabs" style="margin-bottom:0;">
        <button class="tab-btn active" id="tabTx" type="button">Filtered Transactions</button>
        <button class="tab-btn" id="tabVal" type="button">Validation Log (T01–T06)</button>
      </div>
      <button id="btnExportCsv" type="button">Export Filtered CSV</button>
    </div>
    <div id="txTableBox" class="table-wrap"></div>
    <div id="valTableBox" class="table-wrap" style="display:none;"></div>
  </section>

  <footer class="footer">
    <span>Assumptions: Exact full-row duplicates removed (first kept); invalid dates &amp; missing prices quarantined; quantity &le; 0 excluded (T03). Returned rows (returned=1) excluded from sales &amp; cost, kept in return rate.</span>
    <span>Synthetic practice data &bull; No real customer or production records</span>
  </footer>
</div>
<div class="tooltip" id="tooltip"></div>

<script>
const DASHBOARD_DATA = {data_json};
const ALL_ROWS = DASHBOARD_DATA.records;
const BENCH = DASHBOARD_DATA.task02_benchmark;
const VALIDATIONS = DASHBOARD_DATA.validations;

const MONTHS = ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05"];
const REGIONS = ["West", "East", "North", "South"];
const CATEGORIES = ["Home", "Electronics", "Accessories", "Office"];

const monthSel = document.getElementById("monthFilter");
const regionSel = document.getElementById("regionFilter");
const catSel = document.getElementById("categoryFilter");
const tooltip = document.getElementById("tooltip");

function fmtINR(v) {{
  return "\\u20B9" + Number(v).toLocaleString("en-IN", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});
}}
function fmtINRShort(v) {{
  return "\\u20B9" + Math.round(v).toLocaleString("en-IN");
}}
function fmtPct(v) {{
  return (v === null || Number.isNaN(v)) ? "N/A" : (v * 100).toFixed(2) + "%";
}}

function showTip(evt, html) {{
  tooltip.innerHTML = html;
  tooltip.style.display = "block";
  const x = Math.min(window.innerWidth - 230, evt.clientX + 12);
  const y = Math.min(window.innerHeight - 90, evt.clientY + 12);
  tooltip.style.left = x + "px";
  tooltip.style.top = y + "px";
}}
function hideTip() {{
  tooltip.style.display = "none";
}}

function getFilteredRows() {{
  const m = monthSel.value;
  const r = regionSel.value;
  const c = catSel.value;
  return ALL_ROWS.filter(row =>
    (m === "All" || row.month === m) &&
    (r === "All" || row.region === r) &&
    (c === "All" || row.category === c)
  );
}}

function summarize(rows) {{
  const n = rows.length;
  let ret = 0, ns = 0, cost = 0, gp = 0;
  for (const row of rows) {{
    ret += row.returned;
    ns += row.net_sales;
    cost += row.cost_for_net_sales;
    gp += row.gross_profit;
  }}
  return {{
    n,
    ret,
    nonRet: n - ret,
    ns: Math.round(ns * 100) / 100,
    cost: Math.round(cost * 100) / 100,
    gp: Math.round(gp * 100) / 100,
    gm: ns !== 0 ? gp / ns : null,
    rr: n !== 0 ? ret / n : null
  }};
}}

function groupBy(rows, key, orderedKeys) {{
  const map = {{}};
  for (const k of orderedKeys) map[k] = [];
  for (const row of rows) {{
    if (!map[row[key]]) map[row[key]] = [];
    map[row[key]].push(row);
  }}
  return orderedKeys.map(k => ({{ key: k, ...summarize(map[k] || []) }}));
}}

function renderMonthlyChart(rows) {{
  const wrap = document.getElementById("monthlyChart");
  const mFilter = monthSel.value;
  const activeMonths = mFilter === "All" ? MONTHS : [mFilter];
  const data = groupBy(rows, "month", MONTHS);
  const maxSales = Math.max(10000, ...data.map(d => d.ns)) * 1.38;

  const W = 610, H = 260, pL = 54, pR = 46, pT = 26, pB = 34;
  const cw = W - pL - pR, ch = H - pT - pB;
  const step = cw / MONTHS.length;
  const bw = step * 0.50;

  // Margin scale 0 to 50% (or adaptive around observed)
  const validGms = data.filter(d => d.gm !== null).map(d => d.gm * 100);
  const mMin = validGms.length ? Math.max(0, Math.floor(Math.min(...validGms) / 5) * 5 - 10) : 0;
  const mMax = validGms.length ? Math.min(100, Math.ceil(Math.max(...validGms) / 5) * 5 + 5) : 50;
  const ySales = v => pT + ch - (v / maxSales) * ch;
  const yGm = g => pT + ch - ((g - mMin) / Math.max(1, mMax - mMin)) * ch;

  let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
  for (let i = 0; i <= 4; i++) {{
    const yv = (maxSales / 4) * i;
    const yp = ySales(yv);
    svg += `<line x1="${{pL}}" x2="${{W-pR}}" y1="${{yp}}" y2="${{yp}}" stroke="#e2e8f0" stroke-dasharray="3 3"/>`;
    svg += `<text x="${{pL-8}}" y="${{yp+4}}" font-size="10" fill="#64748b" text-anchor="end">${{Math.round(yv/1000)}}K</text>`;
  }}
  for (let i = 0; i <= 3; i++) {{
    const gv = mMin + ((mMax - mMin) / 3) * i;
    const yp = yGm(gv);
    svg += `<text x="${{W-pR+8}}" y="${{yp+4}}" font-size="10" fill="#b45309" text-anchor="start">${{gv.toFixed(0)}}%</text>`;
  }}

  const linePts = [];
  data.forEach((d, idx) => {{
    const cx = pL + step * idx + step / 2;
    const x = cx - bw / 2;
    const isActive = activeMonths.includes(d.key);
    const barH = Math.max(0, ch - (ySales(d.ns) - pT));
    const fill = isActive ? (d.ns > 0 ? "#2563eb" : "#cbd5e1") : "#e2e8f0";
    const tip = `<strong>${{d.key}}</strong><br>Net Sales: ${{fmtINR(d.ns)}}<br>Gross Profit: ${{fmtINR(d.gp)}}<br>Gross Margin: ${{fmtPct(d.gm)}}<br>Return Rate: ${{fmtPct(d.rr)}} (${{d.ret}}/${{d.n}})`;
    svg += `<rect x="${{x}}" y="${{ySales(d.ns)}}" width="${{bw}}" height="${{barH}}" rx="5" fill="${{fill}}" onmousemove='showTip(event, ${{JSON.stringify(tip)}})' onmouseleave="hideTip()"/>`;
    if (d.ns > 0) {{
      svg += `<text x="${{cx}}" y="${{ySales(d.ns) - 6}}" font-size="10" font-weight="700" fill="#0f172a" text-anchor="middle">&#8377;${{(d.ns/1000).toFixed(1)}}K</text>`;
    }}
    svg += `<text x="${{cx}}" y="${{H-12}}" font-size="11" font-weight="600" fill="${{isActive ? '#0f172a' : '#94a3b8'}}" text-anchor="middle">${{d.key}}</text>`;
    if (d.gm !== null && isActive) {{
      linePts.push({{ cx, y: yGm(d.gm * 100), d, tip }});
    }}
  }});

  if (linePts.length > 1) {{
    const pathD = linePts.map((p, i) => (i === 0 ? "M" : "L") + p.cx + " " + p.y).join(" ");
    svg += `<path d="${{pathD}}" fill="none" stroke="#d97706" stroke-width="2.5"/>`;
  }}
  linePts.forEach(p => {{
    svg += `<circle cx="${{p.cx}}" cy="${{p.y}}" r="4.5" fill="#fff" stroke="#d97706" stroke-width="2.5" onmousemove='showTip(event, ${{JSON.stringify(p.tip)}})' onmouseleave="hideTip()"/>`;
    svg += `<text x="${{p.cx}}" y="${{Math.max(12, p.y - 10)}}" font-size="9.5" font-weight="700" fill="#b45309" text-anchor="middle">${{(p.d.gm*100).toFixed(1)}}%</text>`;
  }});
  svg += `</svg>`;
  wrap.innerHTML = svg;
}}

function renderCategoryChart(rows) {{
  const wrap = document.getElementById("categoryChart");
  const data = groupBy(rows, "category", CATEGORIES)
    .sort((a, b) => (b.gm ?? -1) - (a.gm ?? -1));
  const maxGm = Math.max(0.45, ...data.map(d => d.gm ?? 0)) * 1.18;

  const W = 490, H = 260, pL = 94, pR = 135, pT = 18, pB = 26;
  const cw = W - pL - pR, ch = H - pT - pB;
  const rowH = ch / data.length;
  let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;

  data.forEach((d, idx) => {{
    const cy = pT + rowH * idx + rowH / 2;
    const bh = rowH * 0.54;
    const gmVal = d.gm ?? 0;
    const bw = (gmVal / maxGm) * cw;
    const color = d.gm === null ? "#cbd5e1" : (idx === 0 ? "#0d9488" : "#5eead4");
    const tip = `<strong>${{d.key}}</strong><br>Gross Margin: ${{fmtPct(d.gm)}}<br>Net Sales: ${{fmtINR(d.ns)}}<br>Gross Profit: ${{fmtINR(d.gp)}}<br>Return Rate: ${{fmtPct(d.rr)}} (${{d.ret}}/${{d.n}})`;
    svg += `<text x="${{pL-10}}" y="${{cy+4}}" font-size="11.5" font-weight="700" fill="#0f172a" text-anchor="end">${{d.key}}</text>`;
    svg += `<rect x="${{pL}}" y="${{cy - bh/2}}" width="${{cw}}" height="${{bh}}" rx="5" fill="#f1f5f9"/>`;
    if (d.gm !== null) {{
      svg += `<rect x="${{pL}}" y="${{cy - bh/2}}" width="${{Math.max(2, bw)}}" height="${{bh}}" rx="5" fill="${{color}}" onmousemove='showTip(event, ${{JSON.stringify(tip)}})' onmouseleave="hideTip()"/>`;
    }}
    const lbl = d.gm === null ? (d.n > 0 ? "N/A (all returned)" : "No data") : `${{(d.gm*100).toFixed(2)}}% (${{fmtINRShort(d.ns)}})`;
    svg += `<text x="${{pL + cw + 8}}" y="${{cy+4}}" font-size="10.5" font-weight="700" fill="#0f172a">${{lbl}}</text>`;
  }});
  svg += `</svg>`;
  wrap.innerHTML = svg;
}}

function renderRegionChart(rows) {{
  const wrap = document.getElementById("regionChart");
  const data = groupBy(rows, "region", REGIONS).sort((a, b) => b.ns - a.ns);
  const maxSales = Math.max(10000, ...data.map(d => d.ns)) * 1.15;

  const W = 540, H = 205, pL = 62, pR = 165, pT = 10, pB = 18;
  const cw = W - pL - pR, ch = H - pT - pB;
  const rowH = ch / data.length;
  let svg = `<svg viewBox="0 0 ${{W}} ${{H}}">`;
  data.forEach((d, idx) => {{
    const cy = pT + rowH * idx + rowH / 2;
    const bh = rowH * 0.56;
    const bw = (d.ns / maxSales) * cw;
    const color = d.ns === 0 ? "#cbd5e1" : (idx === 0 ? "#4f46e5" : "#a5b4fc");
    const tip = `<strong>${{d.key}}</strong><br>Net Sales: ${{fmtINR(d.ns)}}<br>Gross Profit: ${{fmtINR(d.gp)}}<br>Gross Margin: ${{fmtPct(d.gm)}}<br>Return Rate: ${{fmtPct(d.rr)}} (${{d.ret}}/${{d.n}})`;
    svg += `<text x="${{pL-10}}" y="${{cy+4}}" font-size="11.5" font-weight="700" fill="#0f172a" text-anchor="end">${{d.key}}</text>`;
    svg += `<rect x="${{pL}}" y="${{cy-bh/2}}" width="${{cw}}" height="${{bh}}" rx="5" fill="#f1f5f9"/>`;
    if (d.ns > 0) {{
      svg += `<rect x="${{pL}}" y="${{cy-bh/2}}" width="${{Math.max(2, bw)}}" height="${{bh}}" rx="5" fill="${{color}}" onmousemove='showTip(event, ${{JSON.stringify(tip)}})' onmouseleave="hideTip()"/>`;
    }}
    const txt = d.n === 0 ? "No data" : `${{fmtINRShort(d.ns)}} | ${{fmtPct(d.gm)}} GM | ${{fmtPct(d.rr)}} Ret`;
    svg += `<text x="${{pL + cw + 8}}" y="${{cy+4}}" font-size="10.2" font-weight="600" fill="#0f172a">${{txt}}</text>`;
  }});
  svg += `</svg>`;
  wrap.innerHTML = svg;
}}

function renderTxTable(rows) {{
  const box = document.getElementById("txTableBox");
  if (!rows.length) {{
    box.innerHTML = `<div style="padding:18px;text-align:center;color:#64748b;">No matching records for the selected filters.</div>`;
    return;
  }}
  const shown = rows.slice(0, 120);
  let html = `<table><thead><tr>
    <th>Order ID</th><th>Date</th><th>Region</th><th>Category</th>
    <th class="num">Qty</th><th class="num">Unit Price (&#8377;)</th><th class="num">Unit Cost (&#8377;)</th>
    <th>Returned</th><th class="num">Net Sales (&#8377;)</th><th class="num">Gross Profit (&#8377;)</th>
  </tr></thead><tbody>`;
  for (const r of shown) {{
    html += `<tr>
      <td>${{r.order_id}}</td><td>${{r.date}}</td><td>${{r.region}}</td><td>${{r.category}}</td>
      <td class="num">${{r.quantity}}</td><td class="num">${{r.unit_price.toFixed(2)}}</td><td class="num">${{r.unit_cost.toFixed(2)}}</td>
      <td>${{r.returned ? '<span class="pill-ret">Returned</span>' : 'Valid'}}</td>
      <td class="num">${{r.net_sales.toFixed(2)}}</td><td class="num">${{r.gross_profit.toFixed(2)}}</td>
    </tr>`;
  }}
  html += `</tbody></table>`;
  if (rows.length > 120) {{
    html += `<div style="padding:8px 12px;font-size:11.5px;color:#64748b;background:#f8fafc;">Showing first 120 of ${{rows.length}} matching rows. Click "Export Filtered CSV" for all rows.</div>`;
  }}
  box.innerHTML = html;
}}

function renderValidationTable() {{
  const box = document.getElementById("valTableBox");
  let html = `<table><thead><tr>
    <th>ID</th><th>Test Case</th><th>Expected</th><th>Observed</th><th>Status</th><th>Evidence</th>
  </tr></thead><tbody>`;
  for (const v of VALIDATIONS) {{
    html += `<tr>
      <td><strong>${{v.test_id}}</strong></td>
      <td style="white-space:normal;min-width:170px;">${{v.test_case}}</td>
      <td style="white-space:normal;min-width:210px;">${{v.expected}}</td>
      <td style="white-space:normal;min-width:230px;">${{v.observed}}</td>
      <td><span class="pill-pass">${{v.pass_fail}}</span></td>
      <td style="white-space:normal;min-width:180px;">${{v.evidence}}</td>
    </tr>`;
  }}
  html += `</tbody></table>`;
  box.innerHTML = html;
}}

function update() {{
  const rows = getFilteredRows();
  const s = summarize(rows);
  const m = monthSel.value, r = regionSel.value, c = catSel.value;
  const isAll = m === "All" && r === "All" && c === "All";

  const statusBar = document.getElementById("statusBar");
  const statusText = document.getElementById("statusText");
  const noDataPanel = document.getElementById("noDataPanel");
  const chartsWrapper = document.getElementById("chartsWrapper");
  const reconBadge = document.getElementById("reconBadge");
  const drBadge = document.getElementById("dateRangeBadge");

  document.getElementById("kpiNetSales").textContent = fmtINR(s.ns);
  document.getElementById("kpiNetSalesSub").textContent = s.n === 0 ? "No matching rows" : `${{s.nonRet}} non-returned valid orders`;
  document.getElementById("kpiGrossProfit").textContent = fmtINR(s.gp);
  document.getElementById("kpiGrossProfitSub").textContent = s.n === 0 ? "COGS: \u20B90.00" : `COGS: ${{fmtINR(s.cost)}}`;
  document.getElementById("kpiGrossMargin").textContent = fmtPct(s.gm);
  document.getElementById("kpiGrossMarginSub").textContent = s.gm === null ? (s.n === 0 ? "N/A — no data" : "N/A — zero net sales (all returned)") : "Gross Profit \u00F7 Net Sales";
  document.getElementById("kpiReturnRate").textContent = fmtPct(s.rr);
  document.getElementById("kpiReturnRateSub").textContent = s.rr === null ? "N/A — no transactions" : `${{s.ret}} returned / ${{s.n}} valid orders`;

  if (s.n === 0) {{
    statusBar.className = "status-bar nodata";
    statusText.textContent = `No data: 0 valid transactions match Month=${{m}}, Region=${{r}}, Category=${{c}}.`;
    drBadge.textContent = "Date Range: N/A (0 rows)";
    noDataPanel.style.display = "block";
    document.getElementById("noDataMessage").textContent = `No valid transactions found for Month: ${{m}}, Region: ${{r}}, Category: ${{c}}.`;
    chartsWrapper.style.display = "none";
  }} else {{
    const dates = rows.map(x => x.date).sort();
    drBadge.textContent = `Date Range: ${{dates[0]}} to ${{dates[dates.length - 1]}}`;
    statusBar.className = "status-bar";
    statusText.textContent = `Showing ${{s.n}} valid transactions  |  Month: ${{m}}  \u2022  Region: ${{r}}  \u2022  Category: ${{c}}`;
    noDataPanel.style.display = "none";
    chartsWrapper.style.display = "block";
    renderMonthlyChart(rows);
    renderCategoryChart(rows);
    renderRegionChart(rows);
  }}

  const exactMatch = isAll && Math.abs(s.ns - BENCH.net_sales) < 0.01 && Math.abs(s.gp - BENCH.gross_profit) < 0.01;
  reconBadge.textContent = exactMatch
    ? "\u2714 Matches Task 02 Benchmark (\u20B9699,180.00)"
    : (isAll ? "\u26A0 Check Task 02 Match" : "Filtered Subset Active");
  reconBadge.style.background = exactMatch ? "var(--green-bg)" : "#e0f2fe";
  reconBadge.style.color = exactMatch ? "var(--green)" : "#0369a1";

  renderTxTable(rows);
}}

function resetFilters() {{
  monthSel.value = "All";
  regionSel.value = "All";
  catSel.value = "All";
  update();
}}

monthSel.addEventListener("change", update);
regionSel.addEventListener("change", update);
catSel.addEventListener("change", update);
document.getElementById("btnReset").addEventListener("click", resetFilters);
document.getElementById("btnNoDataReset").addEventListener("click", resetFilters);
document.getElementById("btnNoData").addEventListener("click", () => {{
  monthSel.value = "2026-05";
  regionSel.value = "West";
  catSel.value = "Office";
  update();
}});
document.getElementById("btnZeroSales").addEventListener("click", () => {{
  monthSel.value = "2026-02";
  regionSel.value = "East";
  catSel.value = "Accessories";
  update();
}});

document.getElementById("tabTx").addEventListener("click", () => {{
  document.getElementById("tabTx").classList.add("active");
  document.getElementById("tabVal").classList.remove("active");
  document.getElementById("txTableBox").style.display = "block";
  document.getElementById("valTableBox").style.display = "none";
}});
document.getElementById("tabVal").addEventListener("click", () => {{
  document.getElementById("tabVal").classList.add("active");
  document.getElementById("tabTx").classList.remove("active");
  document.getElementById("valTableBox").style.display = "block";
  document.getElementById("txTableBox").style.display = "none";
}});

document.getElementById("btnExportCsv").addEventListener("click", () => {{
  const rows = getFilteredRows();
  const cols = ["order_id","date","month","region","category","quantity","unit_price","unit_cost","returned","net_sales","cost_for_net_sales","gross_profit"];
  const lines = [cols.join(",")];
  for (const r of rows) lines.push(cols.map(c => r[c]).join(","));
  const blob = new Blob([lines.join("\\n")], {{ type: "text/csv;charset=utf-8;" }});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `filtered-sales-${{monthSel.value}}-${{regionSel.value}}-${{catSel.value}}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}});

renderValidationTable();
update();
</script>
</body>
</html>
"""

out_html = BASE_DIR / "management-kpi-dashboard.html"
out_html.write_text(html, encoding="utf-8")
print(f"Saved: {out_html} ({out_html.stat().st_size} bytes)")
