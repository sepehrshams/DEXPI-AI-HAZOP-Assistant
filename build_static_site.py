"""
Builds the standalone, zero-backend GitHub Pages web application (`index.html`)
for DEXPI + Vision AI-Assisted Process Safety (HAZOP, MOC & Isolation Plans).

Design System: Architectural Black (#0A0A0A), Pure White (#FFFFFF), and Cobalt Blue (#0052FF)
with a 2-column Sidebar App Shell and crisp technical CAD-sheet graph styling.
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
  <title>DEXPI·PHA — Process Safety Intelligence (P&amp;ID Vision · HAZOP · MOC · LOTO)</title>
  <meta name="description" content="Open-source AI-assisted Process Hazard Analysis platform using DEXPI 1.3 / Proteus XML 4.1, P&ID symbol recognition, and LLMs for HAZOP (IEC 61882), MOC, and Maintenance Isolation Plans." />
  <style>
    :root {
      --black: #0a0a0a;
      --ink: #111827;
      --muted: #52525b;
      --white: #ffffff;
      --surface: #f8fafc;
      --surface2: #f1f5f9;
      --line: #e2e8f0;
      --line-strong: #cbd5e1;
      --blue: #0052ff;
      --blue-dark: #003cc7;
      --blue-soft: #eff6ff;
      --blue-mid: #dbeafe;
      --blue-ink: #1e3a8a;
    }

    * { box-sizing: border-box; }
    html, body { height: 100%; margin: 0; }
    body {
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Tahoma, sans-serif;
      background: var(--white);
      color: var(--ink);
      line-height: 1.55;
      display: flex;
      flex-direction: column;
    }

    /* Top Jet-Black Masthead */
    .masthead {
      background: var(--black);
      color: var(--white);
      padding: 0 24px;
      height: 60px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      border-bottom: 2px solid var(--blue);
      flex-shrink: 0;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      min-width: 0;
    }
    .logo-mark {
      width: 34px;
      height: 34px;
      border-radius: 7px;
      background: var(--blue);
      color: var(--white);
      font-weight: 800;
      font-size: 13px;
      letter-spacing: -0.5px;
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }
    .brand-title { font-size: 15px; font-weight: 700; letter-spacing: -0.02em; color: var(--white); }
    .brand-sub { font-size: 11px; color: #a1a1aa; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

    .mast-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .mast-actions select, .mast-actions button, .mast-actions a {
      height: 34px;
      border-radius: 6px;
      font-size: 12.5px;
      font-family: inherit;
    }
    .mast-select {
      background: #18181b;
      color: var(--white);
      border: 1px solid #3f3f46;
      padding: 0 10px;
      max-width: 310px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .mast-btn {
      background: transparent;
      color: var(--white);
      border: 1px solid #3f3f46;
      padding: 0 12px;
      cursor: pointer;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      text-decoration: none;
      transition: 0.15s;
    }
    .mast-btn:hover { background: #27272a; border-color: #71717a; }
    .mast-btn.blue { background: var(--blue); border-color: var(--blue); color: var(--white); }
    .mast-btn.blue:hover { background: var(--blue-dark); }

    /* Two-Column App Shell */
    .shell {
      display: flex;
      flex: 1;
      min-height: 0;
    }

    /* Left Navigation Rail */
    .sidebar {
      width: 280px;
      flex-shrink: 0;
      background: var(--surface);
      border-inline-end: 1px solid var(--line);
      padding: 18px 14px 28px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }
    .rail-label {
      font-size: 10.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      margin-bottom: 8px;
      padding: 0 6px;
    }
    .nav-list { display: flex; flex-direction: column; gap: 4px; }
    .nav-item {
      width: 100%;
      text-align: start;
      background: transparent;
      border: 1px solid transparent;
      border-radius: 7px;
      padding: 9px 11px;
      cursor: pointer;
      color: var(--ink);
      font-size: 13px;
      font-weight: 600;
      display: flex;
      align-items: center;
      gap: 10px;
      transition: 0.14s;
    }
    .nav-item .step-num {
      font-family: Consolas, monospace;
      font-size: 11px;
      font-weight: 700;
      width: 24px;
      height: 22px;
      border-radius: 5px;
      background: var(--white);
      border: 1px solid var(--line-strong);
      color: var(--muted);
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }
    .nav-item:hover { background: var(--white); border-color: var(--line); }
    .nav-item.active {
      background: var(--black);
      color: var(--white);
      border-color: var(--black);
    }
    .nav-item.active .step-num {
      background: var(--blue);
      border-color: var(--blue);
      color: var(--white);
    }

    /* Sidebar Upload Mini-Box */
    .rail-box {
      background: var(--white);
      border: 1px solid var(--line-strong);
      border-radius: 9px;
      padding: 12px;
    }
    .rail-box.drop-active { border-color: var(--blue); background: var(--blue-soft); }
    .rail-box h4 { margin: 0 0 4px; font-size: 12.5px; color: var(--black); }
    .rail-box p { margin: 0 0 10px; font-size: 11.5px; color: var(--muted); }

    .kpi-mini-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 7px;
    }
    .kpi-mini {
      background: var(--white);
      border: 1px solid var(--line);
      border-radius: 7px;
      padding: 8px 10px;
    }
    .kpi-mini .k-lbl { font-size: 10px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
    .kpi-mini .k-val { font-size: 18px; font-weight: 800; color: var(--black); font-family: Consolas, monospace; }
    .kpi-mini .k-val.blue { color: var(--blue); }

    /* Main Workspace Canvas */
    .workspace {
      flex: 1;
      min-width: 0;
      overflow-y: auto;
      padding: 24px 28px 48px;
      background: var(--white);
    }

    .page-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      flex-wrap: wrap;
      gap: 12px;
      padding-bottom: 16px;
      margin-bottom: 20px;
      border-bottom: 1.5px solid var(--black);
    }
    .page-kicker {
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--blue);
      margin-bottom: 3px;
    }
    .page-header h2 { margin: 0; font-size: 21px; font-weight: 800; color: var(--black); letter-spacing: -0.02em; }
    .page-header .sub { margin: 4px 0 0; font-size: 13px; color: var(--muted); }

    .std-tags { display: flex; flex-wrap: wrap; gap: 6px; }
    .std-tag {
      font-size: 11px;
      font-weight: 600;
      padding: 3px 9px;
      border-radius: 4px;
      border: 1px solid var(--line-strong);
      background: var(--surface);
      color: var(--black);
      font-family: Consolas, monospace;
    }
    .std-tag.blue { background: var(--blue-soft); border-color: #93c5fd; color: var(--blue-ink); }

    /* Form Controls & Buttons */
    select, input, textarea {
      background: var(--white);
      color: var(--ink);
      border: 1px solid var(--line-strong);
      border-radius: 6px;
      padding: 8px 11px;
      font-family: inherit;
      font-size: 13px;
    }
    select:focus, input:focus, textarea:focus {
      outline: none;
      border-color: var(--blue);
      box-shadow: 0 0 0 3px rgba(0, 82, 255, 0.12);
    }

    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      padding: 8px 14px;
      border-radius: 6px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      border: 1px solid var(--black);
      background: var(--white);
      color: var(--black);
      text-decoration: none;
      transition: 0.14s;
      font-family: inherit;
    }
    .btn:hover { background: var(--surface2); }
    .btn.primary { background: var(--blue); border-color: var(--blue); color: var(--white); }
    .btn.primary:hover { background: var(--blue-dark); }
    .btn.dark { background: var(--black); border-color: var(--black); color: var(--white); }
    .btn.dark:hover { background: #27272a; }
    .btn.full { width: 100%; }

    /* Views */
    .view { display: none; }
    .view.active { display: block; }

    /* Dropzone Hero inside Vision View */
    .upload-zone {
      border: 2px dashed var(--black);
      border-radius: 10px;
      padding: 26px 24px;
      background:
        radial-gradient(#cbd5e1 1px, transparent 1px) 0 0 / 18px 18px,
        var(--surface);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 18px;
      transition: 0.15s;
    }
    .upload-zone.dragover { border-color: var(--blue); background: var(--blue-soft); }
    .upload-zone h3 { margin: 0 0 4px; font-size: 16px; color: var(--black); }
    .upload-zone p { margin: 0; font-size: 13px; color: var(--muted); max-width: 680px; }

    /* Cards & Controls */
    .control-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      padding: 12px 14px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: 8px;
      margin-bottom: 16px;
    }
    .card {
      background: var(--white);
      border: 1px solid var(--line-strong);
      border-radius: 8px;
      padding: 15px 17px;
      margin-bottom: 14px;
    }
    .card.tint { background: var(--surface); }
    .card.blue-left { border-inline-start: 4px solid var(--blue); }
    .card.black-left { border-inline-start: 4px solid var(--black); }

    .callout-hazard {
      background: var(--black);
      color: var(--white);
      border-inline-start: 4px solid var(--blue);
      border-radius: 7px;
      padding: 10px 13px;
      margin-bottom: 8px;
      font-size: 13px;
    }
    .callout-rec {
      background: var(--blue-soft);
      color: var(--blue-ink);
      border: 1px solid #bfdbfe;
      border-inline-start: 4px solid var(--blue);
      border-radius: 7px;
      padding: 10px 13px;
      margin-bottom: 8px;
      font-size: 13px;
    }

    /* Tables — Pure Black Header, Crisp Grid */
    .table-wrap { width: 100%; overflow-x: auto; border: 1px solid var(--line-strong); border-radius: 8px; margin-top: 10px; }
    table { width: 100%; border-collapse: collapse; font-size: 12.5px; min-width: 720px; background: var(--white); }
    th {
      background: var(--black);
      color: var(--white);
      font-weight: 600;
      padding: 9px 11px;
      border-bottom: 2px solid var(--blue);
      white-space: nowrap;
    }
    td {
      padding: 9px 11px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
      color: var(--ink);
    }
    html[dir="ltr"] th, html[dir="ltr"] td { text-align: left; }
    html[dir="rtl"] th, html[dir="rtl"] td { text-align: right; }
    tbody tr:nth-child(even) { background: var(--surface); }
    tbody tr:hover { background: var(--blue-soft); }

    /* Monochrome + Blue Risk Badges */
    .badge {
      display: inline-block;
      padding: 2px 9px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.04em;
      white-space: nowrap;
      font-family: Consolas, monospace;
    }
    .badge-CRITICAL { background: var(--black); color: var(--white); border: 1px solid var(--black); }
    .badge-HIGH { background: var(--blue); color: var(--white); border: 1px solid var(--blue); }
    .badge-MEDIUM { background: var(--blue-mid); color: var(--blue-ink); border: 1px solid #93c5fd; }
    .badge-LOW { background: var(--white); color: var(--muted); border: 1px solid var(--line-strong); }

    .code-tag {
      font-family: Consolas, monospace;
      background: var(--surface2);
      border: 1px solid var(--line-strong);
      color: var(--black);
      padding: 1px 6px;
      border-radius: 4px;
      font-size: 11.2px;
      display: inline-block;
      margin: 2px;
      direction: ltr;
      white-space: nowrap;
    }
    .code-tag.blue { background: var(--blue-soft); border-color: #93c5fd; color: var(--blue-ink); }

    /* Architectural White Blueprint Graph Sheet */
    .blueprint-sheet {
      border: 1.5px solid var(--black);
      border-radius: 8px;
      overflow-x: auto;
      background:
        linear-gradient(to right, #f1f5f9 1px, transparent 1px) 0 0 / 24px 24px,
        linear-gradient(to bottom, #f1f5f9 1px, transparent 1px) 0 0 / 24px 24px,
        var(--white);
      padding: 8px;
    }
    .inspector-bar {
      margin-top: 10px;
      padding: 11px 14px;
      background: var(--surface);
      border: 1px solid var(--line-strong);
      border-inline-start: 4px solid var(--blue);
      border-radius: 7px;
      font-size: 12.5px;
      display: flex;
      flex-wrap: wrap;
      gap: 14px;
      align-items: center;
    }
    .legend-bar { display: flex; flex-wrap: wrap; gap: 14px; font-size: 11.5px; color: var(--muted); margin-bottom: 10px; }
    .lg-item { display: inline-flex; align-items: center; gap: 6px; }
    .lg-swatch { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }

    .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 16px; }
    .annotated-img { width: 100%; border: 1.5px solid var(--black); border-radius: 8px; background: var(--white); cursor: zoom-in; }
    pre {
      background: #0a0a0a;
      color: #dbeafe;
      border-radius: 8px;
      padding: 14px;
      max-height: 480px;
      overflow: auto;
      font-size: 11.5px;
      direction: ltr;
      text-align: left;
      margin: 0;
    }
    ul { margin: 4px 0; padding-inline-start: 18px; }

    .llm-panel {
      display: none;
      margin-top: 10px;
      padding-top: 10px;
      border-top: 1px solid var(--line);
      flex-direction: column;
      gap: 7px;
    }
    .llm-panel.open { display: flex; }

    @media (max-width: 960px) {
      .shell { flex-direction: column; }
      .sidebar { width: 100%; border-inline-end: none; border-bottom: 1px solid var(--line); }
      .workspace { padding: 16px; }
    }
    @media print {
      .masthead, .sidebar, .control-bar, .upload-zone { display: none !important; }
      .workspace { padding: 0; overflow: visible; }
      .view { display: block !important; }
    }
  </style>
</head>
<body>
  <!-- Jet-Black Architectural Masthead -->
  <header class="masthead">
    <div class="brand">
      <div class="logo-mark">DX</div>
      <div>
        <div class="brand-title">DEXPI·PHA — Process Safety Intelligence</div>
        <div class="brand-sub">Open DEXPI 1.3 / Proteus XML 4.1 · P&amp;ID Recognition · IEC 61882 HAZOP · MOC · LOTO</div>
      </div>
    </div>
    <div class="mast-actions">
      <select id="modelSelect" class="mast-select" title="Select Plant DEXPI Model"></select>
      <select id="langSelect" class="mast-select" style="width:125px;" title="Language">
        <option value="en">English</option>
        <option value="fa">فارسی</option>
      </select>
      <button class="mast-btn" onclick="window.print()">Print / PDF</button>
      <a class="mast-btn blue" href="https://github.com/sepehrshams/DEXPI-AI-HAZOP-Assistant" target="_blank" rel="noopener">GitHub Code ↗</a>
    </div>
  </header>

  <!-- 2-Column Editorial App Shell -->
  <div class="shell">
    <!-- Left Navigation & Telemetry Rail -->
    <aside class="sidebar">
      <div>
        <div class="rail-label">Safety Workflows</div>
        <nav class="nav-list">
          <button id="nav-vision" class="nav-item active" onclick="switchView('vision')">
            <span class="step-num">01</span><span>P&amp;ID Vision &amp; Symbols</span>
          </button>
          <button id="nav-hazop" class="nav-item" onclick="switchView('hazop')">
            <span class="step-num">02</span><span>HAZOP Study (IEC 61882)</span>
          </button>
          <button id="nav-moc" class="nav-item" onclick="switchView('moc')">
            <span class="step-num">03</span><span>MOC Impact Analyzer</span>
          </button>
          <button id="nav-isolation" class="nav-item" onclick="switchView('isolation')">
            <span class="step-num">04</span><span>LOTO Isolation Plans</span>
          </button>
          <button id="nav-graph" class="nav-item" onclick="switchView('graph')">
            <span class="step-num">05</span><span>DEXPI Process Graph</span>
          </button>
          <button id="nav-xml" class="nav-item" onclick="switchView('xml')">
            <span class="step-num">06</span><span>Proteus XML &amp; SIS</span>
          </button>
        </nav>
      </div>

      <!-- Quick Import Card -->
      <div class="rail-box">
        <h4>Import Engineering Files</h4>
        <p>Load a P&amp;ID image/PDF or any DEXPI 1.3 Proteus <code>.xml</code> file directly in your browser.</p>
        <div style="display:flex; flex-direction:column; gap:7px;">
          <label class="btn primary full" style="cursor:pointer;">
            Upload P&amp;ID Image / PDF
            <input id="railDrawingUpload" type="file" accept=".png,.jpg,.jpeg,.webp,.bmp,.pdf" style="display:none" />
          </label>
          <label class="btn full" style="cursor:pointer;">
            Upload DEXPI XML (.xml)
            <input id="xmlUpload" type="file" accept=".xml" style="display:none" />
          </label>
        </div>
      </div>

      <!-- Model Telemetry -->
      <div>
        <div class="rail-label">Active DEXPI Model</div>
        <div class="kpi-mini-grid" id="statsRow"></div>
      </div>

      <!-- Optional Live Vision/LLM Engine -->
      <div class="rail-box">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <h4 style="margin:0;">AI / LLM Engine</h4>
          <button class="btn" style="padding:3px 8px; font-size:11px;" onclick="toggleLLM()">Configure</button>
        </div>
        <div id="llmBadge" style="font-size:11.5px; color:var(--blue); font-weight:600; margin-top:4px;">Mode: Built-in Offline Engine (Free)</div>
        <div id="llmPanel" class="llm-panel">
          <select id="llmMode" onchange="updateLLMBadge()">
            <option value="offline">Built-in Browser Engine (Free, No Key)</option>
            <option value="live">Live LLM (OpenAI / OpenRouter / Ollama)</option>
          </select>
          <input id="llmBaseUrl" type="text" value="https://api.openai.com/v1" placeholder="Base URL" />
          <input id="llmModel" type="text" value="gpt-4o-mini" placeholder="Model (gpt-4o / qwen2.5vl)" />
          <input id="llmApiKey" type="password" placeholder="API Key (in memory only)" />
        </div>
      </div>

      <div class="rail-box" style="border-inline-start:3px solid var(--black); font-size:11px; color:var(--muted); line-height:1.45;">
        <strong style="color:var(--black); display:block; margin-bottom:2px;">Engineering Notice</strong>
        Research &amp; decision-support prototype. Automated HAZOP, MOC, and LOTO outputs do not replace a formal PHA workshop, Process Safety Engineer review, or approved Permit-to-Work.
      </div>
    </aside>

    <!-- Pure-White Engineering Workspace -->
    <main class="workspace">
      <div class="page-header">
        <div>
          <div class="page-kicker" id="unitKicker">DEXPI 1.3 · PROTEUS XML 4.1</div>
          <h2 id="unitTitle">Unit 101 — Gas Treatment / Acid Gas Removal</h2>
          <div class="sub" id="unitDesc"></div>
        </div>
        <div class="std-tags">
          <span class="std-tag blue">DEXPI 1.3</span>
          <span class="std-tag">IEC 61882</span>
          <span class="std-tag">ISA-5.1</span>
          <span class="std-tag">ISO-10628</span>
        </div>
      </div>

      <!-- VIEW 1: P&ID VISION & SYMBOL RECOGNITION -->
      <section id="view-vision" class="view active">
        <div id="dropZone" class="upload-zone">
          <div>
            <h3 id="heroTitle">Upload P&amp;ID / PFD Drawing (PNG, JPG, or PDF)</h3>
            <p id="heroDesc">Drag &amp; drop a drawing to recognize process and safety symbols (<code>ESDV, SDV, BDV, PSV, PRV, KV, PT/LT/TT/AI/GD, ESD1/SD2/SD3/EDP1</code>), explain what process is occurring, identify hazards &amp; recommendations, and synthesize a DEXPI XML model.</p>
          </div>
          <div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
            <label class="btn primary" style="cursor:pointer;">
              Select Drawing File
              <input id="drawingUpload" type="file" accept=".png,.jpg,.jpeg,.webp,.bmp,.pdf" style="display:none" />
            </label>
            <button class="btn dark" onclick="runDemoSyntheticDrawing()">Run Sample P&amp;ID Demo</button>
          </div>
        </div>
        <div id="uploadStatus" style="font-size:12.5px; color:var(--blue); font-weight:600; margin-bottom:12px;"></div>
        <div id="visionOutput">
          <div class="card tint blue-left">
            <strong>How This Works</strong>
            <p style="margin:6px 0 0; font-size:13px; color:var(--muted);">
              Click <b>Run Sample P&amp;ID Demo</b> or upload your own P&amp;ID image/PDF to run automated symbol detection, generate an annotated sheet, read the process narrative + hazards + recommendations, and auto-build a DEXPI model. You can also explore the 4 pre-loaded gas-processing DEXPI units (Units 101, 102, 104, 105) directly from the left navigation rail.
            </p>
          </div>
        </div>
      </section>

      <!-- VIEW 2: HAZOP STUDY -->
      <section id="view-hazop" class="view">
        <div class="control-bar">
          <label><strong>HAZOP Node:</strong></label>
          <select id="hazopNodeSelect"></select>
          <button class="btn primary" onclick="runHazop()">Run HAZOP Analysis</button>
          <button class="btn dark" onclick="downloadHazopCsv()">Export Excel (CSV)</button>
          <span id="hazopStatus" style="font-size:12px; color:var(--muted);"></span>
        </div>
        <div id="hazopOutput"></div>
      </section>

      <!-- VIEW 3: MOC IMPACT ANALYZER -->
      <section id="view-moc" class="view">
        <div class="control-bar">
          <label><strong>Target Equipment:</strong></label>
          <select id="mocEqSelect"></select>
          <label><strong>Change Type:</strong></label>
          <select id="mocType">
            <option value="Pressure / Operating Envelope Increase">Pressure / Operating Envelope Increase</option>
            <option value="Temporary Bypass / Safeguard Override">Temporary Bypass / Safeguard Override</option>
            <option value="Temperature / Thermal Limit Change">Temperature / Thermal Limit Change</option>
            <option value="Equipment / Control Setpoint Modification">Equipment / Control Setpoint Modification</option>
          </select>
          <span style="display:inline-flex; align-items:center; gap:6px;"><label><strong>P (bara):</strong></label>
          <input id="mocP" type="number" step="0.5" placeholder="P" style="width:95px;" /></span>
          <span style="display:inline-flex; align-items:center; gap:6px;"><label><strong>T (°C):</strong></label>
          <input id="mocT" type="number" step="1" placeholder="T" style="width:90px;" /></span>
        </div>
        <div style="display:flex; gap:10px; flex-wrap:wrap; margin-bottom:14px;">
          <textarea id="mocDesc" rows="2" style="flex:1; min-width:280px;" placeholder="Describe the proposed engineering change..."></textarea>
          <button class="btn primary" onclick="runMoc()">Analyze MOC Impact</button>
          <button class="btn" onclick="fillPresetMoc()">Load Unit Preset</button>
        </div>
        <div id="mocOutput"></div>
      </section>

      <!-- VIEW 4: LOTO ISOLATION PLAN -->
      <section id="view-isolation" class="view">
        <div class="control-bar">
          <label><strong>Target Equipment:</strong></label>
          <select id="isoEqSelect"></select>
          <label><strong>Work Scope:</strong></label>
          <select id="isoScope">
            <option value="Internal Inspection / Confined Space Vessel Entry">Internal Inspection / Confined Space Entry</option>
            <option value="Hot Work / Welding on Nozzle or Shell">Hot Work / Welding</option>
            <option value="Mechanical Seal / Rotating Equipment Overhaul">Mechanical Seal / Rotating Equipment Overhaul</option>
            <option value="Catalyst / Molecular Sieve Replacement">Catalyst / Molecular Sieve Replacement</option>
          </select>
          <button class="btn primary" onclick="runIsolation()">Generate LOTO &amp; Blinding Plan</button>
        </div>
        <div id="isoOutput"></div>
      </section>

      <!-- VIEW 5: INTERACTIVE DEXPI BLUEPRINT GRAPH -->
      <section id="view-graph" class="view">
        <div class="legend-bar">
          <span class="lg-item"><span class="lg-swatch" style="background:#ffffff; border:2px solid #0a0a0a;"></span>Standard Equipment</span>
          <span class="lg-item"><span class="lg-swatch" style="background:#0a0a0a;"></span>Sour / H2S Service</span>
          <span class="lg-item"><span class="lg-swatch" style="background:#eff6ff; border:2px solid #0052ff;"></span>Cryogenic (&lt;0°C)</span>
          <span class="lg-item"><span class="lg-swatch" style="background:#ffffff; border:2px dashed #0a0a0a;"></span>Flare / Relief / Drain</span>
          <span class="lg-item"><span class="lg-swatch" style="background:#0052ff;"></span>Selected / Active MOC &amp; LOTO Path</span>
        </div>
        <div class="blueprint-sheet" dir="ltr">
          <svg id="pidSvg" dir="ltr" width="1360" height="380"></svg>
        </div>
        <div id="eqInspector" class="inspector-bar">
          Click any equipment block on the blueprint graph to inspect Design/Operating P&amp;T, piping lines, and select it for MOC or LOTO Isolation.
        </div>
      </section>

      <!-- VIEW 6: DEXPI PROTEUS XML & SIS INTERLOCKS -->
      <section id="view-xml" class="view">
        <div class="control-bar">
          <button class="btn primary" onclick="downloadCurrentDexpiXml()">Download DEXPI Proteus XML (.xml)</button>
          <span style="font-size:12px; color:var(--muted);">Valid DEXPI 1.3 / Proteus XML 4.1 PlantModel with POSC Caesar RDL URIs.</span>
        </div>
        <div class="grid-2">
          <div>
            <h4 style="margin:0 0 8px;">Proteus XML Source</h4>
            <pre id="xmlViewer"></pre>
          </div>
          <div>
            <h4 style="margin:0 0 8px;">Parsed Instrumentation &amp; SIS Interlocks</h4>
            <div id="instTableWrap"></div>
          </div>
        </div>
      </section>
    </main>
  </div>

  <!-- Optional CDN libraries for Browser-side PDF rendering & OCR -->
  <script src="https://cdn.jsdelivr.net/npm/pdfjs-dist@3.11.174/build/pdf.min.js" defer></script>
  <script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js" defer></script>

<script>
// =============================================================================
// EMBEDDED DEXPI 1.3 / PROTEUS XML 4.1 MODELS
// =============================================================================
const EMBEDDED_XML = __EMBEDDED_DEXPI_XML__;

const MODELS = {};
let CURRENT_MODEL = "";
let CURRENT_PLANT = null;
let LAST_HAZOP_RESULTS = [];
let HIGHLIGHT_EQ = new Set();
let HIGHLIGHT_LINES = new Set();

// =============================================================================
// SYMBOL KNOWLEDGE BASE (ISO-10628 / ISA-5.1 / Project Legend 0001-0013D)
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
// DEXPI 1.3 / PROTEUS XML 4.1 PARSER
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
      if (!m.UnitNumber && m.ProjectCode) m.UnitNumber = m.ProjectCode;
      if (!m.UnitName && m.ModelName) m.UnitName = m.ModelName;
      if (!m.UnitDescription && m.ProjectDescription) m.UnitDescription = m.ProjectDescription;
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
          if (t === "measures" || t === "refers to") measures.push(item);
          else if (t === "actuates" || t === "is connected to") controls.push(item);
          else if (t === "triggers_safety_trip" || t === "is logically connected to") trips.push(item);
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
// LIVE LLM CLIENT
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

function toggleLLM() { document.getElementById("llmPanel").classList.toggle("open"); }
function updateLLMBadge() {
  const m = document.getElementById("llmMode").value;
  document.getElementById("llmBadge").textContent = m === "live" ? "Mode: Live Multimodal LLM API" : "Mode: Built-in Offline Engine (Free)";
}

async function callLiveLLM(systemPrompt, userContent) {
  const cfg = getLLMSettings();
  if (cfg.mode !== "live" || (!cfg.apiKey && !cfg.baseUrl.includes("localhost") && !cfg.baseUrl.includes("127.0.0.1"))) {
    return { data: null, engine: "Browser DEXPI Graph Engine" };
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
    if (m[1]) return { data: JSON.parse(m[1]), engine: `Live LLM (${cfg.model})` };
  } catch (e) { console.warn("Live LLM fallback:", e); }
  return { data: null, engine: "Browser DEXPI Graph Engine" };
}

// =============================================================================
// 01. P&ID VISION & SYMBOL RECOGNITION (with Table / Title-Block Exclusion)
// =============================================================================
function detectTableRegions(canvas) {
  const W = canvas.width, H = canvas.height;
  const regions = [
    // Always exclude standard bottom-right CAD title block
    { x0: W * 0.74, y0: H * 0.75, x1: W, y1: H, kind: "title_block" },
  ];
  try {
    // Downsample to ~700px wide for fast horizontal + vertical grid-line detection
    const scale = Math.min(1, 700 / Math.max(W, 1));
    const sw = Math.max(10, Math.round(W * scale));
    const sh = Math.max(10, Math.round(H * scale));
    const tmp = document.createElement("canvas");
    tmp.width = sw; tmp.height = sh;
    const tctx = tmp.getContext("2d");
    tctx.drawImage(canvas, 0, 0, sw, sh);
    const data = tctx.getImageData(0, 0, sw, sh).data;
    const dark = new Uint8Array(sw * sh);
    for (let i = 0; i < sw * sh; i++) {
      const r = data[i * 4], g = data[i * 4 + 1], b = data[i * 4 + 2];
      dark[i] = (0.299 * r + 0.587 * g + 0.114 * b) < 205 ? 1 : 0;
    }

    // Extract long horizontal segments (len >= 5% sw) and vertical segments (len >= 4% sh)
    const minH = Math.max(18, Math.round(sw * 0.05));
    const minV = Math.max(14, Math.round(sh * 0.04));
    const hMask = new Uint8Array(sw * sh);
    const vMask = new Uint8Array(sw * sh);

    for (let y = 0; y < sh; y++) {
      let run = 0;
      for (let x = 0; x <= sw; x++) {
        if (x < sw && dark[y * sw + x]) { run++; }
        else {
          if (run >= minH) { for (let k = x - run; k < x; k++) hMask[y * sw + k] = 1; }
          run = 0;
        }
      }
    }
    for (let x = 0; x < sw; x++) {
      let run = 0;
      for (let y = 0; y <= sh; y++) {
        if (y < sh && dark[y * sw + x]) { run++; }
        else {
          if (run >= minV) { for (let k = y - run; k < y; k++) vMask[k * sw + x] = 1; }
          run = 0;
        }
      }
    }

    // Connected components of (hMask | vMask) with 1px dilation
    const grid = new Uint8Array(sw * sh);
    for (let i = 0; i < sw * sh; i++) if (hMask[i] || vMask[i]) grid[i] = 1;
    const vis = new Uint8Array(sw * sh);
    const q = new Int32Array(sw * sh);

    for (let y = 1; y < sh - 1; y++) {
      for (let x = 1; x < sw - 1; x++) {
        const idx = y * sw + x;
        if (!grid[idx] || vis[idx]) continue;
        let head = 0, tail = 0;
        q[tail++] = idx; vis[idx] = 1;
        let bx0 = x, by0 = y, bx1 = x, by1 = y;
        while (head < tail) {
          const cur = q[head++];
          const cy = (cur / sw) | 0, cx = cur % sw;
          if (cx < bx0) bx0 = cx; if (cx > bx1) bx1 = cx;
          if (cy < by0) by0 = cy; if (cy > by1) by1 = cy;
          for (let dy = -2; dy <= 2; dy++) {
            const ny = cy + dy; if (ny < 0 || ny >= sh) continue;
            for (let dx = -2; dx <= 2; dx++) {
              const nx = cx + dx; if (nx < 0 || nx >= sw) continue;
              const ni = ny * sw + nx;
              if (grid[ni] && !vis[ni]) { vis[ni] = 1; q[tail++] = ni; }
            }
          }
        }
        const bw = bx1 - bx0 + 1, bh = by1 - by0 + 1;
        if (bw > sw * 0.9 || bh > sh * 0.9 || bw < sw * 0.05 || bh < sh * 0.03) continue;

        // Count distinct spanning horizontal rows & vertical columns inside component
        let hRuns = 0, inH = false;
        for (let ry = by0; ry <= by1; ry++) {
          let cnt = 0;
          for (let rx = bx0; rx <= bx1; rx++) if (hMask[ry * sw + rx]) cnt++;
          const span = cnt > bw * 0.45;
          if (span && !inH) { hRuns++; inH = true; } else if (!span) inH = false;
        }
        let vRuns = 0, inV = false;
        for (let rx = bx0; rx <= bx1; rx++) {
          let cnt = 0;
          for (let ry = by0; ry <= by1; ry++) if (vMask[ry * sw + rx]) cnt++;
          const span = cnt > bh * 0.45;
          if (span && !inV) { vRuns++; inV = true; } else if (!span) inV = false;
        }
        if ((hRuns >= 3 && vRuns >= 2) || (hRuns >= 2 && vRuns >= 3) || (hRuns >= 4 && bw > sw * 0.12)) {
          regions.push({ x0: bx0 / scale, y0: by0 / scale, x1: bx1 / scale, y1: by1 / scale, kind: "table" });
        }
      }
    }
  } catch (e) { console.warn("Table detection skipped:", e); }
  return regions;
}

function isBoxInRegions(bbox, regions) {
  if (!bbox || !regions || !regions.length) return false;
  const cx = (bbox.x0 + bbox.x1) * 0.5;
  const cy = (bbox.y0 + bbox.y1) * 0.5;
  for (const r of regions) {
    if (cx >= r.x0 - 4 && cx <= r.x1 + 4 && cy >= r.y0 - 4 && cy <= r.y1 + 4) return true;
  }
  return false;
}

const TABLE_DOC_KEYWORDS = [
  "DRAWING NO", "DWG NO", "DOC NO", "DOCUMENT NO", "PROJECT NO", "REVISION", "REV.",
  "APPROVED", "CHECKED", "ISSUED FOR", "AS-BUILT", "SHEET ", "SCALE", "MATERIAL BALANCE",
  "HEAT AND MATERIAL", "STREAM NO", "STREAM TABLE", "EQUIPMENT LIST", "HOLD LIST",
  "GENERAL NOTES", "UTILITY PID NUMBER", "THIS DOCUMENT IS THE PROPERTY", "CLIENT",
  "CONTRACTOR", "TITLE:", "DESIGN BASIS", "LEGEND", "PIPE CLASS"
];
const NON_EQ_PREFIX_RE = /(?:ASTM|ASME|API|ANSI|ISO|IEC|NFPA|NACE|DIN|BS|DOC|DWG|REV|REF|FIG|TABLE|SHEET|SPEC|CLASS|CODE|STD|PROJECT|JOB|ITEM|NOTE)\s*[-:.]?\s*$/;

function fixOcrDigits(s) {
  return s.toUpperCase().replace(/[OQD]/g, "0").replace(/[IL|!]/g, "1").replace(/S/g, "5").replace(/B/g, "8").replace(/Z/g, "2");
}

function pairBubbleWords(wordItems) {
  const valveSet = new Set(["ESDV","SDV","BDV","PSV","PRV","TSV","MOV","KV","PCV","LV","PV","FV","TV","RO"]);
  const ilSet = new Set(["ESD1","SD2","SD3","EDP1","USS"]);
  const instSet = new Set(["PT","PI","PG","PA","PIC","PDT","PDG","PDI","LT","LI","LG","LA","LIC","FT","FI","FIC","TT","TI","TG","TIC","AI","AE","GD","CC","ER"]);
  const clean = wordItems.filter(w => w.bbox && w.text).map(w => ({
    t: w.text.toUpperCase().replace(/[—–_]/g, "-").replace(/^[.,:;()\[\]]+|[.,:;()\[\]]+$/g, ""),
    x0: w.bbox.x0, y0: w.bbox.y0, x1: w.bbox.x1, y1: w.bbox.y1,
    w: Math.max(1, w.bbox.x1 - w.bbox.x0), h: Math.max(1, w.bbox.y1 - w.bbox.y0),
  }));
  const nums = [];
  for (const w of clean) {
    const c = fixOcrDigits(w.t);
    if (/^\d{3,4}[A-D]?$/.test(c)) nums.push({ ...w, num: c });
  }
  const used = new Set(), pairs = [];
  for (const f of clean) {
    if (!valveSet.has(f.t) && !ilSet.has(f.t) && !instSet.has(f.t)) continue;
    const fcx = (f.x0 + f.x1) * 0.5;
    let best = -1, bestD = 1e9;
    nums.forEach((n, idx) => {
      if (used.has(idx)) return;
      const ncx = (n.x0 + n.x1) * 0.5;
      const dy = n.y0 - f.y1;
      if (dy >= -0.4 * f.h && dy <= 1.7 * f.h && Math.abs(ncx - fcx) <= Math.max(f.w, n.w) * 0.95) {
        const d = Math.abs(ncx - fcx) + Math.abs(dy);
        if (d < bestD) { bestD = d; best = idx; }
      }
    });
    if (best < 0) continue;
    const n = nums[best];
    if (ilSet.has(f.t) && !/^\d{3}$/.test(n.num)) continue;
    if (!ilSet.has(f.t) && !/^\d{4}[A-D]?$/.test(n.num)) continue;
    used.add(best);
    pairs.push({
      func: f.t, num: n.num,
      kind: valveSet.has(f.t) ? "valve" : (ilSet.has(f.t) ? "il" : "inst"),
      bbox: { x0: Math.min(f.x0, n.x0), y0: f.y0, x1: Math.max(f.x1, n.x1), y1: n.y1 },
    });
  }
  return pairs;
}

function classifyOcrLines(lines, filename, tableRegions = []) {
  const eq = {}, sv = {}, il = {}, inst = {}, svc = {}, lineNums = [];
  const pressures = [], temps = [];
  const reEqSP = /\b(10[0-9]|11[0-9]|14[0-9]|20[0-9])\s*[-]\s*([A-Z])\s*[-]\s*(\d{3}[A-C]?(?:\/[A-C])*)\b/g;
  const reEqGen = /\b([CDFEKPRHTAVMX])\s*[-]\s*(\d{3,4}[A-C]?)\b/g;
  const reValve = /\b(ESDV|SDV|BDV|PSV|PRV|TSV|MOV|KV|PCV|LV|PV|FV|TV)\s*[-]?\s*(\d{3,4}[A-D]?)?\b/g;
  const reInst = /\b(PAHH|LAHH|LALL|TAHH|TALL|PDT|PDG|PDI|PIC|LIC|FIC|TIC|PT|PI|PG|PA|LT|LI|LG|LA|FT|FI|TT|TI|TG|AI|AE|GD|CC|ER)\s*[-]?\s*(\d{3,4}[A-D]?)?\b/g;
  const reIL = /\b(ESD1|ESD|SD2|SD3|EDP1|EDP|USS|HIPS|UCP|2OO3|CSO|CSC|TSO)\b/g;
  const reLine = /(\d{1,2})"?\s*[-]\s*(FA9|FS9|FC9|FT9|FB9|HC|AM|GM|ME|PR|FG|SL|SW|WS|DR|DA|DP|MD|G|L)[.\-](\d{3})[.\-](\d{4,5})(?:[-]([A-Z0-9]{3,5}))?/g;
  const reSvc = /\b(FA9|FA10|FS9|FS10|FC9|FT9|FB9|FB10)\b/g;
  const reP = /\b(\d{1,3}(?:\.\d)?)\s*(?:BARG|BARA|BAR)\b/g;
  const reT = /([+-]?\d{1,3})\s*(?:°C|DEGC)\b/g;

  // Exclude OCR items inside detected tables / title blocks
  const filteredItems = lines.filter(it => !isBoxInRegions(it.bbox, tableRegions));
  let corpus = "";

  for (const item of filteredItems) {
    const raw = (item.text || "").toUpperCase().replace(/[—–_]/g, "-");
    if (!raw || TABLE_DOC_KEYWORDS.some(kw => raw.includes(kw))) continue;
    // Repair common OCR digit confusions inside 3-digit equipment tags (e.g. IOI-D-lOl -> 101-D-101)
    const t = raw.replace(/\b([0-9IOL|]{3})\s*-\s*([A-Z])\s*-\s*([0-9IOL|]{3})([A-C](?:\/[A-C])*)?\b/g,
      (_, u, l, n, sfx) => `${fixOcrDigits(u)}-${l}-${fixOcrDigits(n)}${sfx || ""}`);
    corpus += t + "\n";

    let m;
    while ((m = reEqSP.exec(t)) !== null) {
      if (EQ_CODES[m[2]]) {
        const tag = `${m[1]}-${m[2]}-${m[3]}`;
        if (!eq[tag] || (!eq[tag].bbox && item.bbox)) eq[tag] = { tag, code: m[2], ...EQ_CODES[m[2]], bbox: item.bbox };
      }
    }
    while ((m = reEqGen.exec(t)) !== null) {
      const prefixCtx = t.slice(Math.max(0, m.index - 18), m.index);
      if (NON_EQ_PREFIX_RE.test(prefixCtx)) continue;
      const numDigits = m[2].replace(/[A-Z]+$/, "");
      if (numDigits.length === 4 && Number(numDigits) >= 1990 && Number(numDigits) <= 2039) continue;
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
      if (!sv[tag] || (!sv[tag].bbox && item.bbox)) sv[tag] = { tag, sym: m[1], ...SAFETY_VALVES[m[1]], bbox: item.bbox };
    }
    let mRo;
    const reRo = /\bRO\s*[-]?\s*(\d{3,4}[A-D]?)\b/g;
    while ((mRo = reRo.exec(t)) !== null) {
      const tag = `RO-${mRo[1]}`;
      if (!sv[tag] || (!sv[tag].bbox && item.bbox)) sv[tag] = { tag, sym: "RO", ...SAFETY_VALVES["RO"], bbox: item.bbox };
    }
    while ((m = reIL.exec(t)) !== null) {
      const k = m[1] === "ESD" ? "ESD1" : (m[1] === "EDP" ? "EDP1" : m[1]);
      if (INTERLOCKS[k] && (!il[k] || (!il[k].bbox && item.bbox))) il[k] = { tag: k, ...INTERLOCKS[k], bbox: item.bbox };
    }
    while ((m = reInst.exec(t)) !== null) {
      if (m[1].length === 2 && !m[2]) continue;
      const tag = m[2] ? `${m[1]}-${m[2]}` : m[1];
      if (INST_CODES[m[1]] && (!inst[tag] || (!inst[tag].bbox && item.bbox))) inst[tag] = { tag, sym: m[1], desc: INST_CODES[m[1]], bbox: item.bbox };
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

  // Vertical ISA bubble pairing on non-table word boxes
  for (const p of pairBubbleWords(filteredItems)) {
    const tag = `${p.func}-${p.num}`;
    if (p.kind === "valve" && SAFETY_VALVES[p.func]) sv[tag] = { tag, sym: p.func, ...SAFETY_VALVES[p.func], bbox: p.bbox };
    else if (p.kind === "il" && INTERLOCKS[p.func]) il[tag] = { tag, ...INTERLOCKS[p.func], bbox: p.bbox };
    else if (p.kind === "inst" && INST_CODES[p.func]) inst[tag] = { tag, sym: p.func, desc: INST_CODES[p.func], bbox: p.bbox };
  }
  // Drop bare type-only keys if a numbered instance of that type exists
  for (const store of [sv, il, inst]) {
    const numbered = new Set(Object.keys(store).filter(k => k.includes("-")).map(k => k.split("-")[0]));
    for (const k of Object.keys(store)) if (!k.includes("-") && numbered.has(k)) delete store[k];
  }

  return {
    equipment: Object.values(eq),
    safetyValves: Object.values(sv),
    interlocks: Object.values(il),
    instruments: Object.values(inst),
    services: Object.values(svc),
    lines: lineNums,
    pressures,
    temps,
    corpus,
    excludedTableCount: tableRegions.filter(r => r.kind === "table").length,
  };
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
  const hasSpEvidence =
    c.includes("6340S") || c.includes("SOUTH PARS") ||
    /\b(101|102|104|105)-[A-Z]-\d{3}\b/.test(c) ||
    (count("101-") + count("102-") + count("104-") + count("105-")) >= 2;
  let best = "CUSTOM", maxS = 7;
  if (hasSpEvidence) {
    for (const [k, v] of Object.entries(scores)) { if (v > maxS) { maxS = v; best = k; } }
  }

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
    what: fa ? "آب گلایکولی (Rich MEG شامل 84% آب و 15% MEG + H2S) در ۶ ردیف احیا تغلیظ شده، آب ترش به واحد ۱۰۹ می‌رود و MEG احیاشده پس از ذخیره در 102-T-101A/B با پمپ‌های 102-P-102A/B/C در فشار 200 bara به سکوهای دریایی تزریق می‌شود." : "Rich glycolated water (84% H2O, 15% MEG + H2S) is flashed and distilled in 6 parallel regeneration packages. Sour water routes to Unit 109 while Lean MEG is stored in N2-blanketed tanks 102-T-101A/B and injected at 200 bara via 102-P-102A/B/C to offshore platforms.",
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
    what: fa ? "گاز خشک بدون جیوه در کلدباکس آلومینیومی 105-E-101 (36.1 MW) تا -35°C سرد شده، از توربواکسپندر 105-X-101 (-66.5°C) عبور کرده و در دی‌متانایزر 105-C-101 (-87°C) گاز صادراتی از C2+ جدا می‌شود. سپس دی‌اتانایزر 105-C-102 برش اتان (واحد ۱۱۶) و NGL (واحد ۱۰۷) تولید می‌کند." : "Dry Hg-free gas is chilled to -35°C in 36.1 MW Brazed Aluminum Cold Box 105-E-101, expanded via Turbo-Expander 105-X-101 (-66.5°C) into Demethanizer 105-C-101 (-87°C overhead). Lean sales gas (93.3% CH4) is recompressed by 105-K-101 to Unit 106, while Deethanizer 105-C-102 splits Ethane (Unit 116) from C3+ NGL (Unit 107).",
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

  const isSour = c.includes("H2S") || c.includes("SOUR");
  const isCryo = ext.temps.some(t => t < 0) || c.includes("CRYO") || c.includes("FC9");
  const maxP = ext.pressures.length ? Math.max(...ext.pressures) : null;
  const eqNames = ext.equipment.map(e => `${e.tag} (${fa ? e.fa : e.en})`).join(", ");
  const noEqNote = !ext.equipment.length
    ? (fa ? " (توجه: OCR آفلاین تگ تجهیز خوانایی در خارج از جداول نیافت؛ برای نقشه‌های پیچیده یا اسکن‌شده، Live Vision LLM را در ستون کناری فعال کنید.)" : " (Note: Offline OCR did not detect readable equipment tags outside tables/title block; for dense or scanned P&IDs, enable Live Vision LLM in the sidebar.)")
    : "";
  return {
    refUnit: null,
    title: fa ? `تحلیل خودکار نقشه P&ID — ${filename}` : `Automated P&ID Recognition — ${filename}`,
    what: fa
      ? `در این نقشه ${ext.equipment.length ? `تجهیزات ${eqNames}` : "تجهیز شماره‌داری خوانده نشد"} همراه با ${ext.safetyValves.length} شیر ایمنی/کنترلی (${ext.safetyValves.map(v => v.tag).join(", ") || "—"})، ${ext.instruments.length} ابزاردقیق و ${ext.interlocks.length} لایه اینترلاک ایمنی (${ext.interlocks.map(i => i.tag).join(", ") || "—"}) تشخیص داده شد (با حذف خودکار ${ext.excludedTableCount || 0} جدول/کادر عنوان).${noEqNote}`
      : `Recognized ${ext.equipment.length ? `process equipment (${eqNames})` : "no numbered equipment tags"}, ${ext.safetyValves.length} safety/control valves (${ext.safetyValves.map(v => v.tag).join(", ") || "none"}), ${ext.instruments.length} ISA instruments, and ${ext.interlocks.length} SIS interlock layers (${ext.interlocks.map(i => i.tag).join(", ") || "none"}), automatically excluding ${ext.excludedTableCount || 0} detected table(s) & title block.${noEqNote}`,
    hazards: [
      ...(isSour ? [fa ? "وجود سیال ترش/سمی H2S: خطر مسمومیت کشنده و خوردگی اسیدی." : "Toxic H2S sour service detected: lethal exposure & sour corrosion hazard."] : []),
      ...(isCryo ? [fa ? "دمای زیر صفر / کرایوژنیک: خطر شکست ترد فلزات و تشکیل هیدرات." : "Cryogenic temperature detected: carbon-steel brittle fracture & hydrate plugging risk."] : []),
      ...(maxP && maxP >= 20 ? [fa ? `فشار کاری/طراحی بالا (${maxP} bar): خطر Overpressure و رهایش پرانرژی.` : `High pressure (${maxP} bar): overpressure & jet-release hazard.`] : []),
      fa ? "خطر Blocked Outlet، نوسان سطح/فشار و خطای اپراتوری در سوئیچینگ شیرها." : "Blocked outlet, level/pressure upset, and valve-lineup error hazards.",
    ],
    recs: [
      fa ? "بررسی کفایت PSVها، قفل‌های CSO و تست دوره‌ای شیرهای ESDV/SDV/BDV." : "Verify PSV relief sizing, Car Seal Open (CSO) locks, and periodic ESDV/SDV/BDV proof-testing.",
      fa ? "اجرای جدول کامل HAZOP (بخش 02) و طرح ایزولاسیون LOTO + بلیندینگ (بخش 04) پیش از تعمیرات." : "Review full IEC 61882 HAZOP (Step 02) and LOTO/Blinding plan (Step 04) prior to maintenance.",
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
<PlantModel>
  <PlantInformation Application="DEXPI-PHA-Web" ApplicationVersion="2.0" Discipline="PID" Is3D="no" SchemaVersion="4.1" OriginatingSystem="DEXPI-PHA-Web" Units="Metre" ProjectCode="UPLOAD" ModelName="Auto-Parsed P&amp;ID (${filename.replace(/[&<>"]/g, "")})" ProjectDescription="${narr.what.replace(/[&<>"]/g, "").slice(0, 260)}"/>
  ${eqXml}
  ${pipesXml.join("\n  ")}
  ${instXml}
</PlantModel>`;
}

async function renderUploadToCanvas(file) {
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  if (file.name.toLowerCase().endsWith(".pdf")) {
    if (!window.pdfjsLib) throw new Error("PDF.js still loading — retry in 2s or upload PNG/JPG.");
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
  const fs = Math.max(12, Math.round(canvas.width / 100));
  ctx.font = `bold ${fs}px Consolas, monospace`;

  const paint = (items, strokeColor, fillColor, prefix) => {
    items.forEach(it => {
      if (!it.bbox) return;
      const { x0, y0, x1, y1 } = it.bbox;
      const pad = 4;
      ctx.strokeStyle = strokeColor;
      ctx.lineWidth = lw;
      ctx.strokeRect(x0 - pad, y0 - pad, (x1 - x0) + pad * 2, (y1 - y0) + pad * 2);
      const lbl = `${prefix}:${it.tag}`;
      const tw = ctx.measureText(lbl).width + 8;
      const ly = Math.max(fs + 6, y0 - pad);
      ctx.fillStyle = fillColor;
      ctx.fillRect(x0 - pad, ly - fs - 4, tw, fs + 5);
      ctx.fillStyle = "#ffffff";
      ctx.fillText(lbl, x0 - pad + 4, ly - 3);
    });
  };
  // Strictly Black & Blue engineering annotation palette
  paint(ext.equipment, "#0052ff", "#0052ff", "EQ");
  paint(ext.safetyValves, "#0a0a0a", "#0a0a0a", "SAFE");
  paint(ext.interlocks, "#1e3a8a", "#1e3a8a", "SIS");
  paint(ext.instruments, "#3b82f6", "#2563eb", "INST");
  return canvas.toDataURL("image/jpeg", 0.88);
}

async function analyzeDrawingCanvas(canvas, filename) {
  const st = document.getElementById("uploadStatus");
  switchView("vision");
  document.getElementById("visionOutput").innerHTML = `<div class="card tint">Running OCR + Legend Symbol Recognition on <b>${filename}</b>...</div>`;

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

  const tableRegions = detectTableRegions(canvas);
  const ext = classifyOcrLines(ocrLines, filename, tableRegions);
  const lang = document.getElementById("langSelect").value;
  let narr = inferProcessNarrative(ext, filename, lang);
  let engine = "Browser OCR + Legend Knowledge Engine";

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
      opt.textContent = `Uploaded Drawing: ${filename}`;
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

  st.textContent = `Analysis complete — ${symbols.length} symbols recognized & DEXPI model ready.`;
  document.getElementById("visionOutput").innerHTML = `
    <div class="card blue-left">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
        <div>
          <strong style="font-size:16px; color:var(--black);">${narr.title}</strong>
          <div style="font-size:12px; color:var(--muted); margin-top:2px;">File: ${filename} (${canvas.width}×${canvas.height}) · Engine: ${engine} · Symbols: <b>${symbols.length}</b></div>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <button class="btn primary" onclick="switchView('hazop')">Open HAZOP</button>
          <button class="btn" onclick="switchView('moc')">MOC Analysis</button>
          <button class="btn dark" onclick="switchView('isolation')">LOTO Plan</button>
        </div>
      </div>
      <h4 style="margin:12px 0 4px; color:var(--blue); font-size:13px;">${lang==="fa" ? "چه فرایندی در این نقشه اتفاق می‌افتد؟" : "Process Overview — What Is Happening?"}</h4>
      <p style="margin:0; font-size:13.5px;">${narr.what}</p>
    </div>

    <div class="grid-2" style="margin-bottom:14px;">
      <div>
        <h4 style="margin:0 0 8px; color:var(--black);">${lang==="fa" ? "خطرات فرایندی و ایمنی (Hazards)" : "Identified Process Safety Hazards"}</h4>
        ${narr.hazards.map(h => `<div class="callout-hazard">${h}</div>`).join("")}
      </div>
      <div>
        <h4 style="margin:0 0 8px; color:var(--blue-ink);">${lang==="fa" ? "پیشنهادهای ایمنی و مهندسی (Recommendations)" : "Engineering & Safety Recommendations"}</h4>
        ${narr.recs.map(r => `<div class="callout-rec">${r}</div>`).join("")}
      </div>
    </div>

    <div class="card">
      <strong style="display:block; margin-bottom:8px;">Annotated P&amp;ID Sheet (Cobalt Blue: EQ · Jet Black: Safety Valve SAFE · Navy: SIS · Blue: Instrument INST)</strong>
      <img class="annotated-img" src="${annotatedUrl}" onclick="window.open(this.src)" />
    </div>

    <div class="card">
      <strong>Recognized Process &amp; Safety Symbols (${symbols.length})</strong>
      <div class="table-wrap"><table>
        <thead><tr><th>Tag / Symbol</th><th>Category</th><th>Legend Meaning</th><th>Process Safety Role</th></tr></thead>
        <tbody>${symbols.map(s => `<tr><td><span class="code-tag blue">${s.tag}</span></td><td><b>${s.cat}</b></td><td>${s.meaning}</td><td>${s.role}</td></tr>`).join("") || `<tr><td colspan="4">No text tags detected via browser OCR — enable Live Vision LLM in sidebar for low-resolution or hand-drawn diagrams.</td></tr>`}</tbody>
      </table></div>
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
  x.strokeStyle = "#0a0a0a"; x.lineWidth = 3;
  x.strokeRect(520, 220, 260, 400);
  x.beginPath(); x.moveTo(80, 380); x.lineTo(520, 380); x.stroke();
  x.beginPath(); x.moveTo(650, 220); x.lineTo(650, 100); x.lineTo(1220, 100); x.stroke();
  x.beginPath(); x.moveTo(780, 520); x.lineTo(1250, 520); x.stroke();
  [[420, 290], [920, 260], [980, 440]].forEach(([bx, by]) => { x.beginPath(); x.arc(bx, by, 32, 0, Math.PI*2); x.stroke(); });
  x.fillStyle = "#0a0a0a"; x.font = "bold 26px Arial";
  x.fillText("UNIT 101 FEED GAS K.O. DRUM 101-D-101 (66.3 BARA / 82 BARG SOUR H2S)", 180, 52);
  x.font = "bold 24px Consolas, monospace";
  x.fillText("24\"-G.101.10001-F23S-C", 100, 355);
  x.fillText("ESDV-0005    ESD1    TSO", 110, 430);
  x.fillText("SDV-0007    SD2", 290, 480);
  x.fillText("PSV-0006    82 BARG    CSO", 670, 145);
  x.fillText("BDV-0011    EDP1    RO    FA9", 940, 195);
  x.fillText("PT-0012", 375, 298);
  x.fillText("LT-0007", 875, 268);
  x.fillText("LV-0006", 935, 448);
  x.fillText("SDV-0010    SD3    LALL    DR", 830, 565);
  await analyzeDrawingCanvas(c, "Sample_Unit_101_Feed_Gas_KO_Drum_PID.png");
}

// =============================================================================
// 02. HAZOP ENGINE (IEC 61882)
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
    engine: "DEXPI Graph Reasoning Engine",
    rows,
  };
}

function runHazop() {
  const lang = document.getElementById("langSelect").value;
  const selNode = document.getElementById("hazopNodeSelect").value;
  const allNodes = getHazopNodes(CURRENT_PLANT);
  const targets = selNode === "__ALL__" ? allNodes : allNodes.filter(n => n.name === selNode);

  const results = targets.map(node => generateOfflineHazopNode(CURRENT_PLANT, node, lang));
  LAST_HAZOP_RESULTS = results;
  const totalRows = results.reduce((a, r) => a + r.rows.length, 0);
  document.getElementById("hazopStatus").textContent = `${results.length} Nodes · ${totalRows} HAZOP Rows`;

  document.getElementById("hazopOutput").innerHTML = results.map(nr => `
    <div class="card tint blue-left" style="margin-bottom:8px;">
      <strong>${nr.node}</strong>
      <div style="font-size:12.5px; color:var(--muted);">${nr.node_summary}</div>
    </div>
    <div class="table-wrap" style="margin-bottom:20px;"><table>
      <thead><tr><th>ID</th><th>Guideword</th><th>Deviation</th><th>Causes</th><th>Consequences</th><th>Existing Safeguards (DEXPI)</th><th>Risk</th><th>Recommendations</th></tr></thead>
      <tbody>
        ${nr.rows.map(r => `
          <tr>
            <td><span class="code-tag">${r.id}</span></td>
            <td><b>${r.guideword}</b></td>
            <td>${r.deviation}</td>
            <td><ul>${r.causes.map(x => `<li>${x}</li>`).join("")}</ul></td>
            <td><ul>${r.consequences.map(x => `<li>${x}</li>`).join("")}</ul></td>
            <td>${r.safeguards.map(s => `<span class="code-tag blue">${s}</span>`).join(" ")}</td>
            <td style="text-align:center;"><span class="badge badge-${r.risk_band}">${r.risk_band} ${r.severity}×${r.likelihood}</span></td>
            <td><ul>${r.recommendations.map(x => `<li>${x}</li>`).join("")}</ul></td>
          </tr>
        `).join("")}
      </tbody>
    </table></div>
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
// 03. MOC IMPACT ANALYZER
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
    <div class="card black-left">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div><strong>MOC Impact Report — <span class="code-tag blue">${tag}</span></strong> (${ctype})</div>
        <div style="display:flex; gap:8px; align-items:center;">
          <span class="badge badge-${maxSev}">OVERALL RISK: ${maxSev}</span>
          <button class="btn" style="padding:4px 10px; font-size:11.5px;" onclick="switchView('graph')">Highlight on Graph →</button>
        </div>
      </div>
      <div style="font-size:12px; color:var(--muted); margin-top:8px;">
        Upstream: ${usTags.map(x=>`<span class="code-tag">${x}</span>`).join(" ") || "—"}<br/>
        Downstream: ${dsTags.map(x=>`<span class="code-tag blue">${x}</span>`).join(" ") || "—"}
      </div>
    </div>
    <div class="table-wrap"><table>
      <thead><tr><th>Discipline</th><th>Severity</th><th>DEXPI Graph Safety Finding</th><th>Affected Tags</th></tr></thead>
      <tbody>${findings.map(f => `<tr><td><b>${f.disc}</b></td><td><span class="badge badge-${f.sev}">${f.sev}</span></td><td>${f.text}</td><td>${f.tags.map(x=>`<span class="code-tag">${x}</span>`).join(" ")}</td></tr>`).join("")}</tbody>
    </table></div>
    <div class="card tint blue-left" style="margin-top:14px;">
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
// 04. LOTO & POSITIVE ISOLATION PLAN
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
    <div class="card blue-left">
      <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div>
          <strong>LOTO &amp; Blinding Plan — <span class="code-tag blue">${t.tag}</span></strong> (${t.Service || ""})
          <div style="font-size:12.5px; color:var(--blue); margin-top:3px;">Standard: <b>${reqDBB && reqBlind ? "Double Block & Bleed (DBB) + Positive Blinding (SP/BL)" : "Single Block + Positive Blinding & LOTO"}</b></div>
        </div>
        <button class="btn" style="padding:4px 10px; font-size:11.5px;" onclick="switchView('graph')">View Cut-Set on Graph →</button>
      </div>
    </div>
    ${warnings.map(w => `<div class="callout-hazard">${w}</div>`).join("")}
    <div class="table-wrap"><table>
      <thead><tr><th>LOTO Tag</th><th>Line Number</th><th>Direction / Service</th><th>Connected To</th><th>Boundary Valves</th><th>Isolation Method</th></tr></thead>
      <tbody>${bps.map(b => `<tr><td><span class="code-tag">${b.loto}</span></td><td><span class="code-tag blue">${b.line}</span></td><td>${b.dir}</td><td><span class="code-tag">${b.peer}</span></td><td>${b.valves.map(v=>`<span class="code-tag">${v}</span>`).join(" ")}</td><td>${b.method}</td></tr>`).join("")}</tbody>
    </table></div>
    <div class="card tint" style="margin-top:14px;">
      <strong>Step-by-Step Isolation Sequence:</strong>
      <ul>${steps.map(s => `<li>${s}</li>`).join("")}</ul>
    </div>
  `;
}

// =============================================================================
// 05. ARCHITECTURAL BLACK / WHITE / BLUE SVG BLUEPRINT GRAPH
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

  const colW = 248, rowH = 88;
  const width = Math.max(1260, groups.length * colW + 80);
  const maxRows = Math.max(...groups.map(g => gmap[g].length), 3);
  const height = Math.max(350, maxRows * rowH + 84);
  svg.setAttribute("width", width);
  svg.setAttribute("height", height);

  const pos = {};
  groups.forEach((g, gi) => gmap[g].forEach((n, ni) => { pos[n.id] = { x: 40 + gi * colW, y: 54 + ni * rowH }; }));

  let html = `<defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#0a0a0a"/></marker>
    <marker id="arrowBlue" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#0052ff"/></marker>
  </defs>`;

  groups.forEach((g, gi) => {
    const x = 40 + gi * colW;
    html += `<rect x="${x-12}" y="12" width="${colW-20}" height="${height-24}" rx="6" fill="rgba(248,250,252,0.75)" stroke="#cbd5e1" stroke-width="1"/>`;
    html += `<text x="${x+(colW-44)/2}" y="31" text-anchor="middle" fill="#0052ff" font-size="10.5" font-weight="700" font-family="Consolas,monospace">${g.slice(0,30)}</text>`;
  });

  edges.forEach(e => {
    const a = pos[e.from_id], b = pos[e.to_id];
    if (!a || !b) return;
    const x1 = a.x + 178, y1 = a.y + 28, x2 = b.x, y2 = b.y + 28;
    const isHi = HIGHLIGHT_LINES.has(e.line_number);
    const isRel = e.service_type === "RELIEF_TO_FLARE" || e.service_type === "DRAIN";
    const stroke = isHi ? "#0052ff" : "#0a0a0a";
    const mx = (x1 + x2) / 2, my = (y1 + y2) / 2 - (Math.abs(y1 - y2) < 10 ? 13 : 0);
    html += `<path d="M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}" fill="none" stroke="${stroke}" stroke-width="${isHi?3:1.5}" stroke-dasharray="${isRel?"5,4":"none"}" marker-end="${isHi?"url(#arrowBlue)":"url(#arrow)"}"/>`;
    if (e.components.length) {
      const lbl = e.components.map(c => c.tag.replace(/^\d+-/, "")).slice(0, 2).join(", ");
      const pillW = Math.min(120, Math.max(76, lbl.length * 6.2 + 12));
      html += `<rect x="${mx - pillW/2}" y="${my-10}" width="${pillW}" height="17" rx="3" fill="${isHi?"#0052ff":"#ffffff"}" stroke="${stroke}" stroke-width="1"/>`;
      html += `<text x="${mx}" y="${my+2}" text-anchor="middle" fill="${isHi?"#ffffff":"#0a0a0a"}" font-size="9.5" font-weight="600" font-family="Consolas">${lbl.slice(0,20)}</text>`;
    }
  });

  nodes.forEach(n => {
    const p = pos[n.id];
    const isHi = HIGHLIGHT_EQ.has(n.id);
    const isFl = n.ProcessNode === "Safety Relief & Flare";
    const isSour = String(n.ToxicOrSour).toLowerCase() === "true";
    const isCryo = String(n.Cryogenic).toLowerCase() === "true";

    let fill = "#ffffff", border = "#0a0a0a", titleCol = "#0a0a0a", subCol = "#52525b", metaCol = "#0052ff", dash = "none";
    if (isHi) { fill = "#0052ff"; border = "#0052ff"; titleCol = "#ffffff"; subCol = "#dbeafe"; metaCol = "#ffffff"; }
    else if (isFl) { fill = "#ffffff"; border = "#0a0a0a"; dash = "4,3"; }
    else if (isSour) { fill = "#0a0a0a"; border = "#0a0a0a"; titleCol = "#ffffff"; subCol = "#a1a1aa"; metaCol = "#60a5fa"; }
    else if (isCryo) { fill = "#eff6ff"; border = "#0052ff"; titleCol = "#003cc7"; subCol = "#1e3a8a"; metaCol = "#0052ff"; }

    html += `<g style="cursor:pointer" onclick="inspectEq('${n.id}')">
      <rect x="${p.x}" y="${p.y}" width="178" height="58" rx="6" fill="${fill}" stroke="${border}" stroke-width="${isHi?2.5:1.6}" stroke-dasharray="${dash}"/>
      <text x="${p.x+89}" y="${p.y+19}" text-anchor="middle" fill="${titleCol}" font-size="11.5" font-weight="700" font-family="Consolas">${n.tag}</text>
      <text x="${p.x+89}" y="${p.y+35}" text-anchor="middle" fill="${subCol}" font-size="9.5">${String(n.Service||"").slice(0,28)}</text>
      <text x="${p.x+89}" y="${p.y+49}" text-anchor="middle" fill="${metaCol}" font-size="9.5" font-weight="600">${n.OperatingPressureBara!=null?n.OperatingPressureBara+" bara":""} ${n.OperatingTempC!=null?n.OperatingTempC+"°C":""}</text>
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
    <strong><span class="code-tag blue">${n.tag}</span> ${n.Service || ""}</strong>
    <span>DEXPI Class: <b>${n.class}</b></span>
    <span>Operating / Design P: <b>${n.OperatingPressureBara ?? "—"} bara / ${n.DesignPressureBarg ?? "—"} barg</b></span>
    <span>Operating T: <b>${n.OperatingTempC ?? "—"} °C</b></span>
    <span>Fluid: <b>${n.Fluid || "—"}</b></span>
    <button class="btn primary" style="padding:4px 10px; font-size:11.5px;" onclick="switchView('isolation'); runIsolation();">Isolate (LOTO)</button>
  `;
}

// =============================================================================
// NAVIGATION & MODEL LOADING
// =============================================================================
function switchView(name) {
  document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
  document.querySelectorAll(".nav-item").forEach(b => b.classList.remove("active"));
  document.getElementById("view-" + name).classList.add("active");
  const nav = document.getElementById("nav-" + name);
  if (nav) nav.classList.add("active");
}

function selectModel(modelId, switchToHazop) {
  CURRENT_MODEL = modelId;
  CURRENT_PLANT = MODELS[modelId];
  HIGHLIGHT_EQ.clear();
  HIGHLIGHT_LINES.clear();

  const m = CURRENT_PLANT.metadata;
  document.getElementById("unitKicker").textContent = `UNIT ${m.UnitNumber || "CUSTOM"} · DEXPI 1.3 PROTEUS XML 4.1`;
  document.getElementById("unitTitle").textContent = m.UnitName || modelId;
  document.getElementById("unitDesc").textContent = m.UnitDescription || "";
  document.getElementById("xmlViewer").textContent = CURRENT_PLANT.rawXml;

  const nodes = getHazopNodes(CURRENT_PLANT);
  document.getElementById("statsRow").innerHTML = `
    <div class="kpi-mini"><div class="k-lbl">Equipment</div><div class="k-val">${Object.keys(CURRENT_PLANT.equipment).length}</div></div>
    <div class="kpi-mini"><div class="k-lbl">Lines</div><div class="k-val">${Object.keys(CURRENT_PLANT.piping).length}</div></div>
    <div class="kpi-mini"><div class="k-lbl">Safety Valves</div><div class="k-val blue">${Object.keys(CURRENT_PLANT.components).length}</div></div>
    <div class="kpi-mini"><div class="k-lbl">HAZOP Nodes</div><div class="k-val blue">${nodes.length}</div></div>
  `;

  document.getElementById("hazopNodeSelect").innerHTML =
    `<option value="__ALL__">All Unit Nodes (${nodes.length} Nodes)</option>` +
    nodes.map(n => `<option value="${n.name}">${n.name} (${n.equipment.length} eq)</option>`).join("");

  const eqOpts = Object.values(CURRENT_PLANT.equipment)
    .filter(e => e.ProcessNode !== "Safety Relief & Flare")
    .map(e => `<option value="${e.id}">${e.tag} — ${e.Service || e.class}</option>`).join("");
  document.getElementById("mocEqSelect").innerHTML = eqOpts;
  document.getElementById("isoEqSelect").innerHTML = eqOpts;

  document.getElementById("instTableWrap").innerHTML = `<div class="table-wrap"><table><thead><tr><th>Tag</th><th>Variable</th><th>Function</th><th>Alarms / SIS</th><th>Description</th></tr></thead><tbody>` +
    Object.values(CURRENT_PLANT.instrumentation).map(i => `<tr><td><span class="code-tag blue">${i.tag}</span></td><td>${i.Variable||""}</td><td>${i.Function||""}</td><td>${i.Alarms||""} ${i.SafetyLevel?`<span class="badge badge-HIGH">${i.SafetyLevel}</span>`:""}</td><td>${i.Description||""}</td></tr>`).join("") +
    `</tbody></table></div>`;

  renderGraph();
  fillPresetMoc();
  runHazop();
  if (switchToHazop) switchView("hazop");
}

function downloadCurrentDexpiXml() {
  const blob = new Blob([CURRENT_PLANT.rawXml], { type: "application/xml;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${CURRENT_MODEL}.xml`;
  a.click();
}

document.getElementById("langSelect").addEventListener("change", (e) => {
  const fa = e.target.value === "fa";
  document.documentElement.dir = fa ? "rtl" : "ltr";
  document.getElementById("heroTitle").textContent = fa
    ? "آپلود عکس نقشه (PNG/JPG) یا فایل PDF نقشه P&ID / PFD"
    : "Upload P&ID / PFD Drawing (PNG, JPG, or PDF)";
  runHazop();
});

const dz = document.getElementById("dropZone");
dz.addEventListener("dragover", e => { e.preventDefault(); dz.classList.add("dragover"); });
dz.addEventListener("dragleave", () => dz.classList.remove("dragover"));
dz.addEventListener("drop", e => { e.preventDefault(); dz.classList.remove("dragover"); if (e.dataTransfer.files[0]) handleDrawingFile(e.dataTransfer.files[0]); });
document.getElementById("drawingUpload").addEventListener("change", e => { if (e.target.files[0]) handleDrawingFile(e.target.files[0]); });
document.getElementById("railDrawingUpload").addEventListener("change", e => { if (e.target.files[0]) handleDrawingFile(e.target.files[0]); });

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
    print(f"Built Black/White/Blue GitHub Pages website: {p} ({p.stat().st_size:,} bytes)")
