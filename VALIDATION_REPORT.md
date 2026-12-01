# Verification & Engineering Review Report — DEXPI-AI-PHA

**Project:** DEXPI-AI-HAZOP-Assistant (P&ID Symbol Recognition, HAZOP, MOC & LOTO Isolation)  
**Reference Plant:** South Pars Phases 9 & 10 (Project 6340S — Units 101, 102, 104, 105)  
**Validation Scope:** Real P&ID OCR Accuracy Benchmark, Operating Manual Cross-Check (Unit 102), Official Proteus XML 4.1 XSD Validation, and Engineering Review Sign-Off Checklist.

> **Engineering Notice:** This software is a research and decision-support prototype. Its automated HAZOP, MOC, and LOTO outputs must **never** replace a formal multidisciplinary PHA workshop, licensed Process Safety Engineer review, or approved Permit-to-Work (PTW) procedures.

---

## 1. Real P&ID Symbol Recognition Accuracy Benchmark

The offline computer-vision + tiled WinRT OCR pipeline (`pid_vision_analyzer.py`) was evaluated on **4 real South Pars Phases 9 & 10 A0 vector-stroked CAD P&ID sheets** (no filename hints, blank filename `"sheet.pdf"` passed to the analyzer). Ground truth was manually transcribed directly from high-resolution renders of each sheet.

| Drawing Sheet | Equipment (Exact Tag) | Safety/Control Valves (Exact Tag) | SIS Interlocks (Exact Tag) | False Positives |
|---|---:|---:|---:|---:|
| `PID-6340S-101-0030-0101` (Feed Gas K.O. Drum `101-D-101`) | 0 / 4 | 2 / 7 | 0 / 5 | 0 |
| `PID-6340S-101-0030-0103` (Amine Absorber `101-C-101`) | 5 / 8 | 1 / 7 | 0 / 4 | 0 |
| `PID-6340S-105-0030-0101` (Cold Box `105-E-101`) | 3 / 11 | 1 / 15 | 0 / 4 | 0 |
| `PID-6340S-105-0030-0102` (Feed Flash K.O. Drum `105-D-101`) | 1 / 4 | 1 / 5 | 0 / 3 | 0 |
| **Total (After Bubble-Pairing + Digit Repair)** | **9 / 27 (33%)** | **5 / 34 (15%)** | **0 / 16 (0%)** | **0 (100% Precision)** |
| *Baseline (Before Bubble-Pairing Improvement)* | *2 / 27 (7%)* | *2 / 34 (6%)* | *0 / 16 (0%)* | *0* |

### Key Technical Findings
- **Zero False Positives (100% Precision):** Every numbered equipment and valve tag reported by the offline engine existed verbatim on the real drawing.
- **Root Cause of Missed Tags in Offline Mode:** South Pars A0 drawings use ultra-thin vector-stroked CAD fonts where small 4-digit numbers stacked inside ISA bubbles (`PSV / 0006`, `SDV / 0007`) and inverted shutdown triangles (`SD2 / 101`, `ESD1 / 102`) fragment during raster OCR.
- **Improvement Achieved:** Adding ISA bubble vertical pairing (`_pair_bubble_tags`) and OCR digit repair (`O→0`, `I/L→1`) increased exact equipment recall from **7% → 33%** and exact numbered valve recall from **6% → 15%**, while type-level symbol detection (`ESDV`, `SDV`, `BDV`, `PSV`, `RO`, `CSC/CSO/TSO`) succeeds on additional bubbles.
- **Practical Recommendation:** Use offline OCR for rapid screening and clean/modern P&IDs; for production-grade extraction on dense legacy A0 CAD sheets, enable **Live Multimodal Vision LLM** (`GPT-4o` / `Qwen2.5-VL`) or import native **DEXPI Proteus XML** exported directly from the authoring CAD tool (SmartPlant P&ID / AVEVA Diagrams / AutoCAD Plant 3D).

---

## 2. Cross-Check Against Real Operating Manual (Unit 102 — MEG Regeneration & Injection)

Automated DEXPI model, HAZOP (`outputs/HAZOP_Unit_102.csv`), MOC, and LOTO Isolation outputs were compared directly against the project Operating Manual (`DB-6340S-102-P312-5000 Rev.3`, 90 pages, Sections 2, 3.1 Alarms, 3.2 Trips, and 7 Shutdown).

| Engineering Dimension | Project Operating Manual (`DB-6340S-102-P312-5000`) | DEXPI-AI-PHA Model & Outputs | Assessment |
|---|---|---|---|
| **Main Equipment Coverage** | 35 equipment tag roots across Rich MEG, 6 vendor Regeneration packages, and Lean MEG storage/injection | Simplified process backbone covering key equipment (`102-C-101`, `102-A-101`, `102-D-103`, `102-D-106A/B`, `102-T-101A/B`, `102-T-102A/B`, `102-P-102A/B/C`, `102-P-103A/B`, `102-P-105A/B`, `102-P-107`) | **Representative backbone** (simplified; auxiliary filters/sumps/individual vendor package internals omitted) |
| **HP MEG Injection Pressure** | Normal discharge `213.9 barg` (`102-P-102A/B/C`); `PAHH 0124/0125` trip at `227 barg`; `PALL 0122/0123` at `195 barg` | Modeled at `200 bara` operating / `250 barg` design; MOC preset tests `240 bara` and flags overpressure risk | **Consistent order of magnitude**; exact trip setpoints (`227 barg` / `195 barg`) should be added for detailed LOPA |
| **Shutdown Hierarchy** | `ESD1` (`ESD 102` fire zone, `ESD 111` low IA) + `SD3` (`SD3 103..126` unit-level interlocks per Cause & Effect `DW-6430S-102-1525-0001`) | Captures `ESD1` & `SD3` structure and generates 23 IEC 61882 HAZOP rows across 3 nodes | **Structurally aligned**; full Cause & Effect matrix (`FALL 0113/0133`, `LALL 0108/0132`, `LAHH 0131/0136`, `LDAHH 5005`) is more granular than the simplified model |
| **Maintenance Isolation & Purge** | Controlled normal shutdown, isolation, drain, and inerting before maintenance | Generates `Single Block / DBB + Positive Blinding & LOTO`, flare blowdown, closed drain (`DR/DA/DP/MD`), `N2` purge, and `LEL=0% / Toxic=0 ppm / O2=20.9%` gas test criteria | **Aligned with industry best practice**; exact valve tag list must always be verified against the latest As-Built P&ID |

---

## 3. Official DEXPI / Proteus XML 4.1 Schema Validation

All four generated PlantModel XML files in `data/dexpi/` were validated directly against the official **`ProteusPIDSchema 4.1.xsd`** published by the **ProteusXML** organization (`ProteusXML/proteusxml`).

| File | Initial Validation (Before Fix) | After Schema Alignment (`ProteusPIDSchema 4.1.xsd`) | Equipment / Piping / Inst |
|---|---:|---:|---:|
| `data/dexpi/unit_101_gas_treatment.xml` | Fail (68 errors) | **PASS — 0 errors** | 20 / 20 / 8 |
| `data/dexpi/unit_102_meg_regeneration.xml` | Fail (38 errors) | **PASS — 0 errors** | 12 / 11 / 4 |
| `data/dexpi/unit_104_dehydration_mercury.xml` | Fail (46 errors) | **PASS — 0 errors** | 15 / 16 / 5 |
| `data/dexpi/unit_105_ethane_recovery.xml` | Fail (53 errors) | **PASS — 0 errors** | 17 / 17 / 5 |

**Schema Fixes Applied (`dexpi_generator.py`):**
1. Removed non-standard root namespace (`xmlns="http://www.proteusxml.com"`) to match Proteus 4.1 XSD (`targetNamespace = None`).
2. Updated `<PlantInformation>` to strict Proteus 4.1 attributes (`SchemaVersion="4.1"`, `OriginatingSystem="DEXPI-PHA"`, `Units="Metre"`, `ProjectCode`, `ModelName`, `ProjectDescription`).
3. Changed `<Connection>` `FromNode`/`ToNode` to valid `xs:integer` indices (`"1"`, `"2"`).
4. Mapped `<Association Type="...">` to official Proteus 4.1 enumerations (`"refers to"`, `"is connected to"`, `"is logically connected to"`).
5. Removed non-standard `Diameter` attribute from `<UnitsOfMeasure>`.

---

## 4. Engineering Review Sign-Off Checklist (For Process Safety Engineer / Academic Advisor)

Hand this checklist along with `outputs/HAZOP_Unit_*.csv`, `outputs/MOC_*.json`, `outputs/Isolation_*.json`, and `data/dexpi/*.xml` to a qualified reviewer:

- [ ] **1. P&ID / DEXPI Topology Fidelity:** Verify that main vessels, columns, rotating equipment, and flare/drain boundaries match the As-Built P&IDs for the target unit.
- [ ] **2. HAZOP Completeness (IEC 61882):** Review generated deviations (`No/Less Flow`, `More Flow`, `High/Low Pressure`, `High/Low Temperature`, `High/Low Level`, `Reverse Flow`, `Composition/Contamination`) and confirm whether credible unit-specific causes (e.g., foaming, hydrate formation, mercury embrittlement, thermal runaway) are adequately captured.
- [ ] **3. Risk Matrix Calibration:** Verify that Severity (`S`) × Likelihood (`L`) scores match the operator's corporate Risk Matrix before using risk rankings for action prioritization.
- [ ] **4. MOC Propagation & Design Limits:** Verify that proposed pressure/temperature changes flag downstream design limits, `PSV` sizing/set pressure, and `SIS` trip setpoints (`PAHH/LAHH/TAHH`).
- [ ] **5. LOTO & Blinding Adequacy:** Confirm that every process, utility, flare, and drain connection on the target equipment is covered by Double Block & Bleed (DBB) or Positive Blinding (`Spade / Spectacle Blind`) prior to issuing any Permit-to-Work.

| Reviewer Name & Role | Scope Reviewed | Date | Status / Comments |
|---|---|---|---|
| *(Process Safety Engineer / Advisor)* | HAZOP / MOC / LOTO / DEXPI XML | `____ / ____ / 20__` | `[ ] Approved for Academic/Demo Use  [ ] Revisions Requested` |
