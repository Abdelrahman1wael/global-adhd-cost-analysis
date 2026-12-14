"""Build a self-contained interactive HTML dashboard from the verified real-data CSVs.

Usage:
    python build_dashboard.py
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Real-Data ADHD Treatment &amp; VR Cost Dashboard (Global &amp; Arab/MENA)</title>
  <style>
    :root {
      --bg: #f4f7fb;
      --surface: #ffffff;
      --surface-alt: #f8fafc;
      --border: #e2e8f0;
      --text: #0f172a;
      --muted: #64748b;
      --primary: #0f766e;
      --accent: #4f46e5;
      --amber: #d97706;
      --sky: #0284c7;
      --rose: #e11d48;
      --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
      --radius: 14px;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 24px;
    }
    .container { max-width: 1280px; margin: 0 auto; display: flex; flex-direction: column; gap: 20px; }
    header {
      background: linear-gradient(135deg, #0f172a 0%, #0f766e 100%);
      color: #fff;
      border-radius: var(--radius);
      padding: 26px 30px;
      box-shadow: var(--shadow);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
    }
    header h1 { font-size: 1.55rem; font-weight: 700; letter-spacing: -0.02em; }
    header p { color: #cbd5e1; font-size: 0.92rem; margin-top: 4px; }
    .badge {
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      background: rgba(255, 255, 255, 0.16);
      border: 1px solid rgba(255, 255, 255, 0.25);
      color: #f0fdfa;
    }
    .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 14px; }
    .kpi {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px 20px;
      box-shadow: var(--shadow);
    }
    .kpi.hl { border-left: 4px solid var(--primary); }
    .kpi .label { font-size: 0.74rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); }
    .kpi .value { font-size: 1.48rem; font-weight: 700; margin-top: 6px; letter-spacing: -0.02em; }
    .kpi .sub { font-size: 0.79rem; color: var(--muted); margin-top: 3px; }
    .tabs { display: flex; flex-wrap: wrap; gap: 8px; }
    .tab-btn {
      padding: 9px 16px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
      color: var(--text);
      font-size: 0.88rem;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .tab-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); }
    .panel { display: none; flex-direction: column; gap: 20px; }
    .panel.active { display: flex; }
    .grid-2 { display: grid; grid-template-columns: 1.15fr 1fr; gap: 20px; }
    @media (max-width: 960px) { .grid-2 { grid-template-columns: 1fr; } }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px 22px;
      box-shadow: var(--shadow);
    }
    .card h2 { font-size: 1.05rem; font-weight: 700; margin-bottom: 4px; }
    .card .desc { font-size: 0.84rem; color: var(--muted); margin-bottom: 16px; }
    .controls { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 16px; }
    .controls select, .controls input[type="text"] {
      padding: 8px 11px;
      border: 1px solid var(--border);
      border-radius: 8px;
      font-size: 0.88rem;
      background: #fff;
      color: var(--text);
    }
    .bar-list { display: flex; flex-direction: column; gap: 12px; }
    .bar-top { display: flex; justify-content: space-between; font-size: 0.85rem; margin-bottom: 4px; gap: 8px; }
    .bar-bg { height: 10px; background: #edf2f7; border-radius: 999px; overflow: hidden; }
    .bar-fill { height: 100%; border-radius: 999px; transition: width 0.25s ease; }
    .donut-wrap { display: flex; flex-wrap: wrap; align-items: center; gap: 22px; }
    .slider-box {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
      margin-top: 14px;
    }
    .slider-box input[type="range"] { width: 100%; margin-top: 8px; accent-color: var(--primary); }
    .table-wrap { overflow-x: auto; border: 1px solid var(--border); border-radius: 10px; }
    table { width: 100%; border-collapse: collapse; font-size: 0.83rem; }
    th {
      background: #f1f5f9;
      color: #334155;
      text-align: left;
      padding: 10px 12px;
      font-size: 0.74rem;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      border-bottom: 1px solid var(--border);
      white-space: nowrap;
    }
    td { padding: 9px 12px; border-bottom: 1px solid #f1f5f9; vertical-align: top; }
    tbody tr:hover { background: #f8fafc; }
    .num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
    .pill {
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: 0.72rem;
      font-weight: 600;
      white-space: nowrap;
    }
    .pill-direct { background: #ccfbf1; color: #115e59; }
    .pill-societal { background: #e0e7ff; color: #3730a3; }
    .note-box {
      background: #fffbeb;
      border: 1px solid #fde68a;
      border-left: 4px solid #d97706;
      border-radius: 8px;
      padding: 12px 14px;
      font-size: 0.84rem;
      color: #78350f;
    }
    footer { text-align: center; font-size: 0.8rem; color: var(--muted); padding: 8px 0 18px; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>Real-Data ADHD Treatment &amp; VR Cost Dashboard</h1>
        <p>Verified published benchmarks across global countries &amp; Arab/MENA region — zero synthetic data</p>
      </div>
      <span class="badge">4 Real Datasets · Cited Sources Only</span>
    </header>

    <section class="kpi-grid" id="kpiGrid"></section>

    <nav class="tabs" role="tablist">
      <button class="tab-btn active" data-tab="global">Global Country Costs</button>
      <button class="tab-btn" data-tab="us">US Economic Burden ("Iceberg")</button>
      <button class="tab-btn" data-tab="vr">VR &amp; Digital ADHD Pricing</button>
      <button class="tab-btn" data-tab="mena">Arab / MENA Prevalence &amp; Access</button>
      <button class="tab-btn" data-tab="sources">All Sources &amp; Citations</button>
    </nav>

    <section class="panel active" id="panel-global">
      <div class="card">
        <h2>Annual &amp; Monthly ADHD Cost per Patient by Country</h2>
        <p class="desc">Compare published Direct Healthcare vs. Societal cost-of-illness benchmarks across North America, Europe, and Oceania.</p>
        <div class="controls">
          <label style="font-size:0.82rem;font-weight:600;color:var(--muted);">Perspective:</label>
          <select id="globalPerspective">
            <option value="ALL">All Perspectives</option>
            <option value="Direct">Direct Healthcare Only</option>
            <option value="Societal">Societal Only</option>
          </select>
          <label style="font-size:0.82rem;font-weight:600;color:var(--muted);">Display:</label>
          <select id="globalUnit">
            <option value="annual">Annual (USD / year)</option>
            <option value="monthly">Monthly Equiv (USD / month)</option>
          </select>
        </div>
        <div class="bar-list" id="globalBars"></div>
      </div>
      <div class="card">
        <h2>Country Benchmark Table</h2>
        <p class="desc">Includes reported low–high ranges, primary cost driver, and published citation.</p>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Country</th>
                <th>Perspective</th>
                <th class="num">Low (USD)</th>
                <th class="num">High (USD)</th>
                <th class="num">Mid / Yr</th>
                <th class="num">Monthly Eq.</th>
                <th>Primary Cost Driver</th>
                <th>Source</th>
              </tr>
            </thead>
            <tbody id="globalTable"></tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="panel" id="panel-us">
      <div class="grid-2">
        <div class="card">
          <h2>US Adult ADHD Burden — $122.8B/yr (Schein et al., 2022)</h2>
          <p class="desc">Direct medical care is only 11.6% of total societal cost; unemployment &amp; productivity losses drive 77.8%.</p>
          <div class="donut-wrap">
            <div id="usDonut"></div>
            <div class="bar-list" style="flex:1;min-width:220px;" id="usAdultBars"></div>
          </div>
        </div>
        <div class="card">
          <h2>Inside Direct Medical Spend (MEPS / NIH)</h2>
          <p class="desc">Typical breakdown of every $100 spent directly on ADHD healthcare services.</p>
          <div class="bar-list" id="usDirectBars"></div>
          <div style="margin-top:20px;padding-top:16px;border-top:1px solid var(--border);">
            <h2 style="font-size:0.96rem;margin-bottom:8px;">Multi-Cohort US Totals ($156.0B/yr)</h2>
            <div class="bar-list" id="usCohortBars"></div>
          </div>
        </div>
      </div>
    </section>

    <section class="panel" id="panel-vr">
      <div class="grid-2">
        <div class="card">
          <h2>Published VR &amp; Digital ADHD Pricing (Monthly Equiv.)</h2>
          <p class="desc">Official reported subscription tiers for EndeavorRx, EndeavorOTC, and Nesplora VR.</p>
          <div class="bar-list" id="vrBars"></div>
          <div class="slider-box">
            <div style="display:flex;justify-content:space-between;font-size:0.86rem;font-weight:600;">
              <span>Clinic Patient Volume Simulator (Nesplora VR B2B)</span>
              <span id="volLabel" style="color:var(--primary);">50 patients / month</span>
            </div>
            <input type="range" id="volSlider" min="10" max="150" step="5" value="50" />
            <div style="display:flex;justify-content:space-between;font-size:0.84rem;margin-top:8px;color:var(--muted);" id="volResult"></div>
          </div>
        </div>
        <div class="card">
          <h2>Product Pricing Details</h2>
          <p class="desc">Billing model, target group, and insurance / FSA/HSA eligibility.</p>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Target</th>
                  <th class="num">Monthly Eq.</th>
                  <th class="num">Annual Eq.</th>
                  <th>Eligibility</th>
                </tr>
              </thead>
              <tbody id="vrTable"></tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section class="panel" id="panel-mena">
      <div class="note-box">
        <strong>Research Gap Transparency:</strong> Formal population-wide annual <em>cost-per-patient</em> claims studies (like US Schein et al. or Danish registry studies) are not yet publicly published across most Arab countries. Below are verified <strong>published prevalence estimates</strong> (Al-Wardat et al., 2024, <em>BMJ Open</em> — 20 countries, ~850,000 participants) and regional healthcare access facts.
      </div>
      <div class="card">
        <h2>Arab / MENA ADHD Prevalence Ranges (%)</h2>
        <p class="desc">Horizontal range bars show published low–high intervals; dots mark reported point estimates.</p>
        <div id="menaRangeChart" style="overflow-x:auto;"></div>
      </div>
      <div class="card">
        <h2>Healthcare Coverage &amp; Out-of-Pocket Pressure</h2>
        <p class="desc">Comparison across GCC, Saudi Arabia, Egypt, and Jordan from regional literature.</p>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Region / Country</th>
                <th class="num">Point %</th>
                <th>Public Coverage</th>
                <th>Out-of-Pocket Pressure</th>
                <th>Primary Barriers</th>
                <th>Source</th>
              </tr>
            </thead>
            <tbody id="menaTable"></tbody>
          </table>
        </div>
      </div>
    </section>

    <section class="panel" id="panel-sources">
      <div class="card">
        <h2>Complete Verified Sources &amp; Citations Ledger</h2>
        <p class="desc">Search across all four real-data CSV datasets included in this project.</p>
        <div class="controls">
          <input type="text" id="sourceSearch" placeholder="Search country, product, study, citation…" style="min-width:280px;" />
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Dataset</th>
                <th>Item / Country</th>
                <th>Key Metric</th>
                <th>Source Citation</th>
              </tr>
            </thead>
            <tbody id="sourcesTable"></tbody>
          </table>
        </div>
      </div>
    </section>

    <footer>
      Built from <code>data/real_*.csv</code> by <code>build_dashboard.py</code> · No synthetic or fabricated figures included.
    </footer>
  </div>

  <script>
    const DATA = __REAL_DATA_JSON__;
    const PALETTE = ["#0f766e", "#4f46e5", "#0284c7", "#d97706", "#059669", "#7c3aed", "#e11d48"];
    const fmtUSD = (n) => "$" + Number(n || 0).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    const fmtUSD0 = (n) => "$" + Math.round(Number(n || 0)).toLocaleString("en-US");
    const esc = (s) => String(s || "").replace(/[&<>"']/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));

    function median(arr) {
      const s = [...arr].sort((a, b) => a - b);
      const m = Math.floor(s.length / 2);
      return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
    }

    function renderKPIs() {
      const directVals = DATA.global_costs.filter(r => r.Cost_Perspective.includes("Direct")).map(r => Number(r.Annual_Cost_Mid_USD));
      const socVals = DATA.global_costs.filter(r => r.Cost_Perspective.includes("Societal")).map(r => Number(r.Annual_Cost_Mid_USD));
      const vrMo = DATA.vr_pricing.map(r => Number(r.Monthly_Equiv_USD));
      const countries = new Set(DATA.global_costs.map(r => r.Country));
      const cards = [
        { label: "Global Cost Countries", value: `${countries.size}`, sub: "Plus 20 MENA countries (prevalence)", hl: true },
        { label: "Direct Healthcare Median", value: `${fmtUSD0(median(directVals))}/yr`, sub: `${fmtUSD0(median(directVals)/12)}/mo equivalent` },
        { label: "Societal Cost Median", value: `${fmtUSD0(median(socVals))}/yr`, sub: `${(median(socVals)/median(directVals)).toFixed(1)}x direct median` },
        { label: "US Multi-Cohort Burden", value: "$156.0B/yr", sub: "$122.8B adults + $33.2B youth" },
        { label: "MENA Pooled Prevalence", value: "10.3%", sub: "95% CI: 8.1%–12.9% (~850k ppl)" },
        { label: "VR / Digital Price Range", value: `${fmtUSD(Math.min(...vrMo))}–${fmtUSD0(Math.max(...vrMo))}`, sub: "Published monthly equivalent" }
      ];
      document.getElementById("kpiGrid").innerHTML = cards.map(c => `
        <div class="kpi ${c.hl ? "hl" : ""}">
          <div class="label">${esc(c.label)}</div>
          <div class="value">${esc(c.value)}</div>
          <div class="sub">${esc(c.sub)}</div>
        </div>`).join("");
    }

    function renderGlobal() {
      const p = document.getElementById("globalPerspective").value;
      const unit = document.getElementById("globalUnit").value;
      const rows = DATA.global_costs.filter(r => p === "ALL" || r.Cost_Perspective.includes(p))
        .sort((a, b) => Number(b.Annual_Cost_Mid_USD) - Number(a.Annual_Cost_Mid_USD));
      const valOf = r => unit === "annual" ? Number(r.Annual_Cost_Mid_USD) : Number(r.Monthly_Equiv_Mid_USD);
      const maxV = Math.max(...rows.map(valOf), 1);

      document.getElementById("globalBars").innerHTML = rows.map(r => {
        const v = valOf(r);
        const pct = (v / maxV) * 100;
        const isSoc = r.Cost_Perspective.includes("Societal");
        const color = isSoc ? "#4f46e5" : "#0f766e";
        return `
          <div>
            <div class="bar-top">
              <span><strong>${esc(r.Country)}</strong> <span class="pill ${isSoc ? "pill-societal" : "pill-direct"}">${esc(r.Cost_Perspective)}</span></span>
              <strong>${fmtUSD(v)}${unit === "annual" ? "/yr" : "/mo"}</strong>
            </div>
            <div class="bar-bg"><div class="bar-fill" style="width:${pct.toFixed(1)}%;background:${color}"></div></div>
          </div>`;
      }).join("");

      document.getElementById("globalTable").innerHTML = rows.map(r => `
        <tr>
          <td><strong>${esc(r.Country)}</strong></td>
          <td>${esc(r.Cost_Perspective)}</td>
          <td class="num">${fmtUSD0(r.Annual_Cost_Low_USD)}</td>
          <td class="num">${fmtUSD0(r.Annual_Cost_High_USD)}</td>
          <td class="num"><strong>${fmtUSD(r.Annual_Cost_Mid_USD)}</strong></td>
          <td class="num">${fmtUSD(r.Monthly_Equiv_Mid_USD)}</td>
          <td>${esc(r.Primary_Cost_Driver)}</td>
          <td style="font-size:0.78rem;color:var(--muted);">${esc(r.Source_Citation)}</td>
        </tr>`).join("");
    }

    function renderUS() {
      const adults = DATA.us_burden.filter(r => r.Cohort === "Adults (18+)")
        .sort((a, b) => Number(b.Share_of_Cohort_Pct) - Number(a.Share_of_Cohort_Pct));
      const r = 74, cx = 105, cy = 105, sw = 26, circ = 2 * Math.PI * r;
      let off = 0;
      const slices = adults.map((a, i) => {
        const frac = Number(a.Share_of_Cohort_Pct) / 100;
        const len = frac * circ;
        const s = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${PALETTE[i]}" stroke-width="${sw}"
          stroke-dasharray="${len.toFixed(2)} ${circ.toFixed(2)}" stroke-dashoffset="${(-off).toFixed(2)}"
          transform="rotate(-90 ${cx} ${cy})"><title>${esc(a.Cost_Component)}: $${a.Annual_Total_Billions_USD}B (${a.Share_of_Cohort_Pct}%)</title></circle>`;
        off += len;
        return s;
      }).join("");
      document.getElementById("usDonut").innerHTML = `
        <svg viewBox="0 0 210 210" width="210" height="210">
          ${slices}
          <text x="${cx}" y="${cy - 4}" text-anchor="middle" font-size="10" fill="#64748b" font-weight="600">US ADULTS</text>
          <text x="${cx}" y="${cy + 16}" text-anchor="middle" font-size="18" fill="#0f172a" font-weight="700">$122.8B</text>
        </svg>`;
      document.getElementById("usAdultBars").innerHTML = adults.map((a, i) => `
        <div>
          <div class="bar-top">
            <span><strong>${esc(a.Cost_Component)}</strong></span>
            <span><strong>$${a.Annual_Total_Billions_USD}B</strong> (${a.Share_of_Cohort_Pct}%)</span>
          </div>
          <div class="bar-bg"><div class="bar-fill" style="width:${a.Share_of_Cohort_Pct}%;background:${PALETTE[i]}"></div></div>
        </div>`).join("");

      const directDetail = DATA.us_burden.filter(r => r.Cohort === "Direct Medical Detail");
      document.getElementById("usDirectBars").innerHTML = directDetail.map((d, i) => `
        <div>
          <div class="bar-top">
            <span><strong>${esc(d.Cost_Component)}</strong></span>
            <strong>${d.Share_of_Cohort_Pct}%</strong>
          </div>
          <div class="bar-bg"><div class="bar-fill" style="width:${d.Share_of_Cohort_Pct}%;background:${PALETTE[i]}"></div></div>
        </div>`).join("");

      const cohorts = [
        { name: "Adults (18+)", val: 122.8, pct: 78.7 },
        { name: "Children (5–11)", val: 19.4, pct: 12.4 },
        { name: "Adolescents (12–17)", val: 13.8, pct: 8.8 }
      ];
      document.getElementById("usCohortBars").innerHTML = cohorts.map((c, i) => `
        <div>
          <div class="bar-top"><span><strong>${c.name}</strong></span><span><strong>$${c.val.toFixed(1)}B</strong> (${c.pct}%)</span></div>
          <div class="bar-bg"><div class="bar-fill" style="width:${c.pct}%;background:${PALETTE[i]}"></div></div>
        </div>`).join("");
    }

    function renderVR() {
      const sorted = [...DATA.vr_pricing].sort((a, b) => Number(b.Monthly_Equiv_USD) - Number(a.Monthly_Equiv_USD));
      const maxV = Math.max(...sorted.map(r => Number(r.Monthly_Equiv_USD)), 1);
      document.getElementById("vrBars").innerHTML = sorted.map((r, i) => {
        const v = Number(r.Monthly_Equiv_USD);
        return `
          <div>
            <div class="bar-top">
              <span><strong>${esc(r.Product)}</strong> <span style="color:var(--muted);font-size:0.78rem;">(${esc(r.Target_Group)})</span></span>
              <strong>${fmtUSD(v)}/mo</strong>
            </div>
            <div class="bar-bg"><div class="bar-fill" style="width:${((v/maxV)*100).toFixed(1)}%;background:${PALETTE[i % PALETTE.length]}"></div></div>
          </div>`;
      }).join("");
      document.getElementById("vrTable").innerHTML = sorted.map(r => `
        <tr>
          <td><strong>${esc(r.Product)}</strong><div style="font-size:0.74rem;color:var(--muted);">${esc(r.Billing_Model)}</div></td>
          <td>${esc(r.Target_Group)}</td>
          <td class="num"><strong>${fmtUSD(r.Monthly_Equiv_USD)}</strong></td>
          <td class="num">${fmtUSD(r.Annual_Equiv_USD)}</td>
          <td style="font-size:0.78rem;">${esc(r.Insurance_Eligible)}</td>
        </tr>`).join("");
      updateVol();
    }

    function updateVol() {
      const n = Number(document.getElementById("volSlider").value);
      document.getElementById("volLabel").textContent = `${n} patients / month`;
      const entry = (110 / 3) / n;
      const high = (330 / 3) / n;
      document.getElementById("volResult").innerHTML =
        `<span>Entry Tier ($36.67/mo): <strong style="color:var(--text);">${fmtUSD(entry)} / patient / mo</strong></span>` +
        `<span>High Tier ($110.00/mo): <strong style="color:var(--text);">${fmtUSD(high)} / patient / mo</strong></span>`;
    }

    function renderMENA() {
      const rows = DATA.mena;
      const w = 780, rowH = 38, padL = 260, padR = 56, padT = 26, maxP = 16;
      const h = padT + rows.length * rowH + 24;
      const plotW = w - padL - padR;
      const xOf = v => padL + (v / maxP) * plotW;

      const ticks = [0, 4, 8, 12, 16].map(t => `
        <line x1="${xOf(t)}" y1="${padT - 6}" x2="${xOf(t)}" y2="${h - 24}" stroke="#e2e8f0" stroke-dasharray="3,3" />
        <text x="${xOf(t)}" y="${padT - 10}" text-anchor="middle" font-size="11" fill="#64748b">${t}%</text>`).join("");

      const lines = rows.map((r, i) => {
        const y = padT + i * rowH + rowH / 2;
        const lo = Number(r.Prevalence_Low_Pct), hi = Number(r.Prevalence_High_Pct), pt = Number(r.Prevalence_Point_Pct);
        return `
          <g>
            <text x="${padL - 12}" y="${y + 4}" text-anchor="end" font-size="12" fill="#0f172a" font-weight="600">${esc(r.Region_or_Country)}</text>
            <line x1="${xOf(lo)}" y1="${y}" x2="${xOf(hi)}" y2="${y}" stroke="#0f766e" stroke-width="5" stroke-linecap="round" opacity="0.55">
              <title>${esc(r.Region_or_Country)}: ${lo}%–${hi}% (point ${pt}%)</title>
            </line>
            <circle cx="${xOf(pt)}" cy="${y}" r="6" fill="#0f766e" stroke="#fff" stroke-width="2">
              <title>Point estimate: ${pt}%</title>
            </circle>
            <text x="${w - padR + 10}" y="${y + 4}" font-size="11" fill="#334155" font-weight="700">${pt.toFixed(1)}%</text>
          </g>`;
      }).join("");

      document.getElementById("menaRangeChart").innerHTML = `<svg viewBox="0 0 ${w} ${h}" width="100%" style="min-width:620px;">${ticks}${lines}</svg>`;

      document.getElementById("menaTable").innerHTML = rows.map(r => `
        <tr>
          <td><strong>${esc(r.Region_or_Country)}</strong></td>
          <td class="num"><strong>${Number(r.Prevalence_Point_Pct).toFixed(1)}%</strong></td>
          <td>${esc(r.Public_Healthcare_Coverage)}</td>
          <td>${esc(r.Out_of_Pocket_Pressure)}</td>
          <td>${esc(r.Primary_Barriers)}</td>
          <td style="font-size:0.78rem;color:var(--muted);">${esc(r.Source_Citation)}</td>
        </tr>`).join("");
    }

    function renderSources() {
      const q = document.getElementById("sourceSearch").value.trim().toLowerCase();
      const all = [
        ...DATA.global_costs.map(r => ({ ds: "Global Costs", item: `${r.Country} (${r.Cost_Perspective})`, metric: `${fmtUSD0(r.Annual_Cost_Mid_USD)}/yr`, src: r.Source_Citation })),
        ...DATA.us_burden.map(r => ({ ds: "US Burden", item: `${r.Cohort} — ${r.Cost_Component}`, metric: `${r.Share_of_Cohort_Pct}%`, src: r.Source_Citation })),
        ...DATA.vr_pricing.map(r => ({ ds: "VR/Digital Pricing", item: r.Product, metric: `${fmtUSD(r.Monthly_Equiv_USD)}/mo`, src: r.Source_Citation })),
        ...DATA.mena.map(r => ({ ds: "Arab/MENA Prevalence", item: r.Region_or_Country, metric: `${r.Prevalence_Point_Pct}%`, src: r.Source_Citation }))
      ].filter(r => !q || `${r.ds} ${r.item} ${r.metric} ${r.src}`.toLowerCase().includes(q));

      document.getElementById("sourcesTable").innerHTML = all.map(r => `
        <tr>
          <td><span class="pill pill-direct">${esc(r.ds)}</span></td>
          <td><strong>${esc(r.item)}</strong></td>
          <td class="num">${esc(r.metric)}</td>
          <td style="font-size:0.8rem;color:var(--muted);">${esc(r.src)}</td>
        </tr>`).join("");
    }

    document.querySelectorAll(".tab-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById("panel-" + btn.dataset.tab).classList.add("active");
      });
    });

    document.getElementById("globalPerspective").addEventListener("change", renderGlobal);
    document.getElementById("globalUnit").addEventListener("change", renderGlobal);
    document.getElementById("volSlider").addEventListener("input", updateVol);
    document.getElementById("sourceSearch").addEventListener("input", renderSources);

    renderKPIs();
    renderGlobal();
    renderUS();
    renderVR();
    renderMENA();
    renderSources();
  </script>
</body>
</html>
"""


def main() -> None:
    root = Path(__file__).parent
    data_dir = root / "data"
    payload: dict[str, Any] = {
        "global_costs": load_csv(data_dir / "real_adhd_costs_by_country.csv"),
        "us_burden": load_csv(data_dir / "real_us_adhd_economic_burden.csv"),
        "vr_pricing": load_csv(data_dir / "real_vr_digital_adhd_pricing.csv"),
        "mena": load_csv(data_dir / "real_arab_mena_adhd_data.csv"),
    }
    injected = json.dumps(payload).replace("</", "<\\/")
    html = HTML_TEMPLATE.replace("__REAL_DATA_JSON__", injected)
    out = root / "dashboard.html"
    out.write_text(html, encoding="utf-8")
    print(f"Built real-data interactive dashboard -> {out} ({len(html):,} bytes)")


if __name__ == "__main__":
    main()
