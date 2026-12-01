"""
Builds the standalone, zero-backend GitHub Pages web application (`index.html`)
for DEXPI + Vision AI-Assisted Process Safety (HAZOP, MOC & Isolation Plans).

Embeds all 4 generated DEXPI 1.3 / Proteus XML 4.1 South Pars unit models so the
website works 100% client-side on GitHub Pages (https://<user>.github.io/<repo>/)
as well as when opened locally via double-click, including:
  - Browser-side P&ID Image (PNG/JPG) & PDF Upload (PDF.js + Tesseract.js OCR + Canvas CV)
  - Optional Direct-from-Browser Multimodal Vision LLM (OpenAI / OpenRouter / Gemini)
  - Native DOMParser DEXPI XML Upload & Export
  - Interactive SVG DEXPI Process & Safety Knowledge Graph
  - IEC 61882 HAZOP Worksheet + Excel CSV Export + Print/PDF Safety Report
  - Management of Change (MOC) Upstream/Downstream Graph Impact Analyzer
  - Maintenance Isolation Plan (LOTO, DBB & Positive Blinding) Generator
  - Bilingual UI (English default for LinkedIn + 1-click Persian / فارسی)
"""

from __future__ import annotations

import json
from pathlib import Path

from dexpi_generator import generate_all_dexpi_files

BASE_DIR = Path(__file__).parent
DEXPI_DIR = BASE_DIR / "data" / "dexpi"


def build_index_html() -> Path:
    xml_files = generate_all_dexpi_files(DEXPI_DIR)
    embedded_xml: dict[str, str] = {}
    for xf in xml_files:
        embedded_xml[xf.stem] = xf.read_text(encoding="utf-8")

    # Escape </script> safely inside inline JSON
    embedded_json = json.dumps(embedded_xml, ensure_ascii=False).replace("</", "<\\/")

    html = HTML_TEMPLATE.replace("__EMBEDDED_DEXPI_XML__", embedded_json)
    out_path = BASE_DIR / "index.html"
    out_path.write_text(html, encoding="utf-8")
    return out_path


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" dir="ltr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>DEXPI-AI-PHA — AI-Assisted P&amp;ID Recognition, HAZOP, MOC &amp; Isolation Plans</title>
  <meta name="description" content="Open-source AI-assisted Process Hazard Analysis platform using DEXPI 1.3 / Proteus XML 4.1, P&ID symbol recognition, and LLMs for HAZOP (IEC 61882), MOC, and Maintenance Isolation Plans (LOTO)." />
  <style>
    :root {
      --bg: #070d19;
      --panel: #0f172a;
      --panel2: #162138;
      --border: #243554;
      --text: #e8f0fe;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --accent2: #818cf8;
      --green: #22c55e;
      --amber: #f59e0b;
      --red: #ef4444;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Tahoma, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
    }
    header {
      background: linear-gradient(135deg, #0b1326 0%, #172554 100%);
      border-bottom: 1px solid var(--border);
      padding: 12px 22px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }
    .brand h1 { margin: 0; font-size: 1.12rem; color: #fff; display: flex; align-items: center; gap: 8px; }
    .brand p { margin: 2px 0 0; font-size: 0.76rem; color: var(--accent); }
    .toolbar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }

    select, input, textarea, button, .btn-label {
      background: var(--panel2);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 7px 11px;
      font-family: inherit;
      font-size: 12.5px;
    }
    button, .btn-label {
      cursor: pointer;
      font-weight: 600;
      transition: 0.15s;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      text-decoration: none;
    }
    button.primary, .btn-label.primary { background: #0284c7; border-color: #38bdf8; color: #fff; }
    button.accent { background: #4f46e5; border-color: #818cf8; color: #fff; }
    button.success { background: #15803d; border-color: #22c55e; color: #fff; }
    button.warn { background: #b45309; border-color: #f59e0b; color: #fff; }
    button:hover, .btn-label:hover { filter: brightness(1.13); }

    .container { max-width: 1460px; margin: 0 auto; padding: 14px 20px 44px; }

    .std-strip {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 12px;
      font-size: 11.5px;
      color: var(--muted);
      align-items: center;
    }
    .std-chip {
      background: #111c33;
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 3px 10px;
      color: #cbd5e1;
    }

    .upload-hero {
      background: linear-gradient(135deg, rgba(2,132,199,0.18), rgba(79,70,229,0.14));
      border: 2px dashed #38bdf8;
      border-radius: 14px;
      padding: 16px 20px;
      margin-bottom: 14px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      transition: 0.2s;
    }
    .upload-hero.dragover { background: rgba(56,189,248,0.22); border-color: #22c55e; }
    .upload-hero h2 { margin: 0 0 3px; font-size: 15.5px; color: #fff; }
    .upload-hero p { margin: 0; font-size: 12.5px; color: var(--muted); max-width: 820px; }

    .llm-drawer {
      background: #0d162a;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px 16px;
      margin-bottom: 14px;
      display: none;
    }
    .llm-drawer.open { display: block; }

    .stats-row {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
      gap: 10px;
      margin-bottom: 14px;
    }
    .stat-card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 14px;
    }
    .stat-card .label { font-size: 11px; color: var(--muted); }
    .stat-card .value { font-size: 20px; font-weight: 700; color: var(--accent); }

    .tabs { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
    .tab-btn {
      background: var(--panel);
      border: 1px solid var(--border);
      color: var(--muted);
      padding: 9px 15px;
      border-radius: 10px;
    }
    .tab-btn.active { background: #1e3a8a; border-color: var(--accent); color: #fff; }
    .tab-content {
      display: none;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
    }
    .tab-content.active { display: block; }

    .controls-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-bottom: 12px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }

    .graph-panel {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 12px;
      margin-top: 16px;
    }
    .graph-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 8px;
    }
    .legend-pills { display: flex; gap: 10px; flex-wrap: wrap; font-size: 11px; color: var(--muted); }
    .pill { display: inline-flex; align-items: center; gap: 5px; }
    .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }

    #graphWrap {
      width: 100%;
      overflow-x: auto;
      background: #060b14;
      border: 1px solid #1e2d4a;
      border-radius: 10px;
      padding: 6px;
    }
    #eqInspector {
      margin-top: 8px;
      padding: 9px 12px;
      background: var(--panel2);
      border-radius: 8px;
      font-size: 12px;
      color: var(--muted);
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      align-items: center;
    }

    .table-wrap { width: 100%; overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 12.2px; margin-top: 10px; min-width: 720px; }
    th, td { border: 1px solid var(--border); padding: 7px 9px; vertical-align: top; }
    html[dir="ltr"] th, html[dir="ltr"] td { text-align: left; }
    html[dir="rtl"] th, html[dir="rtl"] td { text-align: right; }
    th { background: #162440; color: var(--accent); font-weight: 600; }
    tr:nth-child(even) { background: rgba(255,255,255,0.015); }

    .badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 700; }
    .badge-LOW { background: rgba(34,197,94,0.18); color: #4ade80; border: 1px solid #22c55e; }
    .badge-MEDIUM { background: rgba(245,158,11,0.18); color: #fbbf24; border: 1px solid #f59e0b; }
    .badge-HIGH { background: rgba(249,115,22,0.2); color: #fb923c; border: 1px solid #f97316; }
    .badge-CRITICAL { background: rgba(239,68,68,0.22); color: #f87171; border: 1px solid #ef4444; }
    .code-tag {
      font-family: Consolas, monospace;
      background: #0b1324;
      border: 1px solid #26395c;
      color: #7dd3fc;
      padding: 1px 6px;
      border-radius: 5px;
      font-size: 11px;
      display: inline-block;
      margin: 2px;
      direction: ltr;
      white-space: nowrap;
    }
    .card {
      background: var(--panel2);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px 15px;
      margin-bottom: 10px;
    }
    .warning-box {
      background: rgba(239,68,68,0.12);
      border: 1px solid #ef4444;
      border-radius: 8px;
      padding: 9px 12px;
      margin-bottom: 8px;
      color: #fecaca;
      font-size: 12.8px;
    }
    .rec-box {
      background: rgba(34,197,94,0.10);
      border: 1px solid #22c55e;
      border-radius: 8px;
      padding: 9px 12px;
      margin-bottom: 8px;
      color: #dcfce7;
      font-size: 12.8px;
    }
    .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 14px; }
    pre {
      background: #060b14;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px;
      max-height: 440px;
      overflow: auto;
      font-size: 11.5px;
      direction: ltr;
      text-align: left;
      color: #bae6fd;
    }
    .annotated-img {
      width: 100%;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: #fff;
      cursor: zoom-in;
    }
    ul { margin: 4px 0; padding-inline-start: 18px; }
    footer {
      margin-top: 28px;
      padding-top: 14px;
      border-top: 1px solid var(--border);
      font-size: 12px;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 10px;
    }
    footer a { color: var(--accent); text-decoration: none; }
    @media print {
      header, .upload-hero, .tabs, .controls-bar, .llm-drawer, footer { display: none !important; }
      body { background: #fff; color: #000; }
      .card, .tab-content, .graph-panel { background: #fff; border: 1px solid #ccc; color: #000; }
      th { background: #eee; color: #000; }
    }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <h1>🧠 DEXPI-AI-PHA — AI-Assisted HAZOP, MOC &amp; Isolation Plans</h1>
      <p id="brandSub">P&amp;ID Symbol Recognition + Open DEXPI 1.3 / Proteus XML 4.1 + LLM Process Safety Engineering</p>
    </div>
    <div class="toolbar">
      <select id="modelSelect" title="Select Plant Unit DEXPI Model"></select>
      <label class="btn-label" title="Upload any DEXPI 1.3 / Proteus XML 4.1 file">
        📄 Upload DEXPI XML
        <input id="xmlUpload" type="file" accept=".xml" style="display:none" />
      </label>
      <select id="langSelect" title="UI & Report Language">
        <option value="en">English (Global / LinkedIn)</option>
        <option value="fa">فارسی + English Tags</option>
      </select>
      <button onclick="toggleLLMDrawer()">⚙️ Vision / LLM API</button>
      <button class="accent" onclick="window.print()">🖨️ Print / PDF</button>
      <a class="btn-label primary" href="https://github.com/sepehrshams/DEXPI-AI-HAZOP-Assistant" target="_blank" rel="noopener">⭐ GitHub Repo</a>
    </div>
  </header>

  <div class="container">
    <div class="std-strip">
      <span class="std-chip">📐 DEXPI 1.3 / Proteus XML 4.1</span>
      <span class="std-chip">🛡️ IEC 61882 HAZOP</span>
      <span class="std-chip">🏷️ ISA-5.1 &amp; ISO-10628 Symbols</span>
      <span class="std-chip">🔄 Management of Change (MOC)</span>
      <span class="std-chip">🔒 LOTO / DBB Positive Isolation</span>
      <span class="std-chip">🏭 Reference Models: South Pars Phases 9 &amp; 10 (Units 101, 102, 104, 105)</span>
    </div>

    <!-- Optional Live Vision / LLM API Drawer -->
    <div id="llmDrawer" class="llm-drawer">
      <div style="display:flex; flex-wrap:wrap; gap:10px; align-items:center;">
        <strong>AI Inference Mode:</strong>
        <select id="llmMode">
          <option value="offline">Built-in Browser Engine (100% Free, Zero API Key — Tesseract OCR + DEXPI Graph Reasoning)</option>
          <option value="live">Live Multimodal LLM (OpenAI / OpenRouter / Gemini OpenAI-Compat / Local Ollama)</option>
        </select>
        <input id="llmBaseUrl" type="text" value="https://api.openai.com/v1" placeholder="API Base URL" style="min-width:240px;" />
        <input id="llmModel" type="text" value="gpt-4o-mini" placeholder="Model (gpt-4o-mini / gpt-4o)" style="width:165px;" />
        <input id="llmApiKey" type="password" placeholder="API Key (stored in memory only)" style="width:210px;" />
      </div>
      <div style="font-size:11.5px; color:var(--muted); margin-top:6px;">
        Privacy Note: All processing runs directly in your browser. Your API key is never sent anywhere except the LLM endpoint you specify.
      </div>
    </div>

    <!-- HERO: Upload P&ID Image or PDF -->
    <div id="dropZone" class="upload-hero">
      <div>
        <h2 id="heroTitle">📷 Upload Any P&amp;ID / PFD Image (PNG, JPG) or PDF Drawing</h2>
        <p id="heroDesc">Drop a process drawing here to automatically detect process &amp; safety symbols (<code>ESDV, SDV, BDV, PSV, PRV, KV, PT, LT, TT, AI, GD, ESD1, SD2, SD3</code>), explain what process is happening, flag safety hazards &amp; recommendations, and synthesize a DEXPI Proteus XML model for HAZOP, MOC, and LOTO Isolation Plans.</p>
      </div>
      <div style="display:flex; gap:10px; align-items:center; flex-wrap:wrap;">
        <label class="btn-label primary" style="padding:10px 18px; font-size:13.5px;">
          ⬆️ Upload P&amp;ID Image / PDF
          <input id="drawingUpload" type="file" accept=".png,.jpg,.jpeg,.webp,.bmp,.pdf" style="display:none" />
        </label>
        <button class="accent" onclick="runDemoSyntheticDrawing()">⚡ Try Live Sample P&amp;ID</button>
        <span id="uploadStatus" style="font-size:12px; color:#7dd3fc;"></span>
      </div>
    </div>

    <!-- KPI Stats -->
    <div class="stats-row" id="statsRow"></div>

    <!-- Workflow Tabs -->
    <div class="tabs">
      <button id="tabBtn-vision" class="tab-btn active" onclick="openTab('vision', this)">0. P&amp;ID Symbol &amp; Process Recognition</button>
      <button id="tabBtn-hazop" class="tab-btn" onclick="openTab('hazop', this)">1. AI-Assisted HAZOP (IEC 61882)</button>
      <button id="tabBtn-moc" class="tab-btn" onclick="openTab('moc', this)">2. Management of Change (MOC)</button>
      <button id="tabBtn-isolation" class="tab-btn" onclick="openTab('isolation', this)">3. Maintenance Isolation Plan (LOTO)</button>
      <button id="tabBtn-xml" class="tab-btn" onclick="openTab('xml', this)">4. DEXPI Proteus XML &amp; SIS Interlocks</button>
    </div>

    <!-- TAB 0: P&ID VISION -->
    <div id="tab-vision" class="tab-content active">
      <div id="visionOutput">
        <div class="card">
          <strong>Ready to inspect your P&amp;ID / PFD drawing!</strong>
          <p style="margin:6px 0 0; color:var(--muted); font-size:13px;">
            Upload any P&amp;ID image or PDF above (or click <b>⚡ Try Live Sample P&amp;ID</b>) to see automated symbol bounding boxes, process explanation, safety hazards, engineering recommendations, and one-click DEXPI XML generation — or switch straight to Tabs <b>1–4</b> to explore the 4 pre-loaded South Pars Phases 9 &amp; 10 DEXPI models!
          </p>
        </div>
      </div>
    </div>

    <!-- TAB 1: HAZOP -->
    <div id="tab-hazop" class="tab-content">
      <div class="controls-bar">
        <label><strong>HAZOP Node:</strong></label>
        <select id="hazopNodeSelect"></select>
        <button class="primary" onclick="runHazop()">🚀 Run AI-Assisted HAZOP</button>
        <button class="success" onclick="downloadHazopCsv()">📥 Export Excel (CSV)</button>
        <span id="hazopStatus" style="font-size:12px; color:var(--muted);"></span>
      </div>
      <div id="hazopOutput"></div>
    </div>

    <!-- TAB 2: MOC -->
    <div id="tab-moc" class="tab-content">
      <div class="controls-bar">
        <label><strong>Target Equipment:</strong></label>
        <select id="mocEqSelect"></select>
        <label><strong>Change Type:</strong></label>
        <select id="mocType">
          <option value="Pressure / Operating Envelope Increase">Pressure / Operating Envelope Increase</option>
          <option value="Temporary Bypass / Safeguard Override">Temporary Bypass / Safeguard Override</option>
          <option value="Temperature / Thermal Limit Change">Temperature / Thermal Limit Change</option>
          <option value="Equipment / Control Setpoint Modification">Equipment / Control Setpoint Modification</option>
        </select>
        <label><strong>P (bara):</strong></label>
        <input id="mocP" type="number" step="0.5" placeholder="Proposed P" style="width:110px;" />
        <label><strong>T (°C):</strong></label>
        <input id="mocT" type="number" step="1" placeholder="Proposed T" style="width:105px;" />
      </div>
      <div style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:12px;">
        <textarea id="mocDesc" rows="2" style="flex:1; min-width:280px;" placeholder="Describe the proposed engineering change (e.g., Temporary bypass of Mercury Guard Reactor 104-R-102 during adsorbent changeout)..."></textarea>
        <button class="primary" onclick="runMoc()">🔍 Analyze MOC Graph Impact</button>
        <button onclick="fillPresetMoc()">⚡ Load Unit Preset</button>
      </div>
      <div id="mocOutput"></div>
    </div>

    <!-- TAB 3: ISOLATION -->
    <div id="tab-isolation" class="tab-content">
      <div class="controls-bar">
        <label><strong>Equipment to Isolate:</strong></label>
        <select id="isoEqSelect"></select>
        <label><strong>Maintenance Scope:</strong></label>
        <select id="isoScope">
          <option value="Internal Inspection / Confined Space Vessel Entry">Internal Inspection / Confined Space Entry</option>
          <option value="Hot Work / Welding on Nozzle or Shell">Hot Work / Welding</option>
          <option value="Mechanical Seal / Rotating Equipment Overhaul">Mechanical Seal / Pump or Compressor Overhaul</option>
          <option value="Catalyst / Molecular Sieve Replacement">Catalyst / Molecular Sieve Replacement</option>
        </select>
        <button class="warn" onclick="runIsolation()">🔒 Generate LOTO &amp; Blinding Plan</button>
      </div>
      <div id="isoOutput"></div>
    </div>

    <!-- TAB 4: DEXPI XML -->
    <div id="tab-xml" class="tab-content">
      <div class="controls-bar">
        <button class="primary" onclick="downloadCurrentDexpiXml()">💾 Download DEXPI Proteus XML (.xml)</button>
        <span style="font-size:12px; color:var(--muted);">Standards-compliant DEXPI 1.3 / Proteus XML 4.1 PlantModel with POSC Caesar RDL URIs.</span>
      </div>
      <div class="grid-2">
        <div>
          <h3 style="margin-top:0;">DEXPI 1.3 / Proteus XML 4.1 Source</h3>
          <pre id="xmlViewer"></pre>
        </div>
        <div>
          <h3 style="margin-top:0;">Parsed Instrumentation &amp; SIS Interlocks</h3>
          <div id="instTableWrap"></div>
        </div>
      </div>
    </div>

    <!-- Interactive DEXPI Knowledge Graph -->
    <div class="graph-panel">
      <div class="graph-header">
        <div>
          <strong id="unitTitle" style="font-size:15px;">DEXPI Process &amp; Safety Knowledge Graph</strong>
          <div id="unitDesc" style="font-size:12px; color:var(--muted);"></div>
        </div>
        <div class="legend-pills">
          <span class="pill"><span class="dot" style="background:#38bdf8"></span>Equipment</span>
          <span class="pill"><span class="dot" style="background:#f59e0b"></span>Sour / H2S</span>
          <span class="pill"><span class="dot" style="background:#22d3ee"></span>Cryogenic (&lt;0°C)</span>
          <span class="pill"><span class="dot" style="background:#ef4444"></span>Relief / Flare / Drain</span>
          <span class="pill"><span class="dot" style="background:#22c55e"></span>Active MOC / LOTO Highlight</span>
        </div>
      </div>
      <div id="graphWrap">
        <svg id="pidSvg" width="1360" height="360"></svg>
      </div>
      <div id="eqInspector">Click any equipment node in the DEXPI Knowledge Graph to inspect Design/Operating P&amp;T, piping connections, and select it for MOC or Maintenance Isolation.</div>
    </div>

    <footer>
      <div>
        <strong>DEXPI-AI-PHA</strong> — Open Process Safety Platform (DEXPI 1.3 / Proteus 4.1 + IEC 61882 HAZOP + MOC + LOTO).
      </div>
      <div>
        Full Python FastAPI + OpenCV + NetworkX Source Code:
        <a href="https://github.com/sepehrshams/DEXPI-AI-HAZOP-Assistant" target="_blank" rel="noopener">github.com/sepehrshams/DEXPI-AI-HAZOP-Assistant</a>
      </div>
    </footer>
  </div>

  <!-- Optional CDN libraries for Browser-side PDF rendering & OCR (gracefully handled if offline) -->
  <script src="https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/build/pdf.min.js" defer></script>
  <script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js" defer></script>

<script>
// =============================================================================
// EMBEDDED SOUTH PARS PHASES 9 & 10 DEXPI 1.3 / PROTEUS XML 4.1 MODELS
// =============================================================================
const EMBEDDED_XML = __EMBEDDED_DEXPI_XML__;

const MODELS = {};      // model_id -> parsed plant object
let CURRENT_MODEL = "";
let CURRENT_PLANT = null;
let LAST_HAZOP_RESULTS = [];
let HIGHLIGHT_EQ = new Set();
let HIGHLIGHT_LINES = new Set();

// =============================================================================
// SYMBOL KNOWLEDGE BASE (South Pars 6340S Legend 0001-0013D + ISA-5.1)
// =============================================================================
const EQ_CODES = {
  A: { en: "Air Cooler", fa: "ایرکولر", cls: "AirCooler", role: "Air-cooled condensation / process cooling" },
  B: { en: "Boiler", fa: "بویلر", cls: "FiredHeater", role: "Steam generation" },
  C: { en: "Column / Tower", fa: "برج جذب/احیا/تقطیر", cls: "Column", role: "Mass transfer, absorption or fractionation" },
  D: { en: "Drum / Separator", fa: "درام / سپراتور", cls: "Drum", role: "Gas-liquid / 3-phase separation" },
  E: { en: "Heat Exchanger / Cold Box", fa: "مبدل حرارتی / کلدباکس", cls: "HeatExchanger", role: "Heat transfer, chilling or reboiling" },
  F: { en: "Filter / Coalescer", fa: "فیلتر / کوالسر", cls: "Filter", role: "Solids & mist coalescing filtration" },
  H: { en: "Fired Furnace / Heater", fa: "کوره احتراقی", cls: "FiredHeater", role: "Direct fired heating (e.g. 280°C regen)" },
  K: { en: "Compressor / Blower", fa: "کمپرسور", cls: "Compressor", role: "Gas compression" },
  P: { en: "Pump", fa: "پمپ", cls: "Pump", role: "Liquid transfer & pressurization" },
  R: { en: "Reactor / Adsorber Bed", fa: "راکتور / غربال مولکولی / جیوه‌گیر", cls: "Reactor", role: "Adsorption (H2O / Hg) or catalytic reaction" },
  T: { en: "Storage Tank", fa: "مخزن ذخیره", cls: "StorageTank", role: "Low-pressure N2-blanketed storage" },
  U: { en: "Package Unit", fa: "پکیج فرایندی", cls: "PackageUnit", role: "Packaged skid unit" },
  X: { en: "Turbo-Expander", fa: "توربواکسپندر", cls: "Expander", role: "Cryogenic isentropic gas expansion" },
};

const SAFETY_VALVES = {
  ESDV: { cat: "Safety Shutdown Valve", en: "Emergency Shutdown Valve", fa: "شیر قطع اضطراری (ESDV)", role: "Fast unit isolation at Battery Limit / outside Fire Zone on ESD1/USS (FC, TSO)." },
  SDV:  { cat: "Safety Shutdown Valve", en: "Shutdown Valve", fa: "شیر قطع حفاظتی (SDV)", role: "Automated SD2/SD3 isolation against gas blowby (LALL) or carryover (LAHH)." },
  BDV:  { cat: "Safety Depressurization", en: "Blowdown Valve", fa: "شیر تخلیه اضطراری به فلر (BDV)", role: "Emergency depressurization (EDP1) to flare via RO; Fail Open (FO)." },
  PSV:  { cat: "Pressure Relief", en: "Pressure Safety Valve", fa: "شیر اطمینان فشار (PSV)", role: "Last mechanical defense against overpressure (Blocked Outlet / Fire Case; CSO locks)." },
  PRV:  { cat: "Pressure/Vacuum Relief", en: "Pressure/Vacuum Relief Valve", fa: "شیر تنفسی فشار/خلأ (PRV)", role: "Protects fixed-roof tanks from overpressure and vacuum implosion (-5/+25 mbar)." },
  TSV:  { cat: "Thermal Relief", en: "Thermal Relief Valve", fa: "شیر انبساط حرارتی (TSV)", role: "Relieves trapped liquid thermal expansion in lines/exchangers." },
  KV:   { cat: "Sequential Valve", en: "Sequential Orbit Valve", fa: "شیر ترتیبی Orbit (KV)", role: "Tight-shutoff cyclic bed switching on Molecular Sieve driers." },
  MOV:  { cat: "Motor Operated Valve", en: "Motor Operated Valve", fa: "شیر موتوردار برقی (MOV)", role: "Remote open/close on large-diameter lines." },
  LV:   { cat: "Control Valve", en: "Level Control Valve", fa: "شیر کنترل سطح (LV)", role: "Maintains drum/column liquid seal." },
  PV:   { cat: "Control Valve", en: "Pressure / JT Control Valve", fa: "شیر کنترل فشار / JT (PV)", role: "Regulates pressure or JT expansion on expander trip." },
  FV:   { cat: "Control Valve", en: "Flow Control Valve", fa: "شیر کنترل دبی (FV)", role: "Controls feed, solvent, reflux or steam flow." },
  TV:   { cat: "Control Valve", en: "Temperature Control Valve", fa: "شیر کنترل دما (TV)", role: "Controls heat exchanger / reboiler duty." },
  PCV:  { cat: "Self-Acting Regulator", en: "Self-Acting Pressure Regulator", fa: "رگولاتور فشار (PCV)", role: "N2 tank blanketing / fuel gas regulation." },
  RO:   { cat: "Safety Orifice", en: "Restriction Orifice", fa: "اوریفیس محدودکننده (RO)", role: "Limits blowdown rate to flare against surge & auto-refrigeration." },
};

const INTERLOCKS = {
  USS:  { en: "Ultimate Safety System", fa: "سیستم ایمنی نهایی (USS)", role: "Plant-wide highest-level shutdown." },
  ESD1: { en: "Emergency Shutdown Level 1", fa: "توقف اضطراری سطح ۱ (ESD1)", role: "Full unit isolation on fire/major release." },
  SD2:  { en: "Shutdown Level 2", fa: "توقف سطح ۲ (SD2)", role: "Train/section isolation." },
  SD3:  { en: "Shutdown Level 3", fa: "توقف سطح ۳ (SD3)", role: "Single equipment protection trip." },
  EDP1: { en: "Emergency Depressurization", fa: "تخلیه فشار اضطراری (EDP1)", role: "Opens BDVs to flare during fire." },
  HIPS: { en: "High Integrity Protection System", fa: "حفاظت فشار بالا (HIPS)", role: "High-SIL overpressure isolation." },
  UCP:  { en: "Unit Control Panel", fa: "پنل کنترل محلی (UCP)", role: "Overspeed, vibration & anti-surge trips." },
  "2OO3": { en: "2oo3 Safety Voting", fa: "منطق رأی‌گیری ۲ از ۳ (2oo3)", role: "High-availability fault-tolerant safety logic." },
  CSO:  { en: "Car Seal Open", fa: "قفل سربی باز (CSO)", role: "Ensures PSV/BDV paths remain open." },
  CSC:  { en: "Car Seal Closed", fa: "قفل سربی بسته (CSC)", role: "Prevents unintended bypass/drain opening." },
  TSO:  { en: "Tight Shut-Off", fa: "آب‌بندی کامل (TSO)", role: "Zero-leakage safety isolation." },
};

const INST_CODES = {
  PT: "Pressure Transmitter", PI: "Pressure Indicator", PIC: "Pressure Controller", PG: "Local Pressure Gauge", PAHH: "High-High Pressure Trip",
  PDT: "Diff. Pressure Transmitter (Foaming/Plugging)", PDG: "Local Diff. Pressure Gauge", PDI: "Diff. Pressure Indicator",
  LT: "Level Transmitter", LI: "Level Indicator", LIC: "Level Controller", LG: "Local Level Gauge", LAHH: "High-High Level Trip (Carryover)", LALL: "Low-Low Level Trip (Gas Blowby)",
  FT: "Flow Transmitter", FI: "Flow Indicator", FIC: "Flow Controller",
  TT: "Temperature Transmitter", TI: "Temperature Indicator", TIC: "Temperature Controller", TAHH: "High-High Temp Trip", TALL: "Low-Low Temp Trip (Brittle Fracture)",
  AI: "Online Analyzer (H2O/H2S/Hg)", AE: "Analyzer Sensor", GD: "Gas Leak Detector (Cold Box/Fire&Gas)", CC: "Corrosion Coupon", ER: "ER Corrosion Probe",
};

const SVC_CODES = {
  G: "Hydrocarbon Gas", L: "Hydrocarbon Liquid", HC: "Two-Phase HC", AM: "MDEA Amine", GM: "MEG Glycol",
  ME: "Methanol (Anti-Hydrate)", PR: "Propane Refrigerant", FG: "Fuel Gas", SL: "LP Steam", SW: "Sea Water",
  WS: "Sour Water (H2S)", FA9: "HP Wet Flare (Phase 9)", FS9: "Sour Gas Flare", FC9: "HP Cold Flare",
  FT9: "MP Cold Flare", FB9: "LP Cold Flare", DR: "Closed HC Drain", DA: "Closed Amine Drain",
  DP: "Closed Cold Drain", MD: "Closed MEG Drain",
};

// =============================================================================
// NATIVE BROWSER DEXPI 1.3 / PROTEUS XML 4.1 PARSER (DOMParser)
// =============================================================================
function getGenericAttrs(el) {
  const attrs = {};
  for (const ch of el.children) {
    if (ch.localName === "GenericAttributes") {
      for (const ga of ch.children) {
        if (ga.localName === "GenericAttribute") {
          const name = ga.getAttribute("Name");
          const val = ga.getAttribute("Value") || "";
          const fmt = ga.getAttribute("Format") || "string";
          if (!name) continue;
          attrs[name] = (fmt === "double" && val !== "" && !isNaN(Number(val))) ? Number(val) : val;
        }
      }
    }
  }
  return attrs;
}

function parseDexpiXml(xmlText) {
  const doc = new DOMParser().parseFromString(xmlText, "application/xml");
  const parseErr = doc.querySelector("parsererror");
  if (parseErr) throw new Error("Invalid XML: " + parseErr.textContent);

  const root = doc.documentElement;
  const plant = { metadata: {}, equipment: {}, piping: {}, components: {}, instrumentation: {}, rawXml: xmlText };

  for (const el of root.children) {
    const ln = el.localName;
    if (ln === "PlantInformation") {
      const m = {};
      for (const a of el.attributes) m[a.name] = a.value;
      Object.assign(m, getGenericAttrs(el));
      plant.metadata = m;
    } else if (ln === "Equipment") {
      const id = el.getAttribute("ID") || el.getAttribute("TagName");
      const ga = getGenericAttrs(el);
      const tag = el.getAttribute("TagName") || ga.TagNameAssignmentClass || id;
      plant.equipment[id] = { id, tag, class: el.getAttribute("ComponentClass") || "Equipment", uri: el.getAttribute("ComponentClassURI") || "", ...ga };
    } else if (ln === "PipingNetworkSystem") {
      const id = el.getAttribute("ID");
      const ga = getGenericAttrs(el);
      const lineNumber = ga.LineNumber || el.getAttribute("TagName") || id;
      let fromId = "", toId = "";
      const comps = [];
      for (const sub of el.children) {
        if (sub.localName === "PipingNetworkSegment") {
          for (const sc of sub.children) {
            if (sc.localName === "Connection") {
              fromId = sc.getAttribute("FromID") || fromId;
              toId = sc.getAttribute("ToID") || toId;
            } else if (sc.localName === "PipingComponent") {
              const cid = sc.getAttribute("ID");
              const cga = getGenericAttrs(sc);
              const ctag = sc.getAttribute("TagName") || cga.TagNameAssignmentClass || cid;
              const comp = { id: cid, tag: ctag, class: sc.getAttribute("ComponentClass") || "Valve", pipe_id: id, ...cga };
              comps.push(comp);
              plant.components[cid] = comp;
            }
          }
        }
      }
      plant.piping[id] = { id, line_number: lineNumber, from_id: fromId, to_id: toId, service_type: ga.ServiceType || "PROCESS_FLOW", components: comps, ...ga };
    } else if (ln === "ProcessInstrumentationFunction") {
      const id = el.getAttribute("ID");
      const ga = getGenericAttrs(el);
      const tag = el.getAttribute("TagName") || ga.TagNameAssignmentClass || id;
      const measures = [], controls = [], trips = [];
      for (const sub of el.children) {
        if (sub.localName === "Association") {
          const t = sub.getAttribute("Type");
          const item = sub.getAttribute("ItemID");
          if (t === "measures") measures.push(item);
          else if (t === "actuates") controls.push(item);
          else if (t === "triggers_safety_trip") trips.push(item);
        }
      }
      plant.instrumentation[id] = { id, tag, measures, controls, trips, ...ga };
    }
  }
  return plant;
}

function getHazopNodes(plant) {
  const map = {};
  Object.values(plant.equipment).forEach(e => {
    const g = e.ProcessNode || "Node-General";
    if (g === "Safety Relief & Flare") return;
    if (!map[g]) map[g] = { name: g, equipment: [], lines: [], instruments: [] };
    map[g].equipment.push(e);
  });
  Object.values(plant.piping).forEach(p => {
    const g = p.ProcessNode || "Node-General";
    if (map[g]) map[g].lines.push(p);
  });
  Object.values(plant.instrumentation).forEach(ins => {
    const tset = new Set([...ins.measures, ...ins.controls, ...ins.trips]);
    Object.values(map).forEach(n => {
      const ids = new Set([
        ...n.equipment.map(e => e.id),
        ...n.lines.map(l => l.id),
        ...n.lines.flatMap(l => l.components.map(c => c.id)),
      ]);
      for (const x of tset) { if (ids.has(x)) { n.instruments.push(ins); break; } }
    });
  });
  return Object.values(map);
}

function getUpstreamDownstream(plant, targetId, maxDepth = 3) {
  const adj = {}, rev = {};
  Object.values(plant.piping).forEach(p => {
    if (!p.from_id || !p.to_id) return;
    (adj[p.from_id] = adj[p.from_id] || []).push(p.to_id);
    (rev[p.to_id] = rev[p.to_id] || []).push(p.from_id);
  });
  function bfs(graph, start) {
    const vis = new Set([start]);
    const q = [[start, 0]];
    const out = [];
    while (q.length) {
      const [u, d] = q.shift();
      if (d >= maxDepth) continue;
      for (const v of (graph[u] || [])) {
        if (!vis.has(v)) { vis.add(v); out.push(v); q.push([v, d + 1]); }
      }
    }
    return out.map(id => plant.equipment[id]).filter(Boolean);
  }
  const connectedLines = Object.values(plant.piping).filter(p => p.from_id === targetId || p.to_id === targetId);
  return { target: plant.equipment[targetId], upstream: bfs(rev, targetId), downstream: bfs(adj, targetId), connectedLines };
}

function getEquipmentSafeguards(plant, eqId) {
  const rel = new Set([eqId]);
  const valves = [];
  Object.values(plant.piping).forEach(p => {
    if (p.from_id === eqId || p.to_id === eqId) {
      rel.add(p.id);
      p.components.forEach(c => {
        rel.add(c.id);
        valves.push({ ...c, line_number: p.line_number, direction: p.from_id === eqId ? "OUTLET" : "INLET", service_type: p.service_type });
      });
    }
  });
  const instruments = Object.values(plant.instrumentation).filter(i =>
    [...i.measures, ...i.controls, ...i.trips].some(x => rel.has(x))
  );
  return { valves, instruments };
}

// =============================================================================
// OPTIONAL DIRECT-FROM-BROWSER LIVE LLM CALL
// =============================================================================
function getLLMSettings() {
  return {
    mode: document.getElementById("llmMode").value,
    baseUrl: (document.getElementById("llmBaseUrl").value || "https://api.openai.com/v1").replace(/\/+$/, ""),
    model: document.getElementById("llmModel").value || "gpt-4o-mini",
    apiKey: document.getElementById("llmApiKey").value.trim(),
    lang: document.getElementById("langSelect").value,
  };
}

async function callLiveLLM(systemPrompt, userContent) {
  const cfg = getLLMSettings();
  if (cfg.mode !== "live" || (!cfg.apiKey && !cfg.baseUrl.includes("localhost") && !cfg.baseUrl.includes("127.0.0.1"))) {
    return { data: null, engine: "browser_dexpi_graph_engine" };
  }
  try {
    const res = await fetch(`${cfg.baseUrl}/chat/completions`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(cfg.apiKey ? { "Authorization": `Bearer ${cfg.apiKey}` } : {}),
      },
      body: JSON.stringify({
        model: cfg.model,
        temperature: 0.2,
        messages: [
          { role: "system", content: systemPrompt },
          { role: "user", content: userContent },
        ],
      }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const j = await res.json();
    const txt = (j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) || "";
    const m = txt.match(/```(?:json)?\s*(\{[\s\S]*\})\s*```/) || [null, txt.slice(txt.indexOf("{"), txt.lastIndexOf("}") + 1)];
    if (m[1]) return { data: JSON.parse(m[1]), engine: `live_llm:${cfg.model}` };
  } catch (e) {
    console.warn("Live LLM fallback:", e);
  }
  return { data: null, engine: "browser_dexpi_graph_engine (LLM fallback)" };
}

// =============================================================================
// 0. BROWSER-SIDE P&ID IMAGE / PDF RECOGNITION -> ANNOTATED CANVAS + AUTO-DEXPI
// =============================================================================
function classifyOcrLines(lines, filename) {
  const eq = {}, sv = {}, il = {}, inst = {}, svc = {}, lineNums = [];
  const pressures = [], temps = [];
  const reEqSP = /\b(10[0-9]|11[0-9]|14[0-9]|20[0-9])\s*[-]\s*([A-Z])\s*[-]\s*(\d{3}[A-C]?(?:\/[A-C])*)\b/g;
  const reEqGen = /\b([CDFEKPRHTAVMX])\s*[-]\s*(\d{3,4}[A-C]?)\b/g;
  const reValve = /\b(ESDV|SDV|BDV|PSV|PRV|TSV|MOV|KV|PCV|LV|PV|FV|TV)\s*[-]?\s*(\d{3,4}[A-D]?)?\b/g;
  const reInst = /\b(PAHH|LAHH|LALL|TAHH|TALL|PDT|PDG|PDI|PIC|LIC|FIC|TIC|PT|PI|PG|LT|LI|LG|FT|FI|TT|TI|AI|AE|GD|CC|ER)\s*[-]?\s*(\d{3,4}[A-D]?)?\b/g;
  const reIL = /\b(ESD1|ESD|SD2|SD3|EDP1|EDP|USS|HIPS|UCP|2OO3|CSO|CSC|TSO)\b/g;
  const reLine = /(\d{1,2})"?\s*[-]\s*(FA9|FS9|FC9|FT9|FB9|HC|AM|GM|ME|PR|FG|SL|SW|WS|DR|DA|DP|MD|G|L)[.\-](\d{3})[.\-](\d{4,5})(?:[-]([A-Z0-9]{3,5}))?/g;
  const reSvc = /\b(FA9|FS9|FC9|FT9|FB9|DR|DA|DP|MD|SL|SW|PR|ME|FG|WS)\b/g;
  const reP = /\b(\d{1,3}(?:\.\d)?)\s*(?:BARG|BARA|BAR)\b/g;
  const reT = /([+-]?\d{1,3})\s*(?:°C|DEGC)\b/g;

  const allItems = [...lines, { text: filename.toUpperCase(), bbox: null }];
  let corpus = filename.toUpperCase() + "\n";

  for (const item of allItems) {
    const t = (item.text || "").toUpperCase().replace(/[—–_]/g, "-");
    corpus += t + "\n";
    let m;
    while ((m = reEqSP.exec(t)) !== null) {
      if (EQ_CODES[m[2]]) {
        const tag = `${m[1]}-${m[2]}-${m[3]}`;
        eq[tag] = { tag, code: m[2], ...EQ_CODES[m[2]], bbox: item.bbox };
      }
    }
    while ((m = reEqGen.exec(t)) !== null) {
      if (EQ_CODES[m[1]]) {
        const tag = `${m[1]}-${m[2]}`;
        if (!Object.keys(eq).some(k => k.includes(tag))) {
          eq[tag] = { tag, code: m[1], ...EQ_CODES[m[1]], bbox: item.bbox };
        }
      }
    }
    while ((m = reValve.exec(t)) !== null) {
      if (m[1].length === 2 && !m[2]) continue;
      const tag = m[2] ? `${m[1]}-${m[2]}` : m[1];
      sv[tag] = { tag, sym: m[1], ...SAFETY_VALVES[m[1]], bbox: item.bbox };
    }
    if (/\bRO\b/.test(t) && !sv["RO"]) sv["RO"] = { tag: "RO", sym: "RO", ...SAFETY_VALVES["RO"], bbox: item.bbox };
    while ((m = reIL.exec(t)) !== null) {
      const k = m[1] === "ESD" ? "ESD1" : (m[1] === "EDP" ? "EDP1" : m[1]);
      if (INTERLOCKS[k]) il[k] = { tag: k, ...INTERLOCKS[k], bbox: item.bbox };
    }
    while ((m = reInst.exec(t)) !== null) {
      if (m[1].length === 2 && !m[2] && !["PT","LT","TT","FT","GD","AI","AE"].includes(m[1])) continue;
      const tag = m[2] ? `${m[1]}-${m[2]}` : m[1];
      if (INST_CODES[m[1]]) inst[tag] = { tag, sym: m[1], desc: INST_CODES[m[1]], bbox: item.bbox };
    }
    while ((m = reLine.exec(t)) !== null) {
      const s = `${m[1]}"-${m[2]}.${m[3]}.${m[4]}${m[5] ? "-" + m[5] : ""}`;
      if (!lineNums.includes(s)) lineNums.push(s);
      if (SVC_CODES[m[2]]) svc[m[2]] = { code: m[2], desc: SVC_CODES[m[2]], bbox: item.bbox };
    }
    while ((m = reSvc.exec(t)) !== null) {
      if (SVC_CODES[m[1]] && !svc[m[1]]) svc[m[1]] = { code: m[1], desc: SVC_CODES[m[1]], bbox: item.bbox };
    }
    while ((m = reP.exec(t)) !== null) pressures.push(Number(m[1]));
    while ((m = reT.exec(t)) !== null) temps.push(Number(m[1]));
  }
  return { equipment: Object.values(eq), safetyValves: Object.values(sv), interlocks: Object.values(il), instruments: Object.values(inst), services: Object.values(svc), lines: lineNums, pressures, temps, corpus };
}

function inferProcessNarrative(ext, filename, lang) {
  const c = ext.corpus;
  const fa = lang === "fa";
  const count = (s) => (c.split(s).length - 1);
  const scores = {
    "101": count("101-") * 4 + count("AMINE") * 6 + count("MDEA") * 8 + count("ABSORBER") * 6 + count("FEED GAS K") * 8,
    "102": count("102-") * 4 + count("MEG") * 7 + count("GLYCOL") * 7,
    "104": count("104-") * 4 + count("DEHYDRATION") * 8 + count("MERCURY") * 8 + count("MOLECULAR") * 8 + count("DRIER") * 6,
    "105": count("105-") * 4 + count("COLD BOX") * 10 + count("ETHANE") * 8 + count("DEMETHANIZER") * 10 + count("EXPANDER") * 8 + count("FC9") * 5,
  };
  let best = "CUSTOM", maxS = 5;
  for (const [k, v] of Object.entries(scores)) { if (v > maxS) { maxS = v; best = k; } }

  if (best === "101") return {
    refUnit: "unit_101_gas_treatment",
    title: fa ? "واحد ۱۰۱ — شیرین‌سازی گاز ترش با آمین MDEA (Acid Gas Removal)" : "Unit 101 — Acid Gas Removal / MDEA Gas Sweetening",
    what: fa ? "گاز ترش خام (~66.3 bara، حاوی H2S و CO2) پس از جداسازی میعانات در 101-D-101 و فیلتر کوالسر 101-F-101 وارد برج جذب 101-C-101 (۳۴ سینی) شده و با MDEA شیرین می‌شود. آمین غنی در درام فلاش 101-D-103 (8 bara) فلاش و در برج احیا 101-C-102 احیا شده و گاز اسیدی به واحد گوگردسازی ۱۰۸ می‌رود." : "Raw sour feed gas (~66.3 bara, H2S + CO2) enters Feed Gas KO Drum 101-D-101 and Filter Coalescer 101-F-101, then is sweetened with Lean MDEA in 34-tray Amine Absorber 101-C-101. Rich amine flashes at 8 bara in 101-D-103 and is thermally regenerated in 101-C-102 sending acid gas to Unit 108 SRU.",
    hazards: fa ? [
      "خطر نشت گاز ترش سمی و کشنده H2S با فشار 66.3 bara و خطر مسمومیت یا Jet Fire.",
      "خطر Gas Blowby (عبور گاز 66 bara از کف 101-C-101 به درام فلاش 8 bara) در صورت افت سطح مایع (LALL).",
      "فومینگ (Foaming) و Carryover آمین به بسترهای غربال مولکولی واحد ۱۰۴.",
      "خوردگی اسیدی HIC/SSC و تخریب حرارتی MDEA در دمای بالای 135°C.",
    ] : [
      "High-pressure (66.3 bara) lethal H2S sour gas release / jet fire hazard.",
      "High-pressure gas blowby (66 bara -> 8 bara) into Rich Amine Flash Drum 101-D-103 on LALL loss of liquid seal.",
      "Amine foaming and liquid carryover contaminating Unit 104 Molecular Sieves.",
      "Wet H2S corrosion (HIC/SSC) and MDEA thermal degradation above 135°C.",
    ],
    recs: fa ? [
      "تست دوره‌ای ESDV-0005، BDV-0011 (EDP1) و اطمینان از قفل سربی باز (CSO) روی PSVها.",
      "تست SIL شیر قطع 101-SDV-0030 روی LALL کف برج جذب و پایش اختلاف فشار PDT.",
      "الزام DBB + بلیند مکانیکی (SP/BL) و استفاده از SCBA در عملیات تعمیراتی.",
    ] : [
      "Proof-test ESDV-0005, EDP1 BDV-0011, and audit Car Seal Open (CSO) locks on all PSVs.",
      "Verify SIL proof-test of LALL trip valve 101-SDV-0030 and monitor column dP (PDT) for foaming.",
      "Enforce DBB + Positive Blinding (SP/BL) and SCBA for all sour-service maintenance.",
    ],
  };

  if (best === "102") return {
    refUnit: "unit_102_meg_regeneration",
    title: fa ? "واحد ۱۰۲ — احیا و تزریق پرفشار MEG (200 bara)" : "Unit 102 — MEG Regeneration & 200 bara Offshore Injection",
    what: fa ? "آب گلایکولی (Rich MEG شامل 84% آب و 15% MEG + H2S) در ۶ ردیف احیا (برج تقطیر و ری‌بویلر) تغلیظ شده، آب ترش به واحد ۱۰۹ می‌رود و MEG احیاشده پس از ذخیره در 102-T-101A/B با پمپ‌های 102-P-102A/B/C در فشار 200 bara به سکوهای دریایی SPD10/11 تزریق می‌شود." : "Rich glycolated water (84% H2O, 15% MEG + H2S) is flashed and distilled in 6 parallel regeneration packages. Sour water routes to Unit 109 while Lean MEG is stored in N2-blanketed tanks 102-T-101A/B and injected at 200 bara via 102-P-102A/B/C to offshore platforms SPD10/11.",
    hazards: fa ? [
      "فشار فوق‌العاده بالای 200 bara در مسیر دیسشارژ پمپ‌های تزریق 102-P-102A/B/C.",
      "خطر مچاله‌شدن (Vacuum Collapse) یا افزایش فشار مخازن سقف‌ثابت 102-T-101A/B (-5/+25 mbar).",
      "گاز سمی H2S در گلایکول غنی، آب ترش و مسیر فلر FS9.",
    ] : [
      "Extreme 200 bara discharge pressure hazard on MEG injection pumps 102-P-102A/B/C.",
      "Vacuum collapse or overpressure of fixed-roof tanks 102-T-101A/B (-5/+25 mbar design).",
      "Toxic H2S exposure from rich MEG flash gas and sour water.",
    ],
    recs: fa ? [
      "بازرسی دوره‌ای شیرهای تنفسی PRV (-5/+25 mbar)، شعله‌گیر GH و رگولاتور نیتروژن PCV.",
      "تست PAHH و PSV 250 barg و چک‌ولو در دیسشارژ پمپ‌های تزریق پرفشار.",
    ] : [
      "Inspect tank P/V relief valves (-5/+25 mbar), flame arrestors (GH), and N2 blanketing PCVs.",
      "Proof-test 225 barg PAHH trip, 250 barg PSVs, and offshore discharge check valves.",
    ],
  };

  if (best === "104") return {
    refUnit: "unit_104_dehydration_mercury",
    title: fa ? "واحد ۱۰۴ — نم‌زدایی با غربال مولکولی و حذف جیوه" : "Unit 104 — Molecular Sieve Dehydration & Mercury Guard",
    what: fa ? "گاز شیرین مرطوب پس از سرمایش در 104-E-101/102 و تفکیک در 104-D-101 وارد ۳ بستر غربال مولکولی 104-R-101A/B/C (احیا در 280°C با کوره 104-H-101 و شیرهای Orbit KV) شده تا رطوبت به <0.1 ppmv برسد؛ سپس در راکتور 104-R-102 جیوه‌زدایی شده و به کلدباکس واحد ۱۰۵ ارسال می‌شود." : "Wet sweet gas is chilled to 22°C, separated in 104-D-101, dried to <0.1 ppmv H2O across 3 cyclic Molecular Sieve beds 104-R-101A/B/C (Orbit KV valves, 280°C fired regeneration furnace 104-H-101), and treated in Mercury Guard Reactor 104-R-102 before Unit 105 Cold Box.",
    hazards: fa ? [
      "نفوذ جیوه (Hg) در صورت اشباع یا بای‌پس 104-R-102 که باعث تردی فلز مایع (LME) و تخریب کلدباکس آلومینیومی 105-E-101 می‌شود!",
      "نفوذ رطوبت (>0.1 ppmv H2O) و یخ‌زدگی کانال‌های کلدباکس در -87°C.",
      "پارگی تیوب کوره احیا 104-H-101 (280°C / 61 bara) یا خطای سوئیچینگ شیرهای KV.",
    ] : [
      "Mercury (Hg) breakthrough causes catastrophic Liquid Metal Embrittlement (LME) of Unit 105 Aluminum Cold Box 105-E-101!",
      "Moisture (>0.1 ppmv H2O) breakthrough causes ice plugging inside Unit 105 Cold Box at -87°C.",
      "Regeneration furnace 104-H-101 tube rupture (280°C / 61 bara) or KV Orbit valve sequencing error.",
    ],
    recs: fa ? [
      "ممنوعیت مطلق بای‌پس راکتور 104-R-102 و پایش آنلاین آنالایزرهای H2O و Hg.",
      "تست آب‌بندی TSO شیرهای Orbit KV و اینترلاک دمای بالای کوره احیا (TAHH).",
    ] : [
      "Strictly prohibit bypassing Mercury Guard 104-R-102; maintain online H2O & Hg analyzers.",
      "Verify TSO seat tightness on KV Orbit valves and proof-test furnace TAHH fuel trip.",
    ],
  };

  if (best === "105") return {
    refUnit: "unit_105_ethane_recovery",
    title: fa ? "واحد ۱۰۵ — بازیافت کرایوژنیک اتان و NGL (Cold Box + توربواکسپندر)" : "Unit 105 — Cryogenic Ethane & NGL Recovery (Cold Box & Turbo-Expander)",
    what: fa ? "گاز خشک بدون جیوه در کلدباکس آلومینیومی 105-E-101 (36.1 MW، پرشده با پرلیت/N2) تا -35°C سرد شده، از توربواکسپندر 105-X-101 (-66.5°C) عبور کرده و در دی‌متانایزر 105-C-101 (-87°C) گاز صادراتی (93.3% CH4 به 105-K-101) از C2+ جدا می‌شود. سپس دی‌اتانایزر 105-C-102 برش اتان (واحد ۱۱۶) و NGL (واحد ۱۰۷) تولید می‌کند." : "Dry Hg-free gas is chilled to -35°C in 36.1 MW Brazed Aluminum Cold Box 105-E-101, expanded via Turbo-Expander 105-X-101 (-66.5°C) into Demethanizer 105-C-101 (-87°C overhead). Lean sales gas (93.3% CH4) is recompressed by 105-K-101 to Unit 106, while Deethanizer 105-C-102 splits Ethane (Unit 116) from C3+ NGL (Unit 107).",
    hazards: fa ? [
      "شکست ترد (Brittle Fracture) در لوله‌کشی فولاد کربنی پایین‌دست در صورت ورود گاز/مایع کرایوژنیک (-87°C).",
      "نشت گاز هیدروکربنی به داخل محفظه پرلیت کلدباکس 105-E-101 (پایش با GD-5406) و خطر انفجار محفظه.",
      "Overspeed توربواکسپندر، Surge کمپرسور 105-K-101 و یخ‌زدگی CO2 در دی‌متانایزر.",
    ] : [
      "Cryogenic brittle fracture of downstream carbon-steel export piping if gas enters below 0°C.",
      "Internal aluminum core leak into Cold Box perlite casing creating explosion hazard (monitored by GD-5406).",
      "Turbo-expander overspeed, compressor surge, and CO2 freeze-out in Demethanizer.",
    ],
    recs: fa ? [
      "تست مستمر دتکتور گاز GD-5406 روی ونت کلدباکس و حفظ فشار مثبت N2 Purge.",
      "تست منطق رأی‌گیری 2oo3 روی PT-0041A/B/C، شیرهای بای‌پس JT و اینترلاک TALL روی ESDV-0055.",
    ] : [
      "Maintain Cold Box perlite gas detector GD-5406 and positive N2 purge.",
      "Proof-test 2oo3 JT bypass logic (PT-0041A/B/C -> PV-0041C/D) and TALL trip on ESDV-0055.",
    ],
  };

  // Generic external P&ID
  const isSour = c.includes("H2S") || c.includes("SOUR");
  const isCryo = ext.temps.some(t => t < 0) || c.includes("CRYO") || c.includes("FC9");
  const maxP = ext.pressures.length ? Math.max(...ext.pressures) : null;
  const eqNames = ext.equipment.map(e => `${e.tag} (${fa ? e.fa : e.en})`).join(", ") || (fa ? "تجهیز فرایندی" : "Process Vessel");
  return {
    refUnit: null,
    title: fa ? `تحلیل خودکار نقشه P&ID — ${filename}` : `Automated P&ID Recognition — ${filename}`,
    what: fa
      ? `در این نقشه تجهیزات ${eqNames} همراه با ${ext.safetyValves.length} شیر ایمنی/کنترلی (${ext.safetyValves.map(v => v.tag).join(", ") || "—"})، ${ext.instruments.length} ابزاردقیق و ${ext.interlocks.length} لایه اینترلاک ایمنی (${ext.interlocks.map(i => i.tag).join(", ") || "—"}) تشخیص داده شد.`
      : `Recognized process equipment (${eqNames}) protected by ${ext.safetyValves.length} safety/control valves (${ext.safetyValves.map(v => v.tag).join(", ") || "none"}), ${ext.instruments.length} ISA instruments, and ${ext.interlocks.length} SIS interlock layers (${ext.interlocks.map(i => i.tag).join(", ") || "none"}).`,
    hazards: [
      ...(isSour ? [fa ? "وجود سیال ترش/سمی H2S: خطر مسمومیت کشنده و خوردگی اسیدی." : "Toxic H2S sour service detected: lethal exposure & sour corrosion hazard."] : []),
      ...(isCryo ? [fa ? "دمای زیر صفر / کرایوژنیک: خطر شکست ترد فلزات و تشکیل هیدرات." : "Cryogenic temperature detected: carbon-steel brittle fracture & hydrate plugging risk."] : []),
      ...(maxP && maxP >= 20 ? [fa ? `فشار کاری/طراحی بالا (${maxP} bar): خطر Overpressure و رهایش پرانرژی.` : `High pressure (${maxP} bar): overpressure & jet-release hazard.`] : []),
      fa ? "خطر Blocked Outlet، نوسان سطح/فشار و خطای اپراتوری در سوئیچینگ شیرها." : "Blocked outlet, level/pressure upset, and valve-lineup error hazards.",
    ],
    recs: [
      fa ? "بررسی کفایت PSVها، قفل‌های CSO و تست دوره‌ای شیرهای ESDV/SDV/BDV." : "Verify PSV relief sizing, Car Seal Open (CSO) locks, and periodic ESDV/SDV/BDV proof-testing.",
      fa ? "اجرای جدول کامل HAZOP (تب ۱) و طرح ایزولاسیون LOTO + بلیندینگ (تب ۳) پیش از تعمیرات." : "Review full IEC 61882 HAZOP (Tab 1) and LOTO/Blinding plan (Tab 3) prior to maintenance.",
    ],
  };
}

function synthesizeCustomDexpiXml(filename, ext, narr) {
  const isSour = ext.corpus.includes("H2S") || ext.corpus.includes("SOUR");
  const isCryo = ext.temps.some(t => t < 0);
  const opP = ext.pressures.length ? Math.max(...ext.pressures) : 35;
  const opT = ext.temps.length ? ext.temps[0] : 40;
  const eqs = ext.equipment.length ? ext.equipment : [{ tag: "D-201", cls: "Drum", en: "Process Separator" }];

  const eqXml = [
    `<Equipment ID="FEED_BL" TagName="FEED-INLET-BL" ComponentClass="PackageUnit"><GenericAttributes Number="4" Set="DexpiAttributes"><GenericAttribute Name="Service" Format="string" Value="Feed Inlet Battery Limit"/><GenericAttribute Name="ProcessNode" Format="string" Value="Node-1: Uploaded P&amp;ID Process"/><GenericAttribute Name="OperatingPressureBara" Format="double" Value="${opP}"/><GenericAttribute Name="ToxicOrSour" Format="string" Value="${isSour}"/></GenericAttributes></Equipment>`,
    ...eqs.slice(0, 8).map((e, i) => `<Equipment ID="UP_EQ_${i+1}" TagName="${e.tag}" ComponentClass="${e.cls || "Drum"}"><GenericAttributes Number="7" Set="DexpiAttributes"><GenericAttribute Name="Service" Format="string" Value="${e.en || "Process Equipment"}"/><GenericAttribute Name="ProcessNode" Format="string" Value="Node-1: Uploaded P&amp;ID Process"/><GenericAttribute Name="DesignPressureBarg" Format="double" Value="${(opP*1.25).toFixed(1)}"/><GenericAttribute Name="OperatingPressureBara" Format="double" Value="${opP}"/><GenericAttribute Name="OperatingTempC" Format="double" Value="${opT}"/><GenericAttribute Name="ToxicOrSour" Format="string" Value="${isSour}"/><GenericAttribute Name="Cryogenic" Format="string" Value="${isCryo}"/></GenericAttributes></Equipment>`),
    `<Equipment ID="OUT_BL" TagName="PRODUCT-OUTLET-BL" ComponentClass="PackageUnit"><GenericAttributes Number="3" Set="DexpiAttributes"><GenericAttribute Name="Service" Format="string" Value="Downstream Product Export"/><GenericAttribute Name="ProcessNode" Format="string" Value="Node-1: Uploaded P&amp;ID Process"/><GenericAttribute Name="OperatingPressureBara" Format="double" Value="${opP}"/></GenericAttributes></Equipment>`,
    `<Equipment ID="FLARE_BL" TagName="PLANT-FLARE" ComponentClass="PackageUnit"><GenericAttributes Number="2" Set="DexpiAttributes"><GenericAttribute Name="Service" Format="string" Value="Safety Relief &amp; Blowdown Flare"/><GenericAttribute Name="ProcessNode" Format="string" Value="Safety Relief &amp; Flare"/></GenericAttributes></Equipment>`,
  ].join("\n  ");

  const chain = ["FEED_BL", ...eqs.slice(0, 8).map((_, i) => `UP_EQ_${i+1}`), "OUT_BL"];
  const pipesXml = [];
  for (let i = 0; i < chain.length - 1; i++) {
    const ln = ext.lines[i] || `12"-G.900.1000${i+1}-F01-N`;
    const v = ext.safetyValves[i];
    const compXml = v ? `<PipingComponent ID="UP_V_${i+1}" TagName="${v.tag}" ComponentClass="${v.sym === "PSV" || v.sym === "PRV" ? "SafetyValve" : "ControlValve"}"><GenericAttributes Number="3" Set="DexpiAttributes"><GenericAttribute Name="SubType" Format="string" Value="${v.en}"/><GenericAttribute Name="FailPosition" Format="string" Value="${v.sym === "BDV" ? "FO" : "FC"}"/><GenericAttribute Name="InterlockLevel" Format="string" Value="${ext.interlocks[0] ? ext.interlocks[0].tag : ""}"/></GenericAttributes></PipingComponent>` : "";
    pipesXml.push(`<PipingNetworkSystem ID="UP_P_${i+1}" TagName="${ln.replace(/"/g, "&quot;")}" ComponentClass="PipingNetworkSystem"><GenericAttributes Number="4" Set="DexpiAttributes"><GenericAttribute Name="LineNumber" Format="string" Value="${ln.replace(/"/g, "&quot;")}"/><GenericAttribute Name="ServiceType" Format="string" Value="PROCESS_FLOW"/><GenericAttribute Name="ProcessNode" Format="string" Value="Node-1: Uploaded P&amp;ID Process"/><GenericAttribute Name="SourService" Format="string" Value="${isSour}"/></GenericAttributes><PipingNetworkSegment ID="UP_P_${i+1}_seg" ComponentClass="PipingNetworkSegment"><Connection FromID="${chain[i]}" ToID="${chain[i+1]}"/>${compXml}</PipingNetworkSegment></PipingNetworkSystem>`);
  }
  const rComps = ext.safetyValves.filter(v => ["PSV","PRV","TSV","BDV","RO"].includes(v.sym)).map((v, i) => `<PipingComponent ID="UP_RV_${i+1}" TagName="${v.tag}" ComponentClass="${v.sym==="BDV"?"ControlValve":"SafetyValve"}"><GenericAttributes Number="3" Set="DexpiAttributes"><GenericAttribute Name="SubType" Format="string" Value="${v.en}"/><GenericAttribute Name="SetPressureBarg" Format="double" Value="${(opP*1.25).toFixed(1)}"/><GenericAttribute Name="CarSeal" Format="string" Value="CSO"/></GenericAttributes></PipingComponent>`).join("");
  pipesXml.push(`<PipingNetworkSystem ID="UP_P_FLARE" TagName="6&quot;-FA9.900.10099-B01-N" ComponentClass="PipingNetworkSystem"><GenericAttributes Number="3" Set="DexpiAttributes"><GenericAttribute Name="LineNumber" Format="string" Value="6&quot;-FA9.900.10099-B01-N"/><GenericAttribute Name="ServiceType" Format="string" Value="RELIEF_TO_FLARE"/><GenericAttribute Name="ProcessNode" Format="string" Value="Node-1: Uploaded P&amp;ID Process"/></GenericAttributes><PipingNetworkSegment ID="UP_P_FLARE_seg" ComponentClass="PipingNetworkSegment"><Connection FromID="UP_EQ_1" ToID="FLARE_BL"/>${rComps}</PipingNetworkSegment></PipingNetworkSystem>`);

  const instXml = ext.instruments.slice(0, 10).map((ins, i) =>
    `<ProcessInstrumentationFunction ID="UP_I_${i+1}" TagName="${ins.tag}" ComponentClass="ProcessInstrumentationFunction"><GenericAttributes Number="4" Set="DexpiAttributes"><GenericAttribute Name="Variable" Format="string" Value="${ins.sym}"/><GenericAttribute Name="Function" Format="string" Value="${ins.sym}"/><GenericAttribute Name="SafetyLevel" Format="string" Value="${ext.interlocks[0] ? ext.interlocks[0].tag : ""}"/><GenericAttribute Name="Description" Format="string" Value="${ins.desc}"/></GenericAttributes><Association Type="measures" ItemID="UP_EQ_1"/></ProcessInstrumentationFunction>`
  ).join("\n  ");

  return `<?xml version="1.0" encoding="UTF-8"?>
<PlantModel xmlns="http://www.proteusxml.com">
  <PlantInformation Application="DEXPI-AI-PHA-Web" ApplicationVersion="2.0" Discipline="PID" SchemaVersion="4.1.0" UnitNumber="UPLOAD" UnitName="Auto-Parsed P&amp;ID (${filename.replace(/[&<>"]/g, "")})">
    <GenericAttributes Number="1" Set="UnitMetadata"><GenericAttribute Name="UnitDescription" Format="string" Value="${narr.what.replace(/[&<>"]/g, "").slice(0, 260)}"/></GenericAttributes>
  </PlantInformation>
  ${eqXml}
  ${pipesXml.join("\n  ")}
  ${instXml}
</PlantModel>`;
}

async function renderUploadToCanvas(file) {
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  if (file.name.toLowerCase().endsWith(".pdf")) {
    if (!window.pdfjsLib) throw new Error("PDF.js still loading — please retry in 2 seconds or upload PNG/JPG.");
    window.pdfjsLib.GlobalWorkerOptions.workerSrc = "https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/build/pdf.worker.min.js";
    const pdf = await window.pdfjsLib.getDocument({ data: await file.arrayBuffer() }).promise;
    const page = await pdf.getPage(1);
    const vp = page.getViewport({ scale: 2.0 });
    canvas.width = Math.min(2400, vp.width);
    canvas.height = Math.round(vp.height * (canvas.width / vp.width));
    const scaledVp = page.getViewport({ scale: 2.0 * (canvas.width / vp.width) });
    await page.render({ canvasContext: ctx, viewport: scaledVp }).promise;
  } else {
    const url = URL.createObjectURL(file);
    const img = await new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = rej; im.src = url; });
    URL.revokeObjectURL(url);
    const maxW = 2000;
    const scale = img.width > maxW ? maxW / img.width : (img.width < 1100 ? Math.min(2, 1400 / img.width) : 1);
    canvas.width = Math.round(img.width * scale);
    canvas.height = Math.round(img.height * scale);
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
  }
  return canvas;
}

function drawAnnotationsOnCanvas(canvas, ext) {
  const ctx = canvas.getContext("2d");
  const lw = Math.max(2, Math.round(canvas.width / 650));
  const fs = Math.max(13, Math.round(canvas.width / 95));
  ctx.font = `bold ${fs}px Consolas, monospace`;

  const paint = (items, color, prefix) => {
    items.forEach(it => {
      if (!it.bbox) return;
      const { x0, y0, x1, y1 } = it.bbox;
      const pad = 5;
      ctx.strokeStyle = color;
      ctx.lineWidth = lw;
      ctx.strokeRect(x0 - pad, y0 - pad, (x1 - x0) + pad * 2, (y1 - y0) + pad * 2);
      const lbl = `${prefix}:${it.tag}`;
      const tw = ctx.measureText(lbl).width + 10;
      const ly = Math.max(fs + 6, y0 - pad);
      ctx.fillStyle = color;
      ctx.fillRect(x0 - pad, ly - fs - 4, tw, fs + 6);
      ctx.fillStyle = "#fff";
      ctx.fillText(lbl, x0 - pad + 5, ly - 3);
    });
  };
  paint(ext.equipment, "#2563eb", "EQ");
  paint(ext.safetyValves, "#dc2626", "SAFE");
  paint(ext.interlocks, "#9333ea", "SIS");
  paint(ext.instruments, "#0d9488", "INST");
  return canvas.toDataURL("image/jpeg", 0.88);
}

async function analyzeDrawingCanvas(canvas, filename) {
  const st = document.getElementById("uploadStatus");
  openTab("vision", document.getElementById("tabBtn-vision"));
  document.getElementById("visionOutput").innerHTML = `<div class="card">Running browser OCR + Legend Symbol Recognition on <b>${filename}</b>... Please wait a few seconds.</div>`;

  let ocrLines = [];
  if (window.Tesseract) {
    st.textContent = "Running Tesseract.js OCR in browser...";
    try {
      const res = await window.Tesseract.recognize(canvas, "eng");
      const wordItems = (res.data.words || []).map(w => ({ text: w.text, bbox: w.bbox }));
      const lineItems = (res.data.lines || []).map(l => ({ text: l.text, bbox: null }));
      ocrLines = [...wordItems, ...lineItems];
    } catch (e) { console.warn("OCR error:", e); }
  }

  const ext = classifyOcrLines(ocrLines, filename);
  const lang = document.getElementById("langSelect").value;
  let narr = inferProcessNarrative(ext, filename, lang);
  let engine = "Browser OCR (Tesseract.js) + Legend 6340S + DEXPI Engine";

  // Optional Live Vision LLM call
  const cfg = getLLMSettings();
  if (cfg.mode === "live" && cfg.apiKey) {
    st.textContent = `Calling Multimodal Vision LLM (${cfg.model})...`;
    const imgUrl = canvas.toDataURL("image/jpeg", 0.82);
    const llmRes = await callLiveLLM(
      `You are a Senior Process Safety Engineer reading a P&ID drawing. Respond in ${lang === "fa" ? "Persian with English engineering tags" : "English"}. Return ONLY JSON: {"title":"...","what":"...","hazards":["..."],"recs":["..."]}`,
      [
        { type: "text", text: `Analyze this P&ID (${filename}). OCR hints: equipment=${ext.equipment.map(e=>e.tag).join(",")}, valves=${ext.safetyValves.map(v=>v.tag).join(",")}, interlocks=${ext.interlocks.map(i=>i.tag).join(",")}` },
        { type: "image_url", image_url: { url: imgUrl } },
      ]
    );
    if (llmRes.data && llmRes.data.what) {
      narr = { ...narr, title: llmRes.data.title || narr.title, what: llmRes.data.what, hazards: llmRes.data.hazards || narr.hazards, recs: llmRes.data.recs || narr.recs };
      engine = llmRes.engine;
    }
  }

  const annotatedUrl = drawAnnotationsOnCanvas(canvas, ext);

  // Auto-synthesize or bind DEXPI XML model
  let modelId;
  if (narr.refUnit && MODELS[narr.refUnit]) {
    modelId = narr.refUnit;
  } else {
    const xmlStr = synthesizeCustomDexpiXml(filename, ext, narr);
    modelId = "vision_" + filename.replace(/[^a-zA-Z0-9_-]/g, "_").slice(0, 28);
    MODELS[modelId] = parseDexpiXml(xmlStr);
    const sel = document.getElementById("modelSelect");
    if (!Array.from(sel.options).some(o => o.value === modelId)) {
      const opt = document.createElement("option");
      opt.value = modelId;
      opt.textContent = `Uploaded Drawing: ${filename} (Auto-DEXPI)`;
      sel.appendChild(opt);
    }
  }
  document.getElementById("modelSelect").value = modelId;
  selectModel(modelId, false);

  const symbols = [
    ...ext.safetyValves.map(v => ({ tag: v.tag, cat: v.cat, meaning: lang==="fa"?v.fa:v.en, role: v.role })),
    ...ext.interlocks.map(i => ({ tag: i.tag, cat: "SIS Interlock", meaning: lang==="fa"?i.fa:i.en, role: i.role })),
    ...ext.equipment.map(e => ({ tag: e.tag, cat: "Equipment", meaning: lang==="fa"?e.fa:e.en, role: e.role })),
    ...ext.instruments.map(i => ({ tag: i.tag, cat: "Instrumentation", meaning: i.sym, role: i.desc })),
    ...ext.services.map(s => ({ tag: s.code, cat: "Fluid / Flare / Drain", meaning: s.desc, role: "Legend 0003 Service Code" })),
  ];

  st.textContent = `Done! ${symbols.length} symbols recognized & DEXPI model ready.`;
  document.getElementById("visionOutput").innerHTML = `
    <div class="card">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div>
          <strong style="font-size:16px; color:#fff;">${narr.title}</strong>
          <div style="font-size:12px; color:var(--accent);">File: ${filename} (${canvas.width}×${canvas.height}) | Engine: ${engine} | Recognized Symbols: <b>${symbols.length}</b></div>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <button class="primary" onclick="openTab('hazop', document.getElementById('tabBtn-hazop'))">Open HAZOP Worksheet</button>
          <button onclick="openTab('moc', document.getElementById('tabBtn-moc'))">Run MOC Analysis</button>
          <button class="warn" onclick="openTab('isolation', document.getElementById('tabBtn-isolation'))">LOTO Isolation Plan</button>
        </div>
      </div>
      <h4 style="margin:12px 0 4px; color:var(--accent);">${lang==="fa" ? "چه فرایندی در این نقشه اتفاق می‌افتد؟" : "Process Explanation — What Is Happening?"}</h4>
      <p style="margin:0; font-size:13.5px;">${narr.what}</p>
    </div>

    <div class="grid-2">
      <div>
        <h4 style="margin:6px 0; color:#f87171;">${lang==="fa" ? "خطرات فرایندی و ایمنی (Hazards)" : "Identified Process Safety Hazards"}</h4>
        ${narr.hazards.map(h => `<div class="warning-box">⚠️ ${h}</div>`).join("")}
      </div>
      <div>
        <h4 style="margin:6px 0; color:#4ade80;">${lang==="fa" ? "پیشنهادهای ایمنی و مهندسی (Recommendations)" : "Engineering & Safety Recommendations"}</h4>
        ${narr.recs.map(r => `<div class="rec-box">✅ ${r}</div>`).join("")}
      </div>
    </div>

    <div class="card" style="margin-top:10px;">
      <strong>Annotated P&amp;ID Drawing (Blue: Equipment EQ | Red: Safety Valve SAFE | Purple: SIS Interlock | Teal: Instrument INST)</strong>
      <div style="margin-top:8px;"><img class="annotated-img" src="${annotatedUrl}" onclick="window.open(this.src)" /></div>
    </div>

    <div class="card">
      <strong>Recognized Process &amp; Safety Symbols (${symbols.length}):</strong>
      <table>
        <thead><tr><th>Tag / Symbol</th><th>Category</th><th>Legend Meaning</th><th>Process Safety Role</th></tr></thead>
        <tbody>${symbols.map(s => `<tr><td><span class="code-tag">${s.tag}</span></td><td><b>${s.cat}</b></td><td>${s.meaning}</td><td>${s.role}</td></tr>`).join("") || `<tr><td colspan="4">No printed text tags detected via browser OCR — switch to Live Vision LLM (GPT-4o / Gemini) in settings for handwritten/low-res drawings.</td></tr>`}</tbody>
      </table>
    </div>
  `;
}

async function handleDrawingFile(file) {
  try {
    document.getElementById("uploadStatus").textContent = `Loading ${file.name}...`;
    const canvas = await renderUploadToCanvas(file);
    await analyzeDrawingCanvas(canvas, file.name);
  } catch (err) {
    document.getElementById("uploadStatus").textContent = "Error: " + err.message;
  }
}

async function runDemoSyntheticDrawing() {
  const c = document.createElement("canvas");
  c.width = 1400; c.height = 820;
  const x = c.getContext("2d");
  x.fillStyle = "#ffffff"; x.fillRect(0, 0, c.width, c.height);
  x.strokeStyle = "#0f172a"; x.lineWidth = 3;
  // Vessel 101-D-101
  x.strokeRect(520, 220, 260, 400);
  // Piping
  x.beginPath(); x.moveTo(80, 380); x.lineTo(520, 380); x.stroke();
  x.beginPath(); x.moveTo(650, 220); x.lineTo(650, 100); x.lineTo(1220, 100); x.stroke();
  x.beginPath(); x.moveTo(780, 520); x.lineTo(1250, 520); x.stroke();
  // Bubbles
  [[420, 290], [920, 260], [980, 440]].forEach(([bx, by]) => { x.beginPath(); x.arc(bx, by, 32, 0, Math.PI*2); x.stroke(); });
  x.fillStyle = "#000000"; x.font = "bold 26px Arial";
  x.fillText("UNIT 101 FEED GAS K.O. DRUM 101-D-101 (66.3 BARA / 82 BARG SOUR H2S)", 180, 52);
  x.font = "bold 24px Consolas, monospace";
  x.fillText("24\"-G.101.10001-F23S-C", 100, 355);
  x.fillText("ESDV-0005  ESD1  TSO", 120, 430);
  x.fillText("SDV-0007  SD2", 310, 470);
  x.fillText("PSV-0006  82 BARG  CSO", 700, 145);
  x.fillText("BDV-0011  EDP1  RO  FA9", 960, 145);
  x.fillText("PT-0012", 375, 298);
  x.fillText("LT-0007", 875, 268);
  x.fillText("LV-0006", 935, 448);
  x.fillText("SDV-0010  SD3  LALL  DR", 850, 565);
  await analyzeDrawingCanvas(c, "Sample_Unit_101_Feed_Gas_KO_Drum_PID.png");
}

// =============================================================================
// 1. HAZOP ENGINE (IEC 61882)
// =============================================================================
function riskBand(s, l) {
  const sc = s * l;
  if (sc >= 15 || (s === 5 && l >= 3)) return "CRITICAL";
  if (sc >= 10) return "HIGH";
  if (sc >= 5) return "MEDIUM";
  return "LOW";
}

function collectNodeSafeguards(node, keywords) {
  const out = [];
  node.lines.forEach(p => p.components.forEach(c => {
    const lbl = `${c.tag} (${c.SubType || c.class}${c.SetPressureBarg ? `, Set=${c.SetPressureBarg} barg` : ""}${c.InterlockLevel ? `, ${c.InterlockLevel}` : ""}${c.FailPosition ? `, ${c.FailPosition}` : ""})`;
    if (!keywords || keywords.some(k => lbl.toLowerCase().includes(k.toLowerCase()))) out.push(lbl);
  }));
  node.instruments.forEach(i => {
    const lbl = `${i.tag} [${i.Function || i.Variable || ""}${i.Alarms ? `, ${i.Alarms}` : ""}${i.SafetyLevel ? `, ${i.SafetyLevel}` : ""}]`;
    if (!keywords || keywords.some(k => (lbl + " " + (i.Description || "")).toLowerCase().includes(k.toLowerCase()))) out.push(lbl);
  });
  return [...new Set(out)];
}

function generateOfflineHazopNode(plant, node, lang) {
  const fa = lang === "fa";
  const eqs = node.equipment;
  const tags = eqs.map(e => e.tag);
  const pTags = tags.slice(0, 4).join(", ");
  const allStr = tags.join(" ");
  const isSour = eqs.some(e => String(e.ToxicOrSour).toLowerCase() === "true");
  const isCryo = eqs.some(e => String(e.Cryogenic).toLowerCase() === "true");
  const hasDrumCol = eqs.some(e => ["Drum","Column","StorageTank"].includes(e.class));
  const hasRot = eqs.some(e => ["Pump","Compressor","Expander"].includes(e.class));
  const maxP = Math.max(...eqs.map(e => Number(e.OperatingPressureBara) || 0), 10);
  const maxDesP = Math.max(...eqs.map(e => Number(e.DesignPressureBarg) || 0), maxP * 1.2);
  const sg = (kws) => { const f = collectNodeSafeguards(node, kws); return f.length ? f : (collectNodeSafeguards(node).slice(0,3)); };

  const rows = [];
  const push = (gw, dev, causes, cons, sgs, s, l, recs) => rows.push({
    id: `HZ-${String(rows.length + 1).padStart(2, "0")}`, node: node.name, guideword: gw, deviation: dev,
    causes, consequences: cons, safeguards: sgs.length ? sgs : ["Operator PCS monitoring"],
    severity: s, likelihood: l, risk_score: s * l, risk_band: riskBand(s, l), recommendations: recs
  });

  push("No / Less Flow",
    fa ? `قطع یا کاهش جریان در ${pTags}` : `Loss or reduction of flow in ${pTags}`,
    [fa ? `بسته‌شدن ناخواسته شیر قطع/کنترلی بالادست یا تریپ پمپ/کمپرسور` : `Spurious upstream ESDV/SDV/CV closure or pump/compressor trip`],
    [fa ? `افت ظرفیت، Dead-heading پمپ‌ها یا تریپ زنجیره‌ای واحدهای پایین‌دست` : `Loss of throughput, pump dead-heading, or cascading downstream trip`],
    sg(["FV","FIC","SDV","ESDV","UCP","KV","PDI"]), hasRot ? 4 : 3, 3,
    [fa ? "تست خط حداقل جریان (Min-Flow / Anti-Surge) و وضعیت Fail-Safe شیرها" : "Verify minimum-flow recycle / anti-surge protection and fail-safe valve positions"]
  );

  if (hasDrumCol || hasRot) {
    push("More Flow",
      fa ? `افزایش بیش‌ازحد دبی در ${pTags}` : `Excessive flow rate into ${pTags}`,
      [fa ? "بازماندن شیر کنترلی بالادست (Fail Open) یا کار همزمان پمپ رزرو" : "Upstream control valve failing open or parallel duty+standby pump operation"],
      [fa ? "فومینگ/Flooding برج و سرریز مایع (Carryover) به تجهیزات پایین‌دست" : "Column foaming/flooding and liquid carryover downstream"],
      sg(["PDT","PDI","LAHH","LT","LIC","FV"]), 4, 2,
      [fa ? "پایش PDT برج‌ها و آماده‌باش تزریق ضدفوم (Anti-Foam)" : "Monitor column dP (PDT) continuously and maintain anti-foam readiness"]
    );
  }

  if (hasRot || maxP >= 30) {
    push("Reverse Flow",
      fa ? `برگشت جریان از بخش پرفشار (${maxP} bara) در ${pTags}` : `Reverse flow from high-pressure downstream (${maxP} bara) into ${pTags}`,
      [fa ? "تریپ پمپ/کمپرسور همزمان با گیرکردن شیر یک‌طرفه (Check Valve)" : "Pump/compressor trip combined with check valve failing to seat"],
      [fa ? `افزایش فشار مخرب بخش کم‌فشار بالادست و خطر رهایش ${isSour ? "گاز ترش H2S" : "هیدروکربن"}` : `Overpressure of low-pressure suction equipment and ${isSour ? "sour H2S" : "hydrocarbon"} release`],
      sg(["CHK","SDV","ESDV","PSV","UCP"]), isSour || maxP >= 60 ? 5 : 4, 2,
      [fa ? "بازرسی دوره‌ای چک‌ولوهای حیاتی و تست زمان بسته‌شدن SDV/ESDV" : "Inspect critical check valves and proof-test SDV/ESDV closure timing"]
    );
  }

  push("High Pressure",
    fa ? `افزایش فشار بالاتر از ${maxP} bara به سمت فشار طراحی ${maxDesP} barg` : `Overpressure above ${maxP} bara toward design ${maxDesP} barg`,
    [fa ? "مسدودشدن خروجی (Blocked Outlet)، Gas Blowby یا آتش‌سوزی خارجی (Fire Case)" : "Blocked outlet, upstream gas blowby, or external fire exposure"],
    [fa ? `پارگی تجهیز و رهایش فاجعه‌بار ${isSour ? "گاز سمی H2S" : "هیدروکربن پرفشار"} / Jet Fire` : `Loss of containment of ${isSour ? "lethal sour H2S gas" : "high-pressure hydrocarbon"} / jet fire`],
    sg(["PSV","PRV","BDV","PAHH","PT","PIC","ESDV","2oo3"]), isSour || maxP >= 60 || isCryo ? 5 : 4, 2,
    [fa ? "ممیزی قفل سربی باز (CSO) روی PSVها و تست دوره‌ای PAHH و BDV (EDP1)" : "Audit Car Seal Open (CSO) locks on all PSVs and proof-test PAHH & EDP1 BDV"]
  );

  if (isCryo || allStr.includes("105-") || allStr.includes("104-E-102")) {
    push("Low Temperature",
      fa ? `افت شدید دما / کرایوژنیک در ${pTags}` : `Cryogenic / low-temperature excursion in ${pTags}`,
      [fa ? "انبساط ناگهانی JT، تریپ توربواکسپندر یا ورود گاز سرد به خطوط فولاد کربنی" : "Sudden JT expansion, expander upset, or cold breakthrough into carbon steel lines"],
      [fa ? "شکست ترد فلز (Brittle Fracture)، یخ‌زدگی CO2 یا تشکیل هیدرات" : "Carbon-steel brittle fracture, CO2 freeze-out, or hydrate plugging"],
      sg(["TALL","TT","TIC","ESDV","ME","GD"]), isCryo ? 5 : 4, 2,
      [fa ? "تست اینترلاک TALL روی ESDV و آماده‌باش تزریق متانول (ME)" : "Proof-test TALL ESDV trips and maintain Methanol (ME) injection readiness"]
    );
  }

  if (hasDrumCol) {
    push("Low Level (Gas Blowby)",
      fa ? `افت شدید سطح مایع (Loss of Liquid Seal) در ${pTags}` : `Loss of liquid seal (Low Level) in ${pTags}`,
      [fa ? "بازماندن شیر کنترل سطح (LV Fail Open) یا خطای ترانسمیتر LT" : "Level control valve failing open or level transmitter drift"],
      [fa ? "عبور گاز پرفشار به ظرف/درین کم‌فشار (Gas Blowby) یا خشک‌کارکردن پمپ" : "High-pressure gas blowby into downstream LP vessel/drain or pump dry-run"],
      sg(["LALL","LT","LIC","SDV","PSV"]), maxP >= 30 ? 5 : 4, 2,
      [fa ? "تست SIL شیر قطع LALL (مانند SDV-0010 / SDV-0030) و کنترل ظرفیت PSV پایین‌دست" : "Verify SIL proof-test of LALL SDV and downstream vessel PSV sizing for gas blowby"]
    );
  }

  push("Composition / Contamination",
    fa ? `عبور ناخالصی (H2S / H2O / Hg / نشت داخلی) در ${pTags}` : `Contaminant breakthrough (H2S / H2O / Hg / internal leak) in ${pTags}`,
    [fa ? "اشباع بستر جاذب/حلال یا نشت داخلی مبدل/کلدباکس" : "Solvent/adsorbent saturation or internal exchanger/Cold Box leak"],
    [allStr.includes("104-R-102")
      ? (fa ? "عبور جیوه (Hg) و تخریب فاجعه‌بار کلدباکس آلومینیومی 105-E-101 (LME)!" : "Mercury (Hg) breakthrough causing catastrophic Liquid Metal Embrittlement of Aluminum Cold Box 105-E-101!")
      : (fa ? "خارج شدن محصول از Spec، فومینگ، یخ‌زدگی کلدباکس یا خوردگی اسیدی" : "Off-spec H2S/H2O breakthrough, Cold Box ice plugging, or internal casing gas leak")],
    sg(["AI","AE","GD","AAH","ESDV"]), (allStr.includes("104-R-102") || allStr.includes("105-E-101") || isSour) ? 5 : 3, 2,
    [fa ? "کالیبراسیون منظم آنالایزرهای آنلاین (H2O/Hg/H2S/GD) و نمونه‌برداری دوره‌ای" : "Maintain online analyzer calibration (H2O, Hg, H2S, Cold Box GD) and lab sampling"]
  );

  return {
    unit: plant.metadata.UnitNumber || "",
    node: node.name,
    node_summary: fa
      ? `نود «${node.name}» شامل ${eqs.length} تجهیز (${pTags}) با حداکثر فشار کاری ${maxP} bara.`
      : `Node "${node.name}" covering ${eqs.length} equipment items (${pTags}), max operating pressure ${maxP} bara.`,
    engine: "Browser DEXPI Graph Reasoning Engine",
    rows,
  };
}

async function runHazop() {
  const lang = document.getElementById("langSelect").value;
  const selNode = document.getElementById("hazopNodeSelect").value;
  const allNodes = getHazopNodes(CURRENT_PLANT);
  const targets = selNode === "__ALL__" ? allNodes : allNodes.filter(n => n.name === selNode);
  const status = document.getElementById("hazopStatus");
  status.textContent = "Analyzing DEXPI Knowledge Graph...";

  const results = [];
  for (const node of targets) {
    const res = generateOfflineHazopNode(CURRENT_PLANT, node, lang);
    results.push(res);
  }
  LAST_HAZOP_RESULTS = results;
  const totalRows = results.reduce((a, r) => a + r.rows.length, 0);
  status.textContent = `Engine: ${results[0]?.engine || "DEXPI"} | Nodes: ${results.length} | HAZOP Rows: ${totalRows}`;

  document.getElementById("hazopOutput").innerHTML = results.map(nr => `
    <div class="card"><strong>${nr.node}</strong><div style="font-size:12.5px; color:var(--muted);">${nr.node_summary}</div></div>
    <div class="table-wrap"><table>
      <thead><tr><th>ID</th><th>Guideword</th><th>Deviation</th><th>Causes</th><th>Consequences</th><th>Existing Safeguards (from DEXPI)</th><th>Risk (S×L)</th><th>Recommendations</th></tr></thead>
      <tbody>
        ${nr.rows.map(r => `
          <tr>
            <td><span class="code-tag">${r.id}</span></td>
            <td><b>${r.guideword}</b></td>
            <td>${r.deviation}</td>
            <td><ul>${r.causes.map(x => `<li>${x}</li>`).join("")}</ul></td>
            <td><ul>${r.consequences.map(x => `<li>${x}</li>`).join("")}</ul></td>
            <td>${r.safeguards.map(s => `<span class="code-tag">${s}</span>`).join(" ")}</td>
            <td style="text-align:center;"><span class="badge badge-${r.risk_band}">${r.risk_band} (${r.severity}×${r.likelihood}=${r.risk_score})</span></td>
            <td><ul>${r.recommendations.map(x => `<li>${x}</li>`).join("")}</ul></td>
          </tr>
        `).join("")}
      </tbody>
    </table></div><br/>
  `).join("");
}

function downloadHazopCsv() {
  if (!LAST_HAZOP_RESULTS.length) return;
  const esc = (v) => `"${String(v).replace(/"/g, '""')}"`;
  const lines = ["\ufeffUnit,Node,ID,Guideword,Deviation,Causes,Consequences,Existing Safeguards (DEXPI),Severity,Likelihood,Risk Score,Risk Band,Recommendations"];
  LAST_HAZOP_RESULTS.forEach(res => res.rows.forEach(r => {
    lines.push([res.unit, r.node, r.id, r.guideword, r.deviation, r.causes.join(" | "), r.consequences.join(" | "), r.safeguards.join(" | "), r.severity, r.likelihood, r.risk_score, r.risk_band, r.recommendations.join(" | ")].map(esc).join(","));
  }));
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `HAZOP_${CURRENT_MODEL}.csv`;
  a.click();
}

// =============================================================================
// 2. MOC IMPACT ANALYZER
// =============================================================================
function fillPresetMoc() {
  const presets = {
    "101": { eq: "EQ_101_D101", type: "Pressure / Operating Envelope Increase", p: 79, t: 35, desc: "Increase operating pressure of Sour Feed Gas KO Drum 101-D-101 to 79 bara (near 82 barg PSV set pressure)." },
    "102": { eq: "EQ_102_P102", type: "Pressure / Operating Envelope Increase", p: 240, t: 75, desc: "Increase HP MEG Injection Pump 102-P-102A/B/C discharge pressure to 240 bara for offshore SPD10." },
    "104": { eq: "EQ_104_R102", type: "Temporary Bypass / Safeguard Override", p: 62, t: 28, desc: "Temporary 48-hour bypass of Mercury Guard Reactor 104-R-102 for adsorbent replacement without shutting down Unit 105." },
    "105": { eq: "EQ_105_K101", type: "Temperature / Thermal Limit Change", p: 34, t: -15, desc: "Lower Treated Gas Compressor 105-K-101 suction temperature to -15°C due to upstream exchanger fouling." },
  };
  const pr = presets[CURRENT_PLANT?.metadata?.UnitNumber];
  if (!pr) return;
  document.getElementById("mocEqSelect").value = pr.eq;
  document.getElementById("mocType").value = pr.type;
  document.getElementById("mocP").value = pr.p;
  document.getElementById("mocT").value = pr.t;
  document.getElementById("mocDesc").value = pr.desc;
}

function runMoc() {
  const lang = document.getElementById("langSelect").value;
  const fa = lang === "fa";
  const eqId = document.getElementById("mocEqSelect").value;
  const ctype = document.getElementById("mocType").value;
  const cdesc = document.getElementById("mocDesc").value || ctype;
  const pp = document.getElementById("mocP").value !== "" ? Number(document.getElementById("mocP").value) : null;
  const pt = document.getElementById("mocT").value !== "" ? Number(document.getElementById("mocT").value) : null;

  const topo = getUpstreamDownstream(CURRENT_PLANT, eqId, 3);
  const sg = getEquipmentSafeguards(CURRENT_PLANT, eqId);
  const t = topo.target;
  const tag = t.tag;
  const desP = Number(t.DesignPressureBarg) || null;
  const isSour = String(t.ToxicOrSour).toLowerCase() === "true";
  const isCryo = String(t.Cryogenic).toLowerCase() === "true";
  const low = (ctype + " " + cdesc).toLowerCase();

  const findings = [];
  let maxSev = "MEDIUM";
  const rank = { LOW: 1, MEDIUM: 2, HIGH: 3, CRITICAL: 4 };
  const addF = (disc, sev, text, tags) => { if (rank[sev] > rank[maxSev]) maxSev = sev; findings.push({ disc, sev, text, tags }); };

  const psvTags = sg.valves.filter(v => v.class === "SafetyValve" || v.tag.includes("PSV")).map(v => v.tag);
  if (pp !== null && desP) {
    if (pp >= desP) addF("Relief / Mechanical Integrity", "CRITICAL", fa ? `فشار پیشنهادی (${pp} bara) از فشار طراحی ${tag} (${desP} barg) فراتر است!` : `Proposed pressure (${pp} bara) exceeds Design Pressure of ${tag} (${desP} barg)!`, [tag, ...psvTags]);
    else if (desP - pp < 0.1 * desP) addF("Relief / Flare Margin", "HIGH", fa ? `حاشیه فشار تا PSV (${desP} barg) کمتر از ۱۰٪ شده؛ خطر بازشدن مکرر PSV و افزایش بار فلر.` : `Margin to design/PSV set pressure (${desP} barg) is <10%; high risk of PSV simmering & flare load.`, [tag, ...psvTags]);
  }
  if (pt !== null && pt < 0 && !isCryo) {
    addF("Materials / Brittle Fracture", "CRITICAL", fa ? `دمای پیشنهادی (${pt}°C) زیر صفر است؛ خطر شکست ترد فولاد کربنی در ${tag} و خطوط پایین‌دست!` : `Proposed temperature (${pt}°C) violates MDMT — catastrophic carbon-steel brittle fracture risk on ${tag}!`, [tag, ...topo.downstream.slice(0,3).map(e=>e.tag)]);
  }
  if (/bypass|override|disable|بای‌پس|حذف/.test(low)) {
    const isHg = tag.includes("104-R-102");
    addF("LOPA / Safety Barrier", isHg || isSour || isCryo ? "CRITICAL" : "HIGH",
      isHg ? (fa ? "بای‌پس راکتور جیوه‌زدایی 104-R-102 باعث نفوذ جیوه و تردی فلز مایع (LME) و پارگی کلدباکس آلومینیومی 105-E-101 می‌شود!" : "Bypassing Mercury Guard 104-R-102 exposes Aluminum Cold Box 105-E-101 to catastrophic Liquid Metal Embrittlement (LME)!")
           : (fa ? `بای‌پس ${tag} یک لایه حفاظتی/فرایندی کلیدی را حذف می‌کند.` : `Bypassing ${tag} removes a primary process/safety barrier.`),
      [tag, ...topo.downstream.slice(0,4).map(e=>e.tag)]);
  }
  const usTags = topo.upstream.map(e => e.tag);
  const dsTags = topo.downstream.map(e => e.tag);
  addF("DEXPI Graph Topology Propagation", isSour || isCryo || dsTags.length >= 3 ? "HIGH" : "MEDIUM",
    fa ? `پیمایش گراف DEXPI نشان می‌دهد این تغییر بر ${usTags.length} تجهیز بالادست و ${dsTags.length} تجهیز پایین‌دست (${dsTags.slice(0,5).join(", ") || "—"}) اثر می‌گذارد.` : `DEXPI graph traversal identifies ${usTags.length} upstream and ${dsTags.length} downstream impacted equipment items (${dsTags.slice(0,5).join(", ") || "none"}).`,
    [...usTags.slice(0,2), ...dsTags.slice(0,4)]);

  const sisTags = [...sg.instruments.filter(i => i.SafetyLevel).map(i => i.tag), ...sg.valves.filter(v => v.InterlockLevel).map(v => v.tag)];
  if (sisTags.length) addF("SIS / ESD Interlocks", "HIGH", fa ? `نیاز به بازبینی Cause & Effect Matrix برای: ${sisTags.join(", ")}` : `Cause & Effect Matrix & setpoint review mandatory for: ${sisTags.join(", ")}`, sisTags);

  HIGHLIGHT_EQ = new Set([eqId, ...topo.downstream.map(e => e.id)]);
  HIGHLIGHT_LINES = new Set(topo.connectedLines.map(l => l.line_number));
  renderGraph();

  document.getElementById("mocOutput").innerHTML = `
    <div class="card">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <strong>MOC Impact Report — <span class="code-tag">${tag}</span> (${ctype})</strong>
        <span class="badge badge-${maxSev}">OVERALL RISK: ${maxSev}</span>
      </div>
      <div style="font-size:12px; color:var(--muted); margin-top:6px;">
        Upstream: ${usTags.map(x=>`<span class="code-tag">${x}</span>`).join(" ") || "—"}<br/>
        Downstream: ${dsTags.map(x=>`<span class="code-tag">${x}</span>`).join(" ") || "—"}
      </div>
    </div>
    <table>
      <thead><tr><th>Discipline</th><th>Severity</th><th>DEXPI Graph Safety Finding</th><th>Affected Tags</th></tr></thead>
      <tbody>${findings.map(f => `<tr><td><b>${f.disc}</b></td><td><span class="badge badge-${f.sev}">${f.sev}</span></td><td>${f.text}</td><td>${f.tags.map(x=>`<span class="code-tag">${x}</span>`).join(" ")}</td></tr>`).join("")}</tbody>
    </table>
    <div class="card" style="margin-top:10px;">
      <strong>Mandatory Pre-Startup Actions (PSSR):</strong>
      <ul>
        <li>Update P&amp;IDs, DEXPI PlantModel XML, and Cause &amp; Effect Matrix for ${tag}.</li>
        <li>Revalidate HAZOP/LOPA and PSV relief capacity before approving change.</li>
        <li>Complete Pre-Startup Safety Review (PSSR) and PCS operator briefing.${maxSev === "CRITICAL" ? " <b>(Plant Manager Technical Authority Sign-off Mandatory)</b>" : ""}</li>
      </ul>
    </div>
  `;
}

// =============================================================================
// 3. MAINTENANCE ISOLATION PLAN (LOTO & POSITIVE BLINDING)
// =============================================================================
function runIsolation() {
  const lang = document.getElementById("langSelect").value;
  const fa = lang === "fa";
  const eqId = document.getElementById("isoEqSelect").value;
  const scope = document.getElementById("isoScope").value;
  const topo = getUpstreamDownstream(CURRENT_PLANT, eqId, 1);
  const t = topo.target;
  const opP = Number(t.OperatingPressureBara) || 0;
  const opT = Number(t.OperatingTempC) || 25;
  const isSour = String(t.ToxicOrSour).toLowerCase() === "true";
  const isCryo = String(t.Cryogenic).toLowerCase() === "true";
  const reqDBB = isSour || isCryo || opP >= 40;
  const reqBlind = isSour || isCryo || opP >= 15 || /entry|hot|weld/i.test(scope);

  const bdvPaths = [], drainPaths = [];
  const bps = topo.connectedLines.map((line, idx) => {
    const dir = line.from_id === eqId ? "OUTLET" : "INLET";
    const peerId = dir === "OUTLET" ? line.to_id : line.from_id;
    const peer = CURRENT_PLANT.equipment[peerId]?.tag || peerId;
    const valves = line.components.filter(c => ["Valve","ControlValve"].includes(c.class)).map(c => c.tag);
    const chks = line.components.filter(c => c.class === "CheckValve").map(c => c.tag);
    line.components.forEach(c => { if (c.tag.includes("BDV")) bdvPaths.push(`${c.tag} on ${line.line_number} -> ${peer}`); });
    if (line.service_type === "DRAIN") drainPaths.push(`${line.line_number} -> ${peer}`);
    let method = line.service_type === "RELIEF_TO_FLARE"
      ? "Close/Lock ONLY AFTER full depressurization & draining (Verify CSO on PSV)"
      : (reqDBB && reqBlind ? "Double Block & Bleed (DBB) + Positive Blind (Spade / Spectacle Blind SP/BL)" : "Single Block + Positive Blind & LOTO");
    if (chks.length) method += ` [Check valve ${chks.join(",")} is NOT an isolation barrier]`;
    return { loto: `LOTO-${String(idx+1).padStart(2,"0")}`, line: line.line_number, dir: `${dir} (${line.service_type})`, peer, valves: valves.length ? valves : [`Nearest block valve on ${line.line_number}`], method };
  });

  const warnings = [];
  if (isSour) warnings.push(fa ? "سرویس ترش H2S: استفاده از SCBA، دتکتور شخصی H2S و نفر ایمنی (Standby) هنگام بازکردن فلنج و بلیندگذاری اجباری است." : "LETHAL H2S SOUR SERVICE: Mandatory SCBA, personal H2S monitor, and standby rescue during line breaking & blinding.");
  if (isCryo) warnings.push(fa ? `سرویس کرایوژنیک (${opT}°C): دیفراستینگ و گرم‌کردن تدریجی با نیتروژن گرم تا دمای محیط پیش از بازکردن فلنج الزامی است.` : `CRYOGENIC HAZARD (${opT}°C): Warm N2 defrosting and warm-up to ambient required before opening.`);
  if (opP >= 60) warnings.push(fa ? `فشار بالا (${opP} bara): شیر کنترلی و چک‌ولو مجاز به ایزولاسیون نیستند؛ DBB + بلیند مکانیکی الزامی است.` : `HIGH PRESSURE (${opP} bara): Control/check valves are NOT valid isolation barriers; DBB + Positive Blinding mandatory.`);

  HIGHLIGHT_EQ = new Set([eqId]);
  HIGHLIGHT_LINES = new Set(bps.map(b => b.line));
  renderGraph();

  const steps = fa ? [
    `۱. صدور پروانه کار (PTW) و گواهی ایزولاسیون (ICC) برای ${t.tag} (${scope}) با هماهنگی PCS.`,
    `۲. توقف تجهیز و بستن/قفل‌کردن (LOTO) تمام شیرهای مرزی در ${bps.length} خط متصل (و قطع MCC در تجهیزات دوار/کوره).`,
    `۳. تخلیه فشار به فلر (${bdvPaths[0] || "مسیر BDV / Vent واحد"}) تا فشار صفر روی گیج محلی (0 barg).`,
    `۴. تخلیه مایعات به درین بسته (${drainPaths[0] || "DR/DA/DP/MD"}) و چک عدم نشتی شیرهای مرزی (Bleed Check).`,
    `۵. پرجینگ با نیتروژن (N2) تا LEL = 0% و H2S < 1 ppm (و تهویه هوا تا O2 = 20.9% در صورت ورود به فضای بسته).`,
    `۶. نصب بلیند/اسپید (SP/BL) روی تمام نقاط مرزی، ثبت در Blind List و تایید تست گاز نهایی (Zero-Energy).`,
  ] : [
    `1. Issue Permit to Work (PTW) & Isolation Certificate (ICC) for ${t.tag} (${scope}); align with PCS Control Room.`,
    `2. Shut down equipment, rack out MCC breaker (if rotating/fired), and close/lock/tag all ${bps.length} boundary lines.`,
    `3. Depressurize to flare (${bdvPaths[0] || "Unit BDV / Flare vent"}) and confirm 0 barg on local PG.`,
    `4. Drain liquids to closed drain (${drainPaths[0] || "DR/DA/DP/MD"}) via LPT and prove boundary valve integrity.`,
    `5. Purge with Nitrogen (N2) until LEL = 0% and H2S < 1 ppm (air-ventilate to O2 = 20.9% if confined-space entry).`,
    `6. Install rated Spades / Spectacle Blinds at all boundary flanges, log in Blind Register, and sign final Gas Test.`,
  ];

  document.getElementById("isoOutput").innerHTML = `
    <div class="card">
      <strong>Maintenance Isolation Plan (LOTO &amp; Blinding) — <span class="code-tag">${t.tag}</span> (${t.Service || ""})</strong>
      <div style="font-size:12.5px; color:var(--accent); margin-top:4px;">Standard: <b>${reqDBB && reqBlind ? "Double Block & Bleed (DBB) + Positive Blinding (SP/BL)" : "Single Block + Positive Blinding & LOTO"}</b></div>
    </div>
    ${warnings.map(w => `<div class="warning-box">⚠️ ${w}</div>`).join("")}
    <div class="table-wrap"><table>
      <thead><tr><th>LOTO Tag</th><th>Line Number</th><th>Direction / Service</th><th>Connected To</th><th>Boundary Valves</th><th>Isolation Method</th></tr></thead>
      <tbody>${bps.map(b => `<tr><td><span class="code-tag">${b.loto}</span></td><td><span class="code-tag">${b.line}</span></td><td>${b.dir}</td><td><span class="code-tag">${b.peer}</span></td><td>${b.valves.map(v=>`<span class="code-tag">${v}</span>`).join(" ")}</td><td>${b.method}</td></tr>`).join("")}</tbody>
    </table></div>
    <div class="card" style="margin-top:10px;">
      <strong>Step-by-Step Isolation Sequence:</strong>
      <ul>${steps.map(s => `<li>${s}</li>`).join("")}</ul>
    </div>
  `;
}

// =============================================================================
// INTERACTIVE SVG DEXPI KNOWLEDGE GRAPH & UI WIRING
// =============================================================================
function renderGraph() {
  const svg = document.getElementById("pidSvg");
  const nodes = Object.values(CURRENT_PLANT.equipment);
  const edges = Object.values(CURRENT_PLANT.piping);

  const groups = [], gmap = {};
  nodes.forEach(n => {
    const g = n.ProcessNode || "General";
    if (!gmap[g]) { gmap[g] = []; groups.push(g); }
    gmap[g].push(n);
  });

  const colW = 240, rowH = 82;
  const width = Math.max(1260, groups.length * colW + 80);
  const maxRows = Math.max(...groups.map(g => gmap[g].length), 3);
  const height = Math.max(330, maxRows * rowH + 80);
  svg.setAttribute("width", width);
  svg.setAttribute("height", height);

  const pos = {};
  groups.forEach((g, gi) => gmap[g].forEach((n, ni) => { pos[n.id] = { x: 40 + gi * colW, y: 50 + ni * rowH }; }));

  let html = `<defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/></marker>
    <marker id="arrowHi" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#22c55e"/></marker>
  </defs>`;

  groups.forEach((g, gi) => {
    const x = 40 + gi * colW;
    html += `<rect x="${x-10}" y="10" width="${colW-20}" height="${height-20}" rx="10" fill="rgba(30,41,59,0.28)" stroke="#1e293b"/>`;
    html += `<text x="${x+(colW-40)/2}" y="29" text-anchor="middle" fill="#7dd3fc" font-size="11" font-weight="600">${g.slice(0,30)}</text>`;
  });

  edges.forEach(e => {
    const a = pos[e.from_id], b = pos[e.to_id];
    if (!a || !b) return;
    const x1 = a.x + 170, y1 = a.y + 26, x2 = b.x, y2 = b.y + 26;
    const isHi = HIGHLIGHT_LINES.has(e.line_number);
    const isRel = e.service_type === "RELIEF_TO_FLARE" || e.service_type === "DRAIN";
    const isSour = String(e.SourService).toLowerCase() === "true";
    const stroke = isHi ? "#22c55e" : (isRel ? "#ef4444" : (isSour ? "#f59e0b" : "#475569"));
    const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 - (Math.abs(y1 - y2) < 10 ? 12 : 0);
    html += `<path d="M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}" fill="none" stroke="${stroke}" stroke-width="${isHi?3:1.7}" stroke-dasharray="${isRel?"5,4":"none"}" marker-end="${isHi?"url(#arrowHi)":"url(#arrow)"}"/>`;
    if (e.components.length) {
      const lbl = e.components.map(c => c.tag.replace(/^\d+-/, "")).slice(0, 2).join(", ");
      html += `<rect x="${mx-48}" y="${my-10}" width="96" height="16" rx="4" fill="#0b1220" stroke="${stroke}" stroke-width="0.8"/>`;
      html += `<text x="${mx}" y="${my+2}" text-anchor="middle" fill="#e2e8f0" font-size="9.5" font-family="Consolas">${lbl.slice(0,18)}</text>`;
    }
  });

  nodes.forEach(n => {
    const p = pos[n.id];
    const isHi = HIGHLIGHT_EQ.has(n.id);
    const isFl = n.ProcessNode === "Safety Relief & Flare";
    const isSour = String(n.ToxicOrSour).toLowerCase() === "true";
    const isCryo = String(n.Cryogenic).toLowerCase() === "true";
    const border = isHi ? "#22c55e" : (isFl ? "#ef4444" : (isCryo ? "#22d3ee" : (isSour ? "#f59e0b" : "#38bdf8")));
    html += `<g style="cursor:pointer" onclick="inspectEq('${n.id}')">
      <rect x="${p.x}" y="${p.y}" width="170" height="54" rx="8" fill="${isHi?"#113322":"#111b2e"}" stroke="${border}" stroke-width="${isHi?2.6:1.5}"/>
      <text x="${p.x+85}" y="${p.y+18}" text-anchor="middle" fill="#fff" font-size="11.5" font-weight="700" font-family="Consolas">${n.tag}</text>
      <text x="${p.x+85}" y="${p.y+33}" text-anchor="middle" fill="#94a3b8" font-size="9.5">${String(n.Service||"").slice(0,26)}</text>
      <text x="${p.x+85}" y="${p.y+46}" text-anchor="middle" fill="${border}" font-size="9.5">${n.OperatingPressureBara!=null?n.OperatingPressureBara+" bara":""} ${n.OperatingTempC!=null?n.OperatingTempC+"°C":""}</text>
    </g>`;
  });
  svg.innerHTML = html;
}

function inspectEq(id) {
  const n = CURRENT_PLANT.equipment[id];
  if (!n) return;
  HIGHLIGHT_EQ = new Set([id]);
  HIGHLIGHT_LINES = new Set(Object.values(CURRENT_PLANT.piping).filter(p => p.from_id === id || p.to_id === id).map(p => p.line_number));
  renderGraph();
  if (document.getElementById("mocEqSelect").querySelector(`option[value="${id}"]`)) {
    document.getElementById("mocEqSelect").value = id;
    document.getElementById("isoEqSelect").value = id;
  }
  document.getElementById("eqInspector").innerHTML = `
    <strong><span class="code-tag">${n.tag}</span> ${n.Service || ""}</strong>
    <span>DEXPI Class: <b>${n.class}</b></span>
    <span>Operating / Design P: <b>${n.OperatingPressureBara ?? "—"} bara / ${n.DesignPressureBarg ?? "—"} barg</b></span>
    <span>Operating T: <b>${n.OperatingTempC ?? "—"} °C</b></span>
    <span>Fluid: <b>${n.Fluid || "—"}</b></span>
  `;
}

function selectModel(modelId, switchToHazop) {
  CURRENT_MODEL = modelId;
  CURRENT_PLANT = MODELS[modelId];
  HIGHLIGHT_EQ.clear();
  HIGHLIGHT_LINES.clear();

  const m = CURRENT_PLANT.metadata;
  document.getElementById("unitTitle").textContent = `Unit ${m.UnitNumber || ""} — ${m.UnitName || modelId}`;
  document.getElementById("unitDesc").textContent = m.UnitDescription || "";
  document.getElementById("xmlViewer").textContent = CURRENT_PLANT.rawXml;

  const nodes = getHazopNodes(CURRENT_PLANT);
  document.getElementById("statsRow").innerHTML = `
    <div class="stat-card"><div class="label">DEXPI Equipment</div><div class="value">${Object.keys(CURRENT_PLANT.equipment).length}</div></div>
    <div class="stat-card"><div class="label">Piping Network Systems</div><div class="value">${Object.keys(CURRENT_PLANT.piping).length}</div></div>
    <div class="stat-card"><div class="label">Safety Valves (PSV/ESDV/SDV/BDV)</div><div class="value">${Object.keys(CURRENT_PLANT.components).length}</div></div>
    <div class="stat-card"><div class="label">Instrumentation &amp; SIS Loops</div><div class="value">${Object.keys(CURRENT_PLANT.instrumentation).length}</div></div>
    <div class="stat-card"><div class="label">Auto-Partitioned HAZOP Nodes</div><div class="value">${nodes.length}</div></div>
  `;

  document.getElementById("hazopNodeSelect").innerHTML =
    `<option value="__ALL__">All Unit Nodes (${nodes.length} Nodes)</option>` +
    nodes.map(n => `<option value="${n.name}">${n.name} (${n.equipment.length} eq)</option>`).join("");

  const eqOpts = Object.values(CURRENT_PLANT.equipment)
    .filter(e => e.ProcessNode !== "Safety Relief & Flare")
    .map(e => `<option value="${e.id}">${e.tag} — ${e.Service || e.class}</option>`).join("");
  document.getElementById("mocEqSelect").innerHTML = eqOpts;
  document.getElementById("isoEqSelect").innerHTML = eqOpts;

  document.getElementById("instTableWrap").innerHTML = `<table><thead><tr><th>Tag</th><th>Variable</th><th>Function</th><th>Alarms / SIS</th><th>Description</th></tr></thead><tbody>` +
    Object.values(CURRENT_PLANT.instrumentation).map(i => `<tr><td><span class="code-tag">${i.tag}</span></td><td>${i.Variable||""}</td><td>${i.Function||""}</td><td>${i.Alarms||""} ${i.SafetyLevel?`<span class="badge badge-HIGH">${i.SafetyLevel}</span>`:""}</td><td>${i.Description||""}</td></tr>`).join("") +
    `</tbody></table>`;

  renderGraph();
  fillPresetMoc();
  runHazop();
  if (switchToHazop) openTab("hazop", document.getElementById("tabBtn-hazop"));
}

function downloadCurrentDexpiXml() {
  const blob = new Blob([CURRENT_PLANT.rawXml], { type: "application/xml;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${CURRENT_MODEL}.xml`;
  a.click();
}

function toggleLLMDrawer() { document.getElementById("llmDrawer").classList.toggle("open"); }
function openTab(name, btn) {
  document.querySelectorAll(".tab-content").forEach(el => el.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach(el => el.classList.remove("active"));
  document.getElementById("tab-" + name).classList.add("active");
  if (btn) btn.classList.add("active");
}

// Event Listeners
document.getElementById("langSelect").addEventListener("change", (e) => {
  const fa = e.target.value === "fa";
  document.documentElement.dir = fa ? "rtl" : "ltr";
  document.getElementById("heroTitle").textContent = fa
    ? "📷 آپلود عکس نقشه (PNG/JPG) یا فایل PDF نقشه P&ID / PFD"
    : "📷 Upload Any P&ID / PFD Image (PNG, JPG) or PDF Drawing";
  runHazop();
});

const dz = document.getElementById("dropZone");
dz.addEventListener("dragover", e => { e.preventDefault(); dz.classList.add("dragover"); });
dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
dz.addEventListener("drop", e => { e.preventDefault(); dz.classList.remove("dragover"); if (e.dataTransfer.files[0]) handleDrawingFile(e.dataTransfer.files[0]); });
document.getElementById("drawingUpload").addEventListener("change", e => { if (e.target.files[0]) handleDrawingFile(e.target.files[0]); });

document.getElementById("xmlUpload").addEventListener("change", async e => {
  const f = e.target.files[0]; if (!f) return;
  try {
    const text = await f.text();
    const id = "uploaded_" + f.name.replace(/[^a-zA-Z0-9_-]/g, "_");
    MODELS[id] = parseDexpiXml(text);
    const sel = document.getElementById("modelSelect");
    const opt = document.createElement("option");
    opt.value = id; opt.textContent = `Uploaded XML: ${f.name}`;
    sel.appendChild(opt); sel.value = id;
    selectModel(id, true);
  } catch (err) { alert("Invalid DEXPI XML: " + err.message); }
});

// Boot
(function init() {
  const sel = document.getElementById("modelSelect");
  Object.entries(EMBEDDED_XML).forEach(([id, xml]) => {
    MODELS[id] = parseDexpiXml(xml);
    const m = MODELS[id].metadata;
    const opt = document.createElement("option");
    opt.value = id;
    opt.textContent = `Unit ${m.UnitNumber} — ${m.UnitName}`;
    sel.appendChild(opt);
  });
  sel.onchange = () => selectModel(sel.value, true);
  const first = Object.keys(MODELS)[0];
  if (first) selectModel(first, false);
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    p = build_index_html()
    print(f"Built standalone GitHub Pages website: {p} ({p.stat().st_size:,} bytes)")
