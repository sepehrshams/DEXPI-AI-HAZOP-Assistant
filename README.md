# DEXPI-AI-PHA: AI-Assisted P&ID Recognition, HAZOP, MOC & Isolation Plans 🧠🏭🛡️
### Open-Source Process Hazard Analysis (PHA) Engine Powered by DEXPI 1.3 / Proteus XML 4.1 & Multimodal LLMs

[![Live Demo](https://img.shields.io/badge/Live%20Web%20App-GitHub%20Pages-0284c7?style=for-the-badge&logo=github)](https://sepehrshams.github.io/DEXPI-AI-HAZOP-Assistant/)
[![DEXPI](https://img.shields.io/badge/Standard-DEXPI%201.3%20%7C%20Proteus%204.1-blue.svg)](https://dexpi.org)
[![HAZOP](https://img.shields.io/badge/HAZOP-IEC%2061882-red.svg)]()
[![ISA-5.1](https://img.shields.io/badge/Symbols-ISA--5.1%20%7C%20ISO--10628-green.svg)]()
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)

---

## 🌐 Live Interactive Website (Zero Installation)
👉 **Try it directly in your browser (GitHub Pages):**  
**[https://sepehrshams.github.io/DEXPI-AI-HAZOP-Assistant/](https://sepehrshams.github.io/DEXPI-AI-HAZOP-Assistant/)**

Upload any **P&ID / PFD image (`PNG`, `JPG`)**, **PDF drawing**, or **DEXPI `.xml` file** — or explore the 4 pre-loaded industrial gas-processing DEXPI models (South Pars Phases 9 & 10: Units 101, 102, 104, and 105) directly in your browser with zero setup!

---

## 📌 Executive Summary
Modern process safety workflows — **HAZOP (IEC 61882)**, **Management of Change (MOC)**, and **Maintenance Energy Isolation Plans (LOTO & Blinding)** — require deep, machine-readable understanding of Piping & Instrumentation Diagrams (P&IDs).

**DEXPI-AI-PHA** bridges raw engineering P&IDs and Large Language Models using the open **DEXPI 1.3 / Proteus XML 4.1** standard:

```mermaid
flowchart LR
    PID["P&ID Image (PNG/JPG) or PDF"] --> VIS["Symbol & Tag Recognition<br/>(OpenCV + OCR + Legend 6340S / Vision LLM)"]
    VIS --> ANN["Annotated Drawing +<br/>Process Explanation, Hazards & Recommendations"]
    VIS --> DEXPI["Auto-Synthesized<br/>DEXPI 1.3 / Proteus XML 4.1"]
    XML["External DEXPI .xml Upload"] --> DEXPI
    DEXPI --> KG["Typed Process & Safety Knowledge Graph<br/>(Equipment, Lines, PSV/ESDV/SDV/BDV/KV, SIS)"]
    KG --> HAZOP["1. AI-Assisted HAZOP (IEC 61882)<br/>Excel CSV + Print PDF"]
    KG --> MOC["2. Management of Change (MOC)<br/>Upstream/Downstream Impact Analysis"]
    KG --> LOTO["3. Maintenance Isolation Plan<br/>LOTO, DBB & Positive Blinding (SP/BL)"]
```

---

## ✨ Core Features

1. **📷 P&ID Image & PDF Symbol Recognition + Process Understanding**
   - Upload any P&ID / PFD image or PDF drawing.
   - Automatically recognizes process & safety symbols (`ESDV`, `SDV`, `BDV`, `PSV`, `PRV`, `TSV`, `KV` Orbit Valves, `MOV`, `RO`, `PT/LT/TT/FT/PDT/AI/GD`, `ESD1/SD2/SD3/EDP1/USS/2oo3`, fluid/flare/drain codes `FA9/FS9/FC9/DR/DA/DP/MD`) and renders a **color-coded Annotated P&ID**.
   - Explains **what process is happening**, identifies **key process safety hazards** (H₂S sour gas, Gas Blowby, Cryogenic brittle fracture, Mercury LME on aluminum Cold Boxes, Vacuum collapse), provides **engineering recommendations**, and synthesizes a downloadable **DEXPI Proteus XML** model.
2. **🛡️ AI-Assisted HAZOP Worksheet (IEC 61882)**
   - Automatic HAZOP node partitioning directly from the DEXPI graph.
   - Generates systematic guideword deviations (`No/Less Flow`, `More Flow`, `Reverse Flow`, `High/Low Pressure`, `High/Low Temperature`, `High/Low Level`, `Composition / Contamination`) with **existing safeguards auto-extracted from the DEXPI XML** (preventing hallucinated safeguards!).
   - Risk Matrix (`Severity × Likelihood`) + **1-Click Export to Excel (`.csv`)** & **Print/PDF Safety Report**.
3. **🔄 Management of Change (MOC) Impact Analyzer**
   - Traverses the DEXPI graph upstream & downstream to pinpoint every impacted vessel, piping class, PSV relief margin, material/MDMT limit, and SIS/ESD interlock (`Cause & Effect Matrix`).
4. **🔒 Maintenance Isolation Plan (LOTO & Positive Blinding)**
   - Computes the exact boundary isolation cut-set around any target equipment item.
   - Enforces **Double Block & Bleed (DBB) + Positive Isolation (`Spade / Spectacle Blind`)** for high-pressure, sour/H₂S, cryogenic, or confined-space entry scopes, plus `BDV`/Flare depressurization, Closed Drain, N₂ Purge, and Gas Test (`LEL/H2S/O2`) checklists.
5. **🔌 Dual-Mode AI Inference (Offline Free + Optional Live Vision/LLM)**
   - Works **100% free out-of-the-box** with zero API key required (Browser Tesseract.js + DEXPI Graph Reasoning / Python OpenCV + WinRT OCR + NetworkX).
   - Supports **Live Multimodal LLMs** (OpenAI `gpt-4o`, OpenRouter, Gemini OpenAI-compat, or local Ollama `qwen2.5vl` / `llava`) directly from the UI settings drawer.

---

## 🏭 Pre-Loaded Industrial DEXPI Reference Models (South Pars Phases 9 & 10)

| Unit | Process | Operating Envelope | Key Safety Highlights Modeled in DEXPI |
| :-: | :--- | :--- | :--- |
| **101** | Acid Gas Removal (MDEA Sweetening) | 66.3 bara, Design 82 barg, Sour H₂S | `ESDV-0005` (Fire Zone), `PSV-0006` (82 barg), `BDV-0011` (`EDP1`), `101-SDV-0030` (`LALL` Gas Blowby protection) |
| **102** | MEG Regeneration & HP Injection | 1.5 → 200 bara, 6 Regen Trains | Fixed-roof `102-T-101A/B` (`-5/+25 mbar` `PRV` + `GH`), `200 bara` injection `PAHH` & `250 barg` PSVs |
| **104** | Gas Dehydration & Mercury Guard | 64 bara, 22°C → 280°C Regen | Cyclic Mol Sieve `KV` Orbit Valves, Fired Furnace `104-H-101`, Mercury Guard `104-R-102` (protects Unit 105 Al Cold Box) |
| **105** | Cryogenic Ethane & NGL Recovery | 61.5 → 30 bara, down to `-87°C` | 36.1 MW Brazed Al Cold Box `105-E-101` (`GD-5406` perlite gas detector), Turbo-Expander `105-X-101` + `2oo3` JT bypass |

---

## 🚀 Quick Start

### Option 1 — Standalone Web App (Zero Installation / GitHub Pages)
Open [`index.html`](index.html) directly in any browser, or visit the live site:  
`https://sepehrshams.github.io/DEXPI-AI-HAZOP-Assistant/`

### Option 2 — Full Python FastAPI + OpenCV + NetworkX Backend
```bash
git clone https://github.com/sepehrshams/DEXPI-AI-HAZOP-Assistant.git
cd DEXPI-AI-HAZOP-Assistant
pip install -r requirements.txt
python app.py
# Open http://127.0.0.1:8050
```
On Windows, you can simply double-click **`run_web.bat`**.

### Option 3 — CLI Batch Export (All 4 Units → DEXPI XML + HAZOP CSV + MOC/LOTO JSON)
```bash
python cli.py --unit all --lang en
# Or Persian explanations with English engineering tags:
python cli.py --unit all --lang fa
```

---

## ✅ Validation & Engineering Disclaimer

- **Official Proteus XML 4.1 XSD Validation:** All 4 built-in plant models (`data/dexpi/unit_*.xml`) pass strict validation against the official `ProteusPIDSchema 4.1.xsd` with **0 errors**.
- **Real P&ID Benchmark & Operating Manual Cross-Check:** Quantitative accuracy metrics, Unit 102 Operating Manual comparison, and a Reviewer Sign-Off Checklist are documented in [`VALIDATION_REPORT.md`](VALIDATION_REPORT.md).
- **Disclaimer:** This project is an open-source research and decision-support prototype. Automated HAZOP, MOC, and LOTO Isolation outputs must **not** replace a formal multidisciplinary PHA workshop, qualified Process Safety Engineer review, or approved Permit-to-Work (PTW) procedures.

---

## 📄 License
Released under the **MIT License** — free for academic, research, and industrial process safety engineering use.
