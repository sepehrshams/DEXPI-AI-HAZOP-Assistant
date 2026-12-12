"""
P&ID Image & PDF Vision Analyzer -> Symbol Recognition -> Process Understanding
-> Hazard & Recommendation Report -> Automatic DEXPI Proteus XML Synthesis.

Combines three complementary layers:
  1. OpenCV Computer Vision geometric detector (instrument bubbles, safety hexagons,
     valves, major vessels/columns/exchangers/pumps) + annotated overlay renderer.
  2. High-resolution stroke-thickened tiled Windows OCR (100% offline) + Legend 6340S
     & ISA-5.1 / ISO-10628 tag/symbol/line-number classifier.
  3. Optional Live Multimodal Vision LLM (OpenAI GPT-4o / Gemini / Ollama Qwen-VL / LLaVA)
     when API key or local Vision endpoint is configured.

Automatically synthesizes a valid DEXPI 1.3 / Proteus XML 4.1 PlantModel from the
uploaded drawing so HAZOP, MOC, and Maintenance Isolation Plans run immediately on it!
"""

from __future__ import annotations

import base64
import io
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pymupdf
from PIL import Image

from dexpi_generator import ALL_UNITS, build_dexpi_xml
from dexpi_parser import DexpiPlantGraph, parse_dexpi_xml
from llm_client import LLMConfig, _extract_json_block
from symbol_knowledge import (
    EQUIPMENT_CODES,
    INSTRUMENT_SYMBOLS,
    INTERLOCK_SYMBOLS,
    SAFETY_VALVE_SYMBOLS,
    SERVICE_CODES,
)

WIN_OCR_SCRIPT = Path(__file__).parent / "win_ocr.ps1"


def _load_drawing_image(file_bytes: bytes, filename: str) -> tuple[np.ndarray, str]:
    """Convert uploaded PDF (page 1) or PNG/JPG image into an RGB numpy array."""
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        doc = pymupdf.open(stream=file_bytes, filetype="pdf")
        page = doc[0]
        # Render at ~240 DPI (capped so very large A0 drawings stay fast)
        scale = min(240.0 / 72.0, 3800.0 / max(page.rect.width, page.rect.height, 1.0))
        pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3).copy()
        native_text = page.get_text("text") or ""
        return arr, native_text
    else:
        img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
        # Upscale small screenshots so OCR & CV work cleanly
        w, h = img.size
        if max(w, h) < 1600:
            factor = min(2.0, 1800.0 / max(w, h, 1))
            img = img.resize((int(w * factor), int(h * factor)), Image.Resampling.LANCZOS)
        return np.array(img), ""


def _run_tiled_windows_ocr(rgb: np.ndarray) -> list[dict[str, Any]]:
    """
    Run stroke-thickened 3x3 tiled Windows WinRT OCR across the P&ID image.
    Returns list of {text, line, x, y, w, h} in full-image coordinates.
    """
    if not WIN_OCR_SCRIPT.exists():
        return []

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    _, bw = cv2.threshold(gray, 215, 255, cv2.THRESH_BINARY)
    # Only thicken ultra-thin CAD vector lines (low dark-pixel density)
    dark_ratio = float(np.mean(bw == 0))
    if dark_ratio < 0.08:
        thick = cv2.erode(bw, np.ones((2, 2), np.uint8), iterations=1)
    else:
        thick = bw

    H, W = thick.shape
    grid_r = 3 if H >= 1600 else 2
    grid_c = 3 if W >= 2000 else 2
    overlap = 90

    tokens: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        tile_meta: list[tuple[str, int, int]] = []
        for r in range(grid_r):
            for c in range(grid_c):
                x0 = max(0, int(c * W / grid_c - overlap))
                y0 = max(0, int(r * H / grid_r - overlap))
                x1 = min(W, int((c + 1) * W / grid_c + overlap))
                y1 = min(H, int((r + 1) * H / grid_r + overlap))
                tp = str(tmpdir / f"tile_{r}_{c}.png")
                cv2.imwrite(tp, thick[y0:y1, x0:x1])
                tile_meta.append((tp, x0, y0))

        manifest = tmpdir / "manifest.txt"
        manifest.write_text("\n".join(t[0] for t in tile_meta), encoding="utf-8")

        try:
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(WIN_OCR_SCRIPT), "-ManifestPath", str(manifest)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=35,
            )
            if proc.returncode != 0 or not proc.stdout.strip():
                return []
            raw = json.loads(proc.stdout)
        except Exception:
            return []

        offset_map = {tp: (x0, y0) for tp, x0, y0 in tile_meta}
        for tp, lines_val in raw.items():
            x0, y0 = offset_map.get(tp, (0, 0))
            lines_list = lines_val if isinstance(lines_val, list) else ([lines_val] if lines_val else [])
            for line_obj in lines_list:
                line_text = line_obj.get("line", "")
                words = line_obj.get("words", [])
                if isinstance(words, dict):
                    words = [words]
                if not words:
                    continue
                xs = [int(w["x"]) + x0 for w in words]
                ys = [int(w["y"]) + y0 for w in words]
                x2s = [int(w["x"]) + int(w["w"]) + x0 for w in words]
                y2s = [int(w["y"]) + int(w["h"]) + y0 for w in words]
                tokens.append(
                    {
                        "line": line_text,
                        "x": min(xs),
                        "y": min(ys),
                        "w": max(x2s) - min(xs),
                        "h": max(y2s) - min(ys),
                        "words": [
                            {"text": w["text"], "x": int(w["x"]) + x0, "y": int(w["y"]) + y0, "w": int(w["w"]), "h": int(w["h"])}
                            for w in words
                        ],
                    }
                )
    return tokens


def _detect_table_regions(inv: np.ndarray, W: int, H: int) -> list[dict[str, int]]:
    """
    Detect rectangular tables (equipment lists, stream/heat-material balance tables,
    revision blocks, legend boxes, and title blocks) via horizontal + vertical
    morphological line intersections so tables are never mistaken for process equipment.
    """
    tables: list[dict[str, int]] = []
    # Always exclude the standard bottom-right CAD title block zone
    tables.append({"x": int(W * 0.74), "y": int(H * 0.75), "w": W - int(W * 0.74), "h": H - int(H * 0.75), "kind": "title_block"})

    h_klen = max(25, int(W * 0.025))
    v_klen = max(20, int(H * 0.022))
    h_lines = cv2.morphologyEx(inv, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (h_klen, 1)))
    v_lines = cv2.morphologyEx(inv, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, v_klen)))
    grid = cv2.bitwise_or(h_lines, v_lines)
    # Close tiny 1-2px CAD gaps at line junctions
    grid = cv2.dilate(grid, np.ones((3, 3), np.uint8), iterations=1)

    contours, _ = cv2.findContours(grid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    img_area = W * H
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        area = w * h
        # Ignore full-sheet outer border frame and tiny fragments
        if area > 0.55 * img_area or w > 0.90 * W or h > 0.90 * H:
            continue
        if w < int(W * 0.04) or h < int(H * 0.025) or area < 1500:
            continue

        roi_h = h_lines[y : y + h, x : x + w]
        roi_v = v_lines[y : y + h, x : x + w]
        # Count distinct horizontal rows and vertical columns spanning >= 45% of the candidate box
        h_proj = np.sum(roi_h > 0, axis=1) > (w * 0.45)
        v_proj = np.sum(roi_v > 0, axis=0) > (h * 0.45)
        h_runs = int(np.sum(np.diff(np.concatenate(([0], h_proj.astype(int), [0]))) == 1))
        v_runs = int(np.sum(np.diff(np.concatenate(([0], v_proj.astype(int), [0]))) == 1))

        # A table has either >=3 horizontal rules + >=2 vertical rules, or >=2 horizontal + >=3 vertical
        if (h_runs >= 3 and v_runs >= 2) or (h_runs >= 2 and v_runs >= 3) or (h_runs >= 4 and w > W * 0.10):
            tables.append({"x": x, "y": y, "w": w, "h": h, "kind": "table"})

    return tables


def _box_inside_any(box: dict[str, int], regions: list[dict[str, int]], pad: int = 4) -> bool:
    """Return True if the center of `box` falls inside any excluded table/title-block region."""
    bx, by, bw, bh = box.get("x", 0), box.get("y", 0), box.get("w", 0), box.get("h", 0)
    if bw <= 0 or bh <= 0:
        return False
    cx, cy = bx + bw * 0.5, by + bh * 0.5
    for r in regions:
        if (r["x"] - pad) <= cx <= (r["x"] + r["w"] + pad) and (r["y"] - pad) <= cy <= (r["y"] + r["h"] + pad):
            return True
    return False


def _detect_cv_geometry(rgb: np.ndarray) -> dict[str, list[dict[str, int]]]:
    """
    OpenCV geometric symbol detector for P&ID drawings:
      - excluded_tables: detected tables, equipment lists, revision blocks, and title block
      - instrument_bubbles: ISA circular bubbles (PT/LT/TT/FT/AI/GD) outside tables
      - safety_hexagons: 6-vertex SIS/ESD interlock symbols outside tables
      - major_equipment_boxes: Large vessels/columns/drums outside tables & grid boxes
    """
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    H, W = gray.shape
    inv = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)[1]

    excluded_tables = _detect_table_regions(inv, W, H)

    # 1. Instrument Bubbles via HoughCircles on medium-scale blurred image
    scale = 1400.0 / max(W, H, 1)
    small = cv2.resize(gray, (int(W * scale), int(H * scale)), interpolation=cv2.INTER_AREA)
    blurred = cv2.GaussianBlur(small, (5, 5), 1.2)
    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=16,
        param1=110,
        param2=22,
        minRadius=6,
        maxRadius=28,
    )
    bubbles: list[dict[str, int]] = []
    if circles is not None:
        for cx, cy, r in np.round(circles[0, :]).astype(int):
            ox, oy, orad = int(cx / scale), int(cy / scale), int(r / scale)
            cand = {"x": max(0, ox - orad), "y": max(0, oy - orad), "w": orad * 2, "h": orad * 2}
            if _box_inside_any(cand, excluded_tables):
                continue
            bubbles.append(cand)

    # 2. Contours for large Equipment silhouettes & Safety Hexagons (strictly excluding tables/grids)
    contours, _ = cv2.findContours(inv, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    hexagons: list[dict[str, int]] = []
    equipment_boxes: list[dict[str, int]] = []
    img_area = W * H

    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        area = w * h
        if area > 0.30 * img_area or area < 250:
            continue
        cand = {"x": x, "y": y, "w": w, "h": h}
        if _box_inside_any(cand, excluded_tables):
            continue

        peri = cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, 0.03 * peri, True)

        if 5 <= len(approx) <= 7 and 20 <= w <= int(W * 0.06) and 15 <= h <= int(H * 0.05):
            ar = w / max(h, 1)
            if 1.1 <= ar <= 2.6:
                hexagons.append(cand)
        elif w >= int(W * 0.035) and h >= int(H * 0.04) and area <= 0.16 * img_area:
            ar = w / max(h, 1)
            if 0.15 <= ar <= 5.5:
                # Reject rectangular table-like boxes that have high internal horizontal/vertical line fill
                roi = inv[y : y + h, x : x + w]
                h_k = max(15, int(w * 0.45))
                v_k = max(15, int(h * 0.45))
                hl = cv2.morphologyEx(roi, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (h_k, 1)))
                vl = cv2.morphologyEx(roi, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, v_k)))
                hr = int(np.sum(np.diff(np.concatenate(([0], (np.sum(hl > 0, axis=1) > w * 0.4).astype(int), [0]))) == 1))
                vr = int(np.sum(np.diff(np.concatenate(([0], (np.sum(vl > 0, axis=0) > h * 0.4).astype(int), [0]))) == 1))
                if (hr >= 3 and vr >= 2) or (hr >= 2 and vr >= 3):
                    continue
                equipment_boxes.append(cand)

    return {
        "excluded_tables": excluded_tables,
        "instrument_bubbles": bubbles[:80],
        "safety_hexagons": hexagons[:40],
        "major_equipment_boxes": equipment_boxes[:25],
    }


def _normalize_ocr_text(text: str) -> str:
    t = text.upper().strip()
    t = t.replace("—", "-").replace("–", "-").replace("_", "-")
    return t


_OCR_DIGIT_MAP = str.maketrans({"O": "0", "Q": "0", "D": "0", "I": "1", "L": "1", "|": "1", "!": "1", "S": "5", "B": "8", "Z": "2"})


def _fix_digits(s: str) -> str:
    """Convert common OCR letter/digit confusions inside a token that should be numeric."""
    return s.upper().translate(_OCR_DIGIT_MAP)


def _repair_equipment_tags(line: str) -> str:
    """Repair OCR-garbled equipment tags such as 'IOI-D-lOl' -> '101-D-101'."""
    def fix(m: re.Match) -> str:
        return f"{_fix_digits(m.group(1))}-{m.group(2)}-{_fix_digits(m.group(3))}{m.group(4) or ''}"
    return re.sub(r"\b([0-9IOL|]{3})\s*-\s*([A-Z])\s*-\s*([0-9IOL|]{3})([A-C](?:/[A-C])*)?\b", fix, line)


# Function letters that appear inside ISA bubbles with the loop number stacked underneath
_BUBBLE_VALVES = {"ESDV", "SDV", "BDV", "PSV", "PRV", "TSV", "MOV", "KV", "XV", "PCV", "LV", "PV", "FV", "TV", "RO"}
_BUBBLE_INTERLOCKS = {"ESD1", "SD2", "SD3", "EDP1", "USS"}
_BUBBLE_INSTRUMENTS = {
    "PT", "PI", "PG", "PA", "PIC", "PDT", "PDG", "PDI", "LT", "LI", "LG", "LA", "LIC",
    "FT", "FI", "FIC", "TT", "TI", "TG", "TIC", "AI", "AE", "GD", "CC", "ER",
}


def _pair_bubble_tags(tokens: list[dict[str, Any]]) -> list[tuple[str, str, dict[str, int]]]:
    """
    ISA-5.1 bubbles print the function letters on one row and the loop number on the
    row below (e.g. 'PSV' over '0006'). OCR returns them as separate words, so pair each
    function word with the nearest numeric word directly beneath it.
    Returns a list of (function, number, bbox).
    """
    words: list[dict[str, Any]] = []
    for tok in tokens:
        for w in tok.get("words", []) or []:
            txt = _normalize_ocr_text(str(w.get("text", ""))).strip(".,:;()[]")
            if txt:
                words.append({"t": txt, "x": w["x"], "y": w["y"], "w": max(1, w["w"]), "h": max(1, w["h"])})

    funcs = _BUBBLE_VALVES | _BUBBLE_INTERLOCKS | _BUBBLE_INSTRUMENTS
    numeric = []
    for w in words:
        cand = _fix_digits(w["t"])
        if re.fullmatch(r"\d{3,4}[A-D]?", cand) or re.fullmatch(r"\d{2,3}[A-D]?", cand):
            numeric.append({**w, "num": cand})

    pairs: list[tuple[str, str, dict[str, int]]] = []
    used: set[int] = set()
    for f in words:
        func = f["t"]
        if func not in funcs:
            continue
        fcx = f["x"] + f["w"] / 2
        best, best_d = None, 1e9
        for idx, n in enumerate(numeric):
            if idx in used:
                continue
            ncx = n["x"] + n["w"] / 2
            dy = n["y"] - (f["y"] + f["h"])
            if -0.4 * f["h"] <= dy <= 1.6 * f["h"] and abs(ncx - fcx) <= max(f["w"], n["w"]) * 0.9:
                d = abs(ncx - fcx) + abs(dy)
                if d < best_d:
                    best, best_d = idx, d
        if best is None:
            continue
        n = numeric[best]
        num = n["num"]
        # Interlock numbers are 3-digit (e.g. SD2-101); loop numbers are 4-digit (e.g. PSV-0006)
        if func in _BUBBLE_INTERLOCKS and not re.fullmatch(r"\d{3}", num):
            continue
        if func not in _BUBBLE_INTERLOCKS and not re.fullmatch(r"\d{4}[A-D]?", num):
            continue
        used.add(best)
        x0, y0 = min(f["x"], n["x"]), f["y"]
        x1, y1 = max(f["x"] + f["w"], n["x"] + n["w"]), n["y"] + n["h"]
        pairs.append((func, num, {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}))
    return pairs


_TABLE_OR_TITLE_KEYWORDS = (
    "DRAWING NO", "DWG NO", "DOC NO", "DOCUMENT NO", "PROJECT NO", "REVISION", "REV.",
    "APPROVED", "CHECKED", "ISSUED FOR", "AS-BUILT", "SHEET ", "SCALE", "MATERIAL BALANCE",
    "HEAT AND MATERIAL", "STREAM NO", "STREAM TABLE", "EQUIPMENT LIST", "HOLD LIST",
    "GENERAL NOTES", "UTILITY PID NUMBER", "THIS DOCUMENT IS THE PROPERTY", "CLIENT",
    "CONTRACTOR", "TITLE:", "DESIGN BASIS", "LEGEND", "PIPE CLASS",
)

_NON_EQ_PREFIX_RE = re.compile(
    r"(?:ASTM|ASME|API|ANSI|ISO|IEC|NFPA|NACE|DIN|BS|DOC|DWG|REV|REF|FIG|TABLE|SHEET|SPEC|CLASS|CODE|STD|PROJECT|JOB|ITEM|NOTE)\s*[-:.]?\s*$"
)


def _is_table_or_doc_line(raw_line: str) -> bool:
    return any(kw in raw_line for kw in _TABLE_OR_TITLE_KEYWORDS)


def _extract_symbols_from_tokens(
    tokens: list[dict[str, Any]],
    native_text: str,
    filename: str,
    excluded_tables: list[dict[str, int]] | None = None,
) -> dict[str, Any]:
    """
    Classify OCR tokens + native PDF text against the South Pars 6340S Legend & ISA-5.1
    knowledge base to extract every recognized symbol with its bounding box.
    Strictly excludes detected table/title-block regions and document-control metadata.
    """
    excluded_tables = excluded_tables or []
    detected_equipment: dict[str, dict[str, Any]] = {}
    detected_safety_valves: dict[str, dict[str, Any]] = {}
    detected_interlocks: dict[str, dict[str, Any]] = {}
    detected_instruments: dict[str, dict[str, Any]] = {}
    detected_services: dict[str, dict[str, Any]] = {}
    detected_lines: list[str] = []
    detected_pressures: list[float] = []
    detected_temps: list[float] = []

    all_text_parts = [native_text.upper()] if native_text.strip() else []

    # Regexes (tolerant to CAD-font spacing & minor OCR quirks)
    re_eq = re.compile(r"\b(10[0-9]|11[0-9]|14[0-9]|20[0-9])\s*[-]\s*([A-Z])\s*[-]\s*(\d{3}[A-C]?(?:/[A-C])*)\b")
    re_eq_generic = re.compile(r"\b([CDFEKPRHTAVMX])\s*[-]\s*(\d{3,4}[A-C]?)\b")
    re_valve = re.compile(r"\b(ESDV|SDV|BDV|PSV|PRV|TSV|PSE|MOV|KV|XV|PCV|LV|PV|FV|TV)\s*[-]?\s*(\d{3,4}[A-D]?)?\b")
    re_inst = re.compile(r"\b(PAHH|LAHH|LALL|TAHH|TALL|PDT|PDG|PDI|PIC|LIC|FIC|TIC|PT|PI|PG|PA|LT|LI|LG|LA|FT|FI|TT|TI|TG|AI|AE|GD|CC|ER)\s*[-]?\s*(\d{3,4}[A-D]?)?\b")
    re_interlock = re.compile(r"\b(ESD1|ESD|SD2|SD3|EDP1|EDP|USS|HIPS|UCP|2OO3|CSO|CSC|TSO)\b")
    re_line = re.compile(r'(\d{1,2}(?:\.\d)?)\s*"?\s*[-]\s*(FA9|FA10|FS9|FS10|FC9|FT9|FB9|FB10|HC|AM|GM|ME|PR|FG|SL|SH|CL|SW|CW|WS|DR|DA|DP|MD|G|L)\s*[.\-]\s*(\d{3})\s*[.\-]\s*(\d{4,5})(?:\s*[-]\s*([A-Z0-9]{3,5}))?')
    # Only unambiguous flare headers as standalone service words (avoid bare DR/PR/ME/SL/SW false positives)
    re_service_word = re.compile(r"\b(FA9|FA10|FS9|FS10|FC9|FT9|FB9|FB10)\b")
    re_press = re.compile(r"\b(\d{1,3}(?:\.\d{1,2})?)\s*(?:BARG|BARA|BAR)\b")
    re_temp = re.compile(r"([+-]?\d{1,3}(?:\.\d)?)\s*(?:°C|DEGC|DEG\s*C)\b")

    # Filter out OCR tokens inside detected tables / title blocks
    filtered_tokens = [
        tok for tok in tokens
        if not _box_inside_any(
            {"x": tok.get("x", 0), "y": tok.get("y", 0), "w": tok.get("w", 0), "h": tok.get("h", 0)},
            excluded_tables,
        )
    ]

    scan_items = list(filtered_tokens)
    if native_text.strip():
        for ln in native_text.splitlines():
            if ln.strip():
                scan_items.append({"line": ln, "x": 0, "y": 0, "w": 0, "h": 0})

    for tok in scan_items:
        raw_line = _repair_equipment_tags(_normalize_ocr_text(tok.get("line", "")))
        if not raw_line or _is_table_or_doc_line(raw_line):
            continue
        all_text_parts.append(raw_line)
        bbox = {"x": tok.get("x", 0), "y": tok.get("y", 0), "w": tok.get("w", 0), "h": tok.get("h", 0)}

        # 1. South Pars Equipment Tags (e.g., 101-D-101)
        for m in re_eq.finditer(raw_line):
            unit_num, letter, num = m.group(1), m.group(2), m.group(3)
            if letter in EQUIPMENT_CODES:
                tag = f"{unit_num}-{letter}-{num}"
                meta = EQUIPMENT_CODES[letter]
                detected_equipment[tag] = {
                    "tag": tag,
                    "code": letter,
                    "category": "Equipment",
                    "dexpi_class": meta["dexpi_class"],
                    "name_fa": meta["fa"],
                    "name_en": meta["en"],
                    "role": meta["role"],
                    "bbox": bbox,
                }

        # Generic Equipment Tags (e.g., V-101, E-201, P-101A) — reject standards, years, and table/doc codes
        for m in re_eq_generic.finditer(raw_line):
            letter, num = m.group(1), m.group(2)
            prefix_ctx = raw_line[max(0, m.start() - 18) : m.start()]
            if _NON_EQ_PREFIX_RE.search(prefix_ctx):
                continue
            digits_only = re.sub(r"[A-Z]+$", "", num)
            if len(digits_only) == 4 and 1990 <= int(digits_only) <= 2039:
                continue
            if letter in EQUIPMENT_CODES:
                tag = f"{letter}-{num}"
                if not any(tag in k for k in detected_equipment):
                    meta = EQUIPMENT_CODES[letter]
                    detected_equipment[tag] = {
                        "tag": tag,
                        "code": letter,
                        "category": "Equipment",
                        "dexpi_class": meta["dexpi_class"],
                        "name_fa": meta["fa"],
                        "name_en": meta["en"],
                        "role": meta["role"],
                        "bbox": bbox,
                    }

        # 2. Safety & Process Valves (require loop number for 2-letter valve types)
        for m in re_valve.finditer(raw_line):
            vtype, vnum = m.group(1), m.group(2)
            if len(vtype) == 2 and not vnum:
                continue
            tag = f"{vtype}-{vnum}" if vnum else vtype
            meta = SAFETY_VALVE_SYMBOLS[vtype]
            detected_safety_valves[tag] = {
                "tag": tag,
                "symbol": vtype,
                "category": meta["category"],
                "name_fa": meta["fa"],
                "name_en": meta["en"],
                "safety_role": meta["safety_role"],
                "dexpi_class": meta["dexpi_class"],
                "bbox": bbox,
            }

        # 3. Safety Interlocks & SIS
        for m in re_interlock.finditer(raw_line):
            sym = m.group(1)
            norm = "ESD1" if sym == "ESD" else ("EDP1" if sym == "EDP" else sym)
            if norm in INTERLOCK_SYMBOLS:
                meta = INTERLOCK_SYMBOLS[norm]
                detected_interlocks[norm] = {
                    "tag": norm,
                    "category": "SIS / Safety Interlock",
                    "name_fa": meta["fa"],
                    "name_en": meta["en"],
                    "safety_role": meta["safety_role"],
                    "bbox": bbox,
                }

        # 4. Instrumentation (ISA-5.1) — require loop number for 2-letter types to avoid English word false positives
        for m in re_inst.finditer(raw_line):
            itype, inum = m.group(1), m.group(2)
            if len(itype) == 2 and not inum:
                continue
            tag = f"{itype}-{inum}" if inum else itype
            meta = INSTRUMENT_SYMBOLS.get(itype)
            if not meta:
                continue
            detected_instruments[tag] = {
                "tag": tag,
                "symbol": itype,
                "category": "Instrumentation",
                "variable": meta["var"],
                "name_fa": meta["fa"],
                "safety_role": meta["role"],
                "bbox": bbox,
            }

        # 5. Piping Line Numbers & Service Codes
        for m in re_line.finditer(raw_line):
            size, svc, unit_n, seq, pcls = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5) or ""
            line_str = f'{size}"-{svc}.{unit_n}.{seq}' + (f"-{pcls}" if pcls else "")
            if line_str not in detected_lines:
                detected_lines.append(line_str)
            if svc in SERVICE_CODES:
                detected_services[svc] = {"code": svc, **SERVICE_CODES[svc], "bbox": bbox}

        for m in re_service_word.finditer(raw_line):
            svc = m.group(1)
            if svc in SERVICE_CODES and svc not in detected_services:
                detected_services[svc] = {"code": svc, **SERVICE_CODES[svc], "bbox": bbox}

        # 6. RO (Restriction Orifice) — only when numbered (e.g., RO-0011); bubble pairing handles stacked RO/0011
        for m in re.finditer(r"\bRO\s*[-]?\s*(\d{3,4}[A-D]?)\b", raw_line):
            meta = SAFETY_VALVE_SYMBOLS["RO"]
            tag = f"RO-{m.group(1)}"
            detected_safety_valves[tag] = {
                "tag": tag, "symbol": "RO", "category": meta["category"], "name_fa": meta["fa"],
                "name_en": meta["en"], "safety_role": meta["safety_role"], "dexpi_class": "Valve", "bbox": bbox,
            }

        # 7. Pressures & Temperatures
        for m in re_press.finditer(raw_line):
            try:
                v = float(m.group(1))
                if 0.1 <= v <= 350:
                    detected_pressures.append(v)
            except ValueError:
                pass
        for m in re_temp.finditer(raw_line):
            try:
                v = float(m.group(1))
                if -160 <= v <= 600:
                    detected_temps.append(v)
            except ValueError:
                pass

    # 8. Bubble-aware pairing on non-table tokens: function letters + loop number stacked underneath
    for func, num, bbox in _pair_bubble_tags(filtered_tokens):
        if func in _BUBBLE_VALVES:
            tag = f"{func}-{num}"
            meta = SAFETY_VALVE_SYMBOLS.get(func)
            if meta:
                detected_safety_valves[tag] = {
                    "tag": tag, "symbol": func, "category": meta["category"], "name_fa": meta["fa"],
                    "name_en": meta["en"], "safety_role": meta["safety_role"],
                    "dexpi_class": meta.get("dexpi_class", "Valve"), "bbox": bbox,
                }
        elif func in _BUBBLE_INTERLOCKS:
            tag = f"{func}-{num}"
            meta = INTERLOCK_SYMBOLS.get(func)
            if meta:
                detected_interlocks[tag] = {
                    "tag": tag, "category": "SIS / Safety Interlock", "name_fa": meta["fa"],
                    "name_en": meta["en"], "safety_role": meta["safety_role"], "bbox": bbox,
                }
        else:
            tag = f"{func}-{num}"
            meta = INSTRUMENT_SYMBOLS.get(func)
            if meta:
                detected_instruments[tag] = {
                    "tag": tag, "symbol": func, "category": "Instrumentation", "variable": meta["var"],
                    "name_fa": meta["fa"], "safety_role": meta["role"], "bbox": bbox,
                }

    # Drop bare type-only entries (e.g. 'PSV') when a numbered instance of that type exists
    for store in (detected_safety_valves, detected_interlocks, detected_instruments):
        numbered_types = {k.split("-")[0] for k in store if "-" in k}
        for k in [k for k in store if "-" not in k and k in numbered_types]:
            del store[k]

    full_corpus = "\n".join(all_text_parts)

    return {
        "equipment": list(detected_equipment.values()),
        "safety_valves": list(detected_safety_valves.values()),
        "interlocks": list(detected_interlocks.values()),
        "instruments": list(detected_instruments.values()),
        "services": list(detected_services.values()),
        "lines": detected_lines,
        "pressures": sorted(set(detected_pressures)),
        "temperatures": sorted(set(detected_temps)),
        "full_corpus": full_corpus,
    }


def _match_south_pars_drawing_or_process(extracted: dict[str, Any], filename: str) -> dict[str, Any]:
    """
    Identify the exact process happening on the uploaded drawing using weighted
    scoring across unit tags, equipment tags, and process keywords (so tie-in
    references to neighboring units never misclassify a drawing).
    """
    corpus = (extracted["full_corpus"] + " " + filename.upper()).upper()
    eq_tags = " ".join(e["tag"].upper() for e in extracted["equipment"])

    scores = {
        "101_D101": (
            corpus.count("101-0030-0101") * 12
            + corpus.count("101-D-101") * 10
            + (8 if ("FEED" in corpus and "KO" in corpus and "101" in corpus) else 0)
        ),
        "101_AMINE": (
            corpus.count("101-") * 3
            + eq_tags.count("101-") * 5
            + corpus.count("AMINE") * 6
            + corpus.count("MDEA") * 8
            + corpus.count("ABSORBER") * 6
            + corpus.count("REGENERATOR") * 4
            + corpus.count("101-C-101") * 10
        ),
        "102": (
            corpus.count("102-") * 3
            + eq_tags.count("102-") * 5
            + corpus.count("MEG") * 7
            + corpus.count("GLYCOL") * 7
            + corpus.count("102-T-101") * 10
        ),
        "104": (
            corpus.count("104-") * 3
            + eq_tags.count("104-") * 5
            + corpus.count("DEHYDRATION") * 8
            + corpus.count("MERCURY") * 8
            + corpus.count("MOLECULAR") * 8
            + corpus.count("DRIER") * 6
            + corpus.count("ORBIT") * 5
            + corpus.count("104-R-101") * 10
            + corpus.count("104-R-102") * 10
        ),
        "105": (
            corpus.count("105-") * 3
            + eq_tags.count("105-") * 6
            + corpus.count("COLD BOX") * 10
            + corpus.count("ETHANE") * 8
            + corpus.count("DEMETHANIZER") * 10
            + corpus.count("DEETHANIZER") * 10
            + corpus.count("EXPANDER") * 8
            + corpus.count("PERLITE") * 8
            + corpus.count("FC9") * 5
            + corpus.count("FT9") * 4
            + corpus.count("105-E-101") * 12
            + corpus.count("105-C-101") * 10
            + corpus.count("105-X-101") * 10
        ),
    }

    # Require explicit South Pars project/unit tag evidence before matching a reference unit,
    # so unseen external P&IDs containing generic words like "ABSORBER" or "GLYCOL" stay in CUSTOM mode.
    has_sp_evidence = (
        "6340S" in corpus
        or "SOUTH PARS" in corpus
        or bool(re.search(r"\b(101|102|104|105)-[A-Z]-\d{3}\b", corpus))
        or sum(corpus.count(p) for p in ("101-", "102-", "104-", "105-")) >= 2
    )
    best_key, best_score = max(scores.items(), key=lambda kv: kv[1])
    if not has_sp_evidence or best_score < 8:
        best_key = "CUSTOM"

    if best_key == "101_D101":
        return {
            "matched_unit": "101",
            "process_title_fa": "واحد ۱۰۱ — دریافت گاز ترش خام و جداسازی اولیه در درام `101-D-101` (Feed Gas K.O. Drum)",
            "process_title_en": "Unit 101 — Sour Feed Gas Reception & Knock-Out Drum (101-D-101)",
            "what_is_happening_fa": (
                "در این نقشه، گاز ترش خام (حاوی H2S و CO2 در فشار حدود 66.3 bara و دمای 24.4°C) از واحد ۱۰۰ (لخته‌گیر/سپراتورهای پرفشار) از طریق خط 24 اینچ (`F23S` سرویس ترش) و پس از عبور از شیر قطع اضطراری `ESDV-0005` (خارج از Fire Zone) و شیر `SDV-0007` وارد درام تفکیک اولیه `101-D-101` می‌شود. "
                "این درام با توزیع‌کننده ورودی راندمان بالا، قطرات میعانات هیدروکربنی و مایعات همراه گاز را جدا می‌کند: گاز عاری از مایع از بالا به فیلتر کوالسر `101-F-101` و سپس برج جذب آمین `101-C-101` می‌رود، و میعانات کف درام از طریق `SDV-0010` و شیر کنترل سطح `LV-0006` به سمت واحد ۱۰۳ (از مسیر واحد ۱۰۴) یا درین بسته `DR` تخلیه می‌شود. "
                "برای حفاظت در برابر فشار بالا و آتش‌سوزی، شیر اطمینان `PSV-0006` (تنظیم روی `82 barg`) و شیر تخلیه اضطراری `BDV-0011` همراه با اوریفیس `RO-0011` (با فرمان `EDP1`) به شبکه فلر پرفشار `FA9` متصل هستند."
            ),
            "what_is_happening_en": (
                "Raw sour feed gas (~66.3 bara, 24.4°C, containing H2S & CO2) arrives from Unit 100 through battery-limit ESDV-0005 and SDV-0007 into Feed Gas K.O. Drum 101-D-101 (design 82 barg). "
                "Entrained hydrocarbon condensate is separated and routed via SDV-0010 and LV-0006 to Unit 103 / closed drain DR, while overhead gas proceeds to Filter Coalescer 101-F-101 and Amine Absorber 101-C-101. "
                "Overpressure and fire-case protection are provided by PSV-0006 (82 barg) and emergency blowdown BDV-0011 + RO-0011 discharging to HP Flare FA9."
            ),
            "hazards_fa": [
                "خطر نشت گاز ترش سمی و کشنده H2S با فشار بالا (`66.3 bara`) و احتمال مسمومیت مرگبار پرسنل یا Jet Fire در محدوده Fire Zone.",
                "خطر عبور گاز پرفشار به خطوط میعانات/درین کم‌فشار (Gas Blowby) در صورت افت شدید سطح مایع (`LALL`) و خرابی شیر `LV-0006`.",
                "خطر سرریز مایع (Liquid Carryover) به فیلتر `101-F-101` و برج جذب آمین `101-C-101` که باعث فومینگ شدید آمین و خروج گاز ترش از Spec می‌شود.",
                "خطر خوردگی شدید اسیدی و ترک هیدروژنی (HIC/SSC) ناشی از H2S مرطوب (که نیاز به پایش دائمی با `CC-0011` و `ER-0011` دارد).",
                "خطر افزایش فشار بالاتر از `82 barg` در سناریوی Blocked Outlet یا External Fire در صورت بسته بودن تصادفی شیرهای ایزوله `PSV-0006`.",
            ],
            "recommendations_fa": [
                "تست دوره‌ای زمان بسته‌شدن `ESDV-0005` (سطح ESD1/USS) و حفظ فاصله ایمن Fire Zone (حداقل ۱۵ متر یا حفاظت ضدحریق).",
                "بازرسی قفل سربی باز (`CSO`) روی شیرهای بالادست/پایین‌دست `PSV-0006` و تست دوره‌ای `BDV-0011` در سناریوی `EDP1`.",
                "تست مستقل اینترلاک سطح `LT-0007` (`LAHH` برای جلوگیری از Carryover و `LALL` برای بستن `SDV-0010` علیه Gas Blowby).",
                "قرائت منظم پروب‌های خوردگی `CC-0011` / `ER-0011` و اجرای دقیق DBB + بلیند مکانیکی (`SP/BL`) و SCBA در تعمیرات.",
            ],
            "reference_unit_spec": "101",
        }

    if best_key == "101_AMINE":
        return {
            "matched_unit": "101",
            "process_title_fa": "واحد ۱۰۱ — شیرین‌سازی گاز با محلول آمین MDEA (جذب H2S/CO2 و احیا)",
            "process_title_en": "Unit 101 — Acid Gas Removal / MDEA Amine Sweetening & Regeneration",
            "what_is_happening_fa": (
                "در این فرایند، گاز ترش پس از جداسازی اولیه وارد برج جذب آمین `101-C-101` (۳۴ سینی، فشار طراحی `82 barg`) شده و در تماس غیرهم‌جهت با محلول MDEA سبک (Lean Amine)، گازهای اسیدی H2S و CO2 جذب می‌شوند. "
                "در بالای برج، بخش شستشوی آبی (Water Wash با پمپ‌های `101-P-103A/B`) قطرات آمین را بازیابی کرده و گاز شیرین به واحد ۱۰۴ (نم‌زدایی) می‌رود. آمین غنی (Rich Amine) از کف برج به درام فلاش `101-D-103` (`8 bara`) و سپس برج احیا `101-C-102` (`2.4 bara`) فرستاده می‌شود تا گاز اسیدی جدا شده و به واحد ۱۰۸ (گوگردسازی) ارسال گردد."
            ),
            "what_is_happening_en": (
                "Sour gas enters Amine Absorber 101-C-101 (34 trays, 82 barg design) where H2S and CO2 are absorbed by Lean MDEA, followed by top Water Wash (101-P-103A/B) before exporting sweet gas to Unit 104. "
                "Rich amine lets down to 8 bara Flash Drum 101-D-103 and is thermally regenerated in 101-C-102 sending acid gas to Unit 108 SRU."
            ),
            "hazards_fa": [
                "خطر فاجعه‌بار Gas Blowby (عبور گاز ترش `66 bara` از کف `101-C-101` به درام فلاش کم‌فشار `101-D-103` با فشار `8 bara`) هنگام از دست رفتن سطح مایع (`LALL`).",
                "فومینگ (Foaming) در برج جذب در اثر ورود میعانات هیدروکربنی و انتقال آمین (Carryover) به بسترهای غربال مولکولی واحد ۱۰۴.",
                "رهایش گاز اسیدی غلیظ H2S در بخش احیا/بالاسری و خطر مسمومیت کشنده و خوردگی شدید آمین داغ.",
                "تخریب حرارتی MDEA در صورت افزایش بیش‌ازحد دمای ری‌بویلر (`>135°C`) و برگشت جریان گاز پرفشار به مخزن آمین `101-T-101`.",
            ],
            "recommendations_fa": [
                "تست SIL دوره‌ای شیر قطع `101-SDV-0030` روی `LALL` کف برج جذب و کنترل ظرفیت PSV درام فلاش `101-D-103`.",
                "پایش مداوم اختلاف فشار برج (`PDT`) و نگهداری پکیج تزریق ضدفوم (`101-U-101`) و فیلتراسیون کربنی (`101-U-102`).",
                "بازرسی شیر یک‌طرفه دیسشارژ پمپ‌های پرفشار `101-P-101A/B` و `101-SDV-0029` علیه Reverse Flow.",
            ],
            "reference_unit_spec": "101",
        }

    if best_key == "102":
        return {
            "matched_unit": "102",
            "process_title_fa": "واحد ۱۰۲ — احیا، ذخیره‌سازی و تزریق پرفشار مونو اتیلن گلایکول (MEG Regeneration & 200 bara Injection)",
            "process_title_en": "Unit 102 — MEG Regeneration, Storage & 200 bara Offshore Injection",
            "what_is_happening_fa": (
                "در این نقشه، آب گلایکولی (Rich MEG شامل ~84% آب و ~15% MEG به‌همراه H2S و میعانات) دریافت، فلاش و در ۶ پکیج احیا (`102-U-101..601` شامل برج تقطیر `102-C-x01` و ری‌بویلر بخاری `102-D-x02`) آب‌گیری می‌شود. "
                "آب ترش جداشده به واحد ۱۰۹ می‌رود و MEG احیاشده (~70 wt%) در مخازن سقف‌ثابت `102-T-101A/B` (تحت پوشش N2 با `PCV`, `PRV -5/+25 mbar`, `GH`) ذخیره و توسط پمپ‌های تزریق پرفشار `102-P-102A/B/C` در فشار `200 bara` برای جلوگیری از تشکیل هیدرات به سکوهای دریایی SPD10/11 و واحد ۱۰۰ تزریق می‌شود."
            ),
            "what_is_happening_en": (
                "Rich glycolated water (84% H2O, 15% MEG + H2S/HC) is flashed and distilled in 6 parallel MEG regeneration packages (Still Columns + LP steam reboilers). "
                "Sour water goes to Unit 109 while regenerated Lean MEG is stored in N2-blanketed tanks 102-T-101A/B and pumped at 200 bara via 102-P-102A/B/C to offshore platforms SPD10/SPD11 and Unit 100."
            ),
            "hazards_fa": [
                "خطر فشار فوق‌العاده بالا (`200 bara`) در مسیر دیسشارژ پمپ‌های تزریق `102-P-102A/B/C` (پارگی خط یا Jet Release در Blocked Discharge).",
                "خطر مچاله‌شدن (Vacuum Collapse) یا افزایش فشار مخازن سقف‌ثابت `102-T-101A/B` (محدوده بسیار حساس `-5/+25 mbar`) در صورت خرابی `PCV`/`PRV` یا گرفتگی شعله‌گیر `GH`.",
                "خطر گاز سمی H2S در گلایکول غنی، آب ترش خروجی و خطوط فلر ترش `FS9/FS10`.",
                "تخریب حرارتی MEG و رسوب نمک در ری‌بویلر در صورت دمای بالا (`>140°C`).",
            ],
            "recommendations_fa": [
                "بازرسی منظم شیرهای تنفسی `PRV (-5/+25 mbar)`، شعله‌گیرها (`GH`) و رگولاتور نیتروژن مخازن `102-T-101A/B`.",
                "تست دوره‌ای تریپ `PAHH` و شیر اطمینان `250 barg` در دیسشارژ پمپ‌های `102-P-102A/B/C` و چک‌ولو علیه برگشت جریان از خط دریایی.",
                "کنترل دقیق دمای ری‌بویلر (`TAHH`) و تزریق پایدار کنترل pH (MDEA) و بازدارنده خوردگی (`102-U-102/103`).",
            ],
            "reference_unit_spec": "102",
        }

    if best_key == "104":
        return {
            "matched_unit": "104",
            "process_title_fa": "واحد ۱۰۴ — سرمایش گاز مرطوب، نم‌زدایی با غربال مولکولی و حذف جیوه (Dehydration & Mercury Guard)",
            "process_title_en": "Unit 104 — Wet Gas Chilling, Molecular Sieve Dehydration & Mercury Guard",
            "what_is_happening_fa": (
                "در این فرایند، گاز شیرین مرطوب از واحد ۱۰۱ (`65 bara, 45°C`) در مبدل `104-E-101` و چیلر پروپانی `104-E-102` تا `22°C` خنک شده و آب و میعانات آن در سپراتور `104-D-101` جدا می‌شود. "
                "سپس گاز وارد ۳ بستر غربال مولکولی `104-R-101A/B/C` (۲ بستر در جذب و ۱ بستر در احیا با گاز داغ `280°C` از کوره `104-H-101` و سوئیچینگ خودکار شیرهای Orbit `KV`) شده تا رطوبت به کمتر از `0.1 ppmv` برسد. در نهایت گاز پس از فیلتر `104-F-101` و هیتر `104-E-103` وارد راکتور حذف جیوه `104-R-102` و فیلتر `104-F-102` شده و به واحد کرایوژنیک ۱۰۵ می‌رود."
            ),
            "what_is_happening_en": (
                "Sweet wet gas from Unit 101 is chilled to 22°C in 104-E-101/102, separated in 104-D-101, and dried to <0.1 ppmv H2O in cyclic Molecular Sieve Driers 104-R-101A/B/C (switched by Orbit KV valves, regenerated at 280°C via furnace 104-H-101), then treated in Mercury Guard Reactor 104-R-102 before Unit 105."
            ),
            "hazards_fa": [
                "خطر نفوذ جیوه (Hg Breakthrough) در صورت اشباع یا بای‌پس `104-R-102` که موجب تردی فلز مایع (Liquid Metal Embrittlement) و تخریب فاجعه‌بار کلدباکس آلومینیومی `105-E-101` می‌شود!",
                "خطر نفوذ رطوبت (`>0.1 ppmv H2O`) به واحد ۱۰۵ و یخ‌زدگی/انسداد کانال‌های کلدباکس در دمای `-87°C`.",
                "خطر پارگی تیوب کوره احیا `104-H-101` (`280°C` و `61 bara`)، نشت شیرهای ترتیبی `KV` یا شوک فشار معکوس هنگام تعویض بسترها.",
                "خطر تشکیل هیدرات گازی در چیلر `104-E-102` در صورت افت بیش‌ازحد دما یا قطع تزریق متانول (`ME`).",
            ],
            "recommendations_fa": [
                "ممنوعیت مطلق بای‌پس راکتور جیوه‌زدایی `104-R-102` و پایش مستمر آنالایزر آنلاین جیوه و رطوبت (`104-AI-0033A/B/C`).",
                "تست آب‌بندی کامل (`TSO`) و منطق اینترلاک شیرهای ترتیبی `KV` (Orbit Valves) برای جلوگیری از اختلاط گاز احیا داغ و گاز اصلی.",
                "تست منظم اینترلاک `TAHH` کوره احیا `104-H-101` و اطمینان از آماده به‌کار بودن پکیج تزریق متانول (`104-U-101`).",
            ],
            "reference_unit_spec": "104",
        }

    if best_key == "105":
        return {
            "matched_unit": "105",
            "process_title_fa": "واحد ۱۰۵ — بازیافت کرایوژنیک اتان و NGL (Cold Box + توربواکسپندر + دی‌متانایزر/دی‌اتانایزر)",
            "process_title_en": "Unit 105 — Cryogenic Ethane & NGL Recovery (Cold Box, Turbo-Expander, Demethanizer/Deethanizer)",
            "what_is_happening_fa": (
                "در این فرایند کرایوژنیک، گاز خشک و بدون جیوه از واحد ۱۰۴ (`61.5 bara, 27.7°C`) وارد مبدل آلومینیومی Cold Box (`105-E-101` با ظرفیت `36.1 MW`، پرشده با پرلیت و نیتروژن) شده و تا `-35°C` سرد می‌شود. "
                "بخار جداشده در `105-D-101` از طریق **توربواکسپندر `105-X-101`** (`60.5 → 30.4 bara`, `-66.5°C`) منبسط و به برج دی‌متانایزر `105-C-101` (`-87°C` بالاسری) وارد می‌شود. گاز سبک بالاسری (`93.3% CH4`) پس از بازیابی سرما، توسط کمپرسور هم‌محور `105-K-101` (دارای `UCP 105-XK-101` و Anti-Surge) به واحد ۱۰۶ صادر می‌شود. مایعات `C2+` کف دی‌متانایزر در برج دی‌اتانایزر `105-C-102` به برش اتان (`91.8% C2` به واحد ۱۱۶) و `C3+` (به واحد ۱۰۷) تفکیک می‌شوند."
            ),
            "what_is_happening_en": (
                "Dry Hg-free gas (61.5 bara) is chilled to -35°C in 36.1 MW Brazed Aluminum Cold Box 105-E-101, flashed in 105-D-101, and expanded through Turbo-Expander 105-X-101 (-66.5°C, 30.4 bara) into Demethanizer 105-C-101 (-87°C top). "
                "Overhead Sales Gas (93.3% CH4) is re-warmed and compressed by coupled compressor 105-K-101 to Unit 106, while bottom C2+ liquids are split in Deethanizer 105-C-102 into Ethane Cut (Unit 116) and C3+ NGL (Unit 107)."
            ),
            "hazards_fa": [
                "خطر شکست ترد (Brittle Fracture) در لوله‌کشی فولاد کربنی پایین‌دست (مثل خروجی `105-K-101`) در صورت ورود گاز/مایع کرایوژنیک (`-87°C`).",
                "خطر نشت گاز هیدروکربنی از هسته آلومینیومی Cold Box `105-E-101` به داخل محفظه پرلیت و احتمال انفجار محفظه (پایش با `GD-5406`).",
                "خطر شوک حرارتی، یخ‌زدگی CO2 در بالای دی‌متانایزر یا یخ‌زدگی آب در کانال‌های باریک Cold Box.",
                "خطر Overspeed توربواکسپندر `105-X-101` یا Surge کمپرسور `105-K-101` و نوسان فشار هنگام انتقال به مد JT Upset (`PV-0041C/D`).",
            ],
            "recommendations_fa": [
                "تست مستمر دتکتور گاز `GD-5406` روی ونت پرلیت Cold Box و حفظ فشار مثبت نیتروژن (`N2 Purge`) در محفظه.",
                "تست دوره‌ای منطق رأی‌گیری `2oo3` روی `PT-0041A/B/C` و عملکرد سریع شیرهای بای‌پس JT (`PV-0041C/D`) هنگام تریپ اکسپندر.",
                "تایید اینترلاک دمای پایین (`TALL`) جهت قطع `ESDV-0055` و حفاظت خطوط فولاد کربنی صادراتی از سرمای کرایوژنیک.",
                "رعایت نرخ گرمایش/سرمایش کنترل‌شده Cold Box و آماده به‌کار نگه‌داشتن تزریق متانول (`ME`) برای رفع انسداد یخی.",
            ],
            "reference_unit_spec": "105",
        }

    # Generic P&ID Process Inference (for ANY external / non-South-Pars drawing uploaded!)
    eq_classes = {e["dexpi_class"] for e in extracted["equipment"]}
    v_syms = {v["symbol"] for v in extracted["safety_valves"]}
    svcs = {s["code"] for s in extracted["services"]}
    is_sour = any(s.get("sour") for s in extracted["services"]) or "SOUR" in corpus or "H2S" in corpus
    is_cryo = any(s.get("cryogenic") for s in extracted["services"]) or any(t < 0 for t in extracted["temperatures"])
    max_p = max(extracted["pressures"]) if extracted["pressures"] else None

    process_parts_fa = []
    if "Column" in eq_classes:
        process_parts_fa.append("تفکیک/جذب یا تقطیر در برج فرایندی")
    if "Drum" in eq_classes:
        process_parts_fa.append("جداسازی فاز گاز و مایع در درام/سپراتور")
    if "HeatExchanger" in eq_classes or "AirCooler" in eq_classes:
        process_parts_fa.append("تبادل حرارتی (گرمایش، سرمایش یا چگالش)")
    if "Reactor" in eq_classes:
        process_parts_fa.append("واکنش کاتالیستی یا جذب سطحی در راکتور/بستر")
    if "Pump" in eq_classes or "Compressor" in eq_classes:
        process_parts_fa.append("افزایش فشار و انتقال سیال با پمپ/کمپرسور")
    if "FiredHeater" in eq_classes:
        process_parts_fa.append("گرمایش مستقیم در کوره/بویلر")
    if not process_parts_fa:
        process_parts_fa.append("فرایند انتقال، کنترل و حفاظت ایمنی سیالات صنعتی (P&ID)")

    summary_fa = (
        f"بر اساس نمادها و تگ‌های شناسایی‌شده روی نقشه، این شیت مربوط به عملیات **{'، '.join(process_parts_fa)}** است. "
        f"تعداد {len(extracted['equipment'])} تجهیز، {len(extracted['safety_valves'])} شیر ایمنی/کنترلی ({', '.join(sorted(v_syms)) or '—'})، "
        f"{len(extracted['instruments'])} ابزاردقیق و {len(extracted['interlocks'])} لایه اینترلاک ایمنی تشخیص داده شدند."
    )
    hazards_fa = []
    if is_sour:
        hazards_fa.append("وجود سیال ترش/سمی (H2S): خطر مسمومیت کشنده، خوردگی اسیدی و نیاز به ایزولاسیون DBB + SCBA.")
    if is_cryo:
        hazards_fa.append("شرایط دمای زیر صفر / کرایوژنیک: خطر شکست ترد فلزات (Brittle Fracture) و تشکیل هیدرات/یخ.")
    if max_p and max_p >= 20:
        hazards_fa.append(f"فشار کاری/طراحی بالا (تا {max_p} bar): خطر رهایش پرانرژی، Jet Fire و Overpressure در حالت Blocked Outlet.")
    if "PSV" not in v_syms and "PRV" not in v_syms:
        hazards_fa.append("شیر اطمینان فشار (PSV/PRV) روی این بخش به‌وضوح دیده نشد؛ بررسی حفاظت Overpressure در شیت متصل الزامی است.")
    if "ESDV" not in v_syms and "SDV" not in v_syms:
        hazards_fa.append("شیر قطع اضطراری (ESDV/SDV) شناسایی نشد؛ ارزیابی نیاز به ایزولاسیون اضطراری (SIS/ESD) توصیه می‌شود.")
    hazards_fa.append("خطر نوسان جریان/سطح/دما ناشی از خرابی حلقه‌های کنترلی و خطای اپراتوری در سوئیچینگ شیرها.")

    recs_fa = [
        "بازبینی کامل کفایت شیرهای اطمینان (PSV/PRV) و اطمینان از قفل سربی باز (CSO) در مسیرهای رلیف.",
        "انجام مطالعه HAZOP کامل (در تب HAZOP همین سامانه) و تست دوره‌ای اینترلاک‌های ESD/SD و آلارم‌های LAHH/LALL/PAHH.",
        "استفاده از طرح ایزولاسیون LOTO و بلیندینگ (تب Isolation Plan) پیش از هرگونه عملیات تعمیراتی یا بازکردن فلنج.",
    ]

    return {
        "matched_unit": "CUSTOM",
        "process_title_fa": f"تحلیل خودکار P&ID — {' + '.join(process_parts_fa[:2])}",
        "process_title_en": "Automated P&ID Process & Safety Analysis",
        "what_is_happening_fa": summary_fa,
        "what_is_happening_en": f"Detected {len(extracted['equipment'])} equipment items, {len(extracted['safety_valves'])} safety/control valves, and {len(extracted['instruments'])} instruments.",
        "hazards_fa": hazards_fa,
        "recommendations_fa": recs_fa,
        "reference_unit_spec": None,
    }


def _annotate_drawing(
    rgb: np.ndarray,
    cv_geom: dict[str, list[dict[str, int]]],
    extracted: dict[str, Any],
) -> str:
    """
    Draw color-coded bounding boxes and crisp labels onto the uploaded P&ID image
    and return a compressed base64 JPEG data URL for display in the web UI.
    """
    canvas = rgb.copy()
    H, W = canvas.shape[:2]
    thick = max(2, int(W / 900))
    font_scale = max(0.55, W / 2600.0)

    # 1. Subtle boxes for CV-detected geometric instrument bubbles (cyan) & equipment (blue)
    for b in cv_geom["instrument_bubbles"][:40]:
        cv2.rectangle(canvas, (b["x"], b["y"]), (b["x"] + b["w"], b["y"] + b["h"]), (34, 211, 238), max(1, thick - 1))

    # 2. Strong labeled boxes for OCR-recognized Equipment (Blue), Safety Valves (Red), Interlocks (Purple), Instruments (Teal)
    def draw_labeled(items: list[dict[str, Any]], color: tuple[int, int, int], prefix: str) -> None:
        for it in items:
            bb = it.get("bbox") or {}
            x, y, w, h = bb.get("x", 0), bb.get("y", 0), bb.get("w", 0), bb.get("h", 0)
            if w <= 2 or h <= 2:
                continue
            pad = 6
            x1, y1 = max(0, x - pad), max(0, y - pad)
            x2, y2 = min(W - 1, x + w + pad), min(H - 1, y + h + pad)
            cv2.rectangle(canvas, (x1, y1), (x2, y2), color, thick + 1)
            label = f"{prefix}:{it['tag']}"[:24]
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 2)
            ly = max(th + 6, y1 - 4)
            cv2.rectangle(canvas, (x1, ly - th - 6), (min(W - 1, x1 + tw + 8), ly + 2), color, -1)
            cv2.putText(canvas, label, (x1 + 4, ly - 2), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), 2, cv2.LINE_AA)

    draw_labeled(extracted["equipment"], (37, 99, 235), "EQ")
    draw_labeled(extracted["safety_valves"], (220, 38, 38), "SAFE")
    draw_labeled(extracted["interlocks"], (147, 51, 234), "SIS")
    draw_labeled(extracted["instruments"][:25], (13, 148, 136), "INST")

    # Resize annotated preview to crisp 1600px max width for fast browser rendering
    if W > 1600:
        nh = int(H * (1600.0 / W))
        canvas = cv2.resize(canvas, (1600, nh), interpolation=cv2.INTER_AREA)

    pil_img = Image.fromarray(canvas)
    buf = io.BytesIO()
    pil_img.save(buf, format="JPEG", quality=86)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def _call_vision_llm_if_enabled(
    rgb: np.ndarray,
    extracted: dict[str, Any],
    filename: str,
    cfg: LLMConfig,
) -> tuple[dict[str, Any] | None, str]:
    """If Live LLM mode is active, send the P&ID image + OCR anchors to a Multimodal Vision LLM."""
    if not cfg.is_live_enabled():
        return None, "offline_cv_ocr_legend_engine"

    try:
        from openai import OpenAI

        H, W = rgb.shape[:2]
        if W > 1500:
            small = cv2.resize(rgb, (1500, int(H * 1500.0 / W)), interpolation=cv2.INTER_AREA)
        else:
            small = rgb
        buf = io.BytesIO()
        Image.fromarray(small).save(buf, format="JPEG", quality=85)
        img_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

        api_key = cfg.api_key or os.getenv("OPENAI_API_KEY") or "ollama"
        base_url = cfg.base_url or os.getenv("OPENAI_BASE_URL") or None
        model = cfg.model or os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
        client = OpenAI(api_key=api_key, base_url=base_url, timeout=60.0)

        lang_instr = "Respond in Persian (Farsi) with exact English P&ID tags and engineering terms." if cfg.language == "fa" else "Respond in English."
        sys_prompt = (
            "You are an expert Process Safety & P&ID Engineer specializing in ISO-10628, ISA-5.1, and DEXPI. "
            f"{lang_instr} Examine the uploaded P&ID drawing and OCR hints, and return ONLY valid JSON:\n"
            "{\n"
            '  "process_title": "...",\n'
            '  "what_is_happening": "detailed explanation of the process shown on this drawing",\n'
            '  "detected_symbols": [{"tag": "...", "category": "Equipment|Safety Valve|SIS Interlock|Instrumentation|Line", "meaning": "...", "safety_role": "..."}],\n'
            '  "hazards": ["hazard 1...", "hazard 2..."],\n'
            '  "recommendations": ["rec 1...", "rec 2..."]\n'
            "}"
        )

        hints = {
            "filename": filename,
            "ocr_equipment": [e["tag"] for e in extracted["equipment"]],
            "ocr_safety_valves": [v["tag"] for v in extracted["safety_valves"]],
            "ocr_interlocks": [i["tag"] for i in extracted["interlocks"]],
            "ocr_instruments": [i["tag"] for i in extracted["instruments"][:20]],
            "ocr_lines": extracted["lines"][:15],
        }

        resp = client.chat.completions.create(
            model=model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": sys_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"Analyze this P&ID drawing. Preliminary CV/OCR hints: {json.dumps(hints, ensure_ascii=False)}"},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}},
                    ],
                },
            ],
        )
        parsed = _extract_json_block(resp.choices[0].message.content or "")
        if parsed:
            return parsed, f"live_vision_llm:{model}"
        return None, f"vision_llm_parse_fallback:{model}"
    except Exception as exc:
        return None, f"vision_llm_fallback:{type(exc).__name__}: {exc}"


def _build_auto_dexpi_from_vision(
    filename: str,
    extracted: dict[str, Any],
    proc_info: dict[str, Any],
) -> tuple[str, DexpiPlantGraph]:
    """
    Automatically synthesize a valid DEXPI 1.3 / Proteus XML 4.1 PlantModel from
    the uploaded drawing so HAZOP, MOC, and Isolation Plans run immediately on it.
    """
    ref_unit = proc_info.get("reference_unit_spec")
    if ref_unit:
        for spec in ALL_UNITS:
            if spec["unit_number"] == ref_unit:
                # Clone and annotate with uploaded drawing source
                cloned = json.loads(json.dumps(spec))
                cloned["unit_name"] = f"{spec['unit_name']} [From Uploaded Drawing: {filename}]"
                cloned["drawings"] = [filename] + list(spec.get("drawings", []))
                tree = build_dexpi_xml(cloned)
                xml_bytes = tree_to_bytes(tree)
                return xml_bytes.decode("utf-8"), parse_dexpi_xml(xml_bytes)

    # Generic DEXPI synthesis from purely detected symbols on an unknown P&ID!
    is_sour = any(s.get("sour") for s in extracted["services"]) or "H2S" in extracted["full_corpus"] or "SOUR" in extracted["full_corpus"]
    is_cryo = any(s.get("cryogenic") for s in extracted["services"]) or any(t < 0 for t in extracted["temperatures"])
    op_p = max(extracted["pressures"]) if extracted["pressures"] else 25.0
    op_t = extracted["temperatures"][0] if extracted["temperatures"] else 40.0

    eq_list: list[dict[str, Any]] = [
        {"id": "FEED_BL", "tag": "FEED-INLET-BL", "class": "PackageUnit", "service": "Process Feed Battery Limit", "node": "Node-1: Uploaded P&ID Process", "op_p": op_p, "op_t": op_t, "fluid": "Process Fluid", "sour": str(is_sour).lower(), "cryogenic": str(is_cryo).lower()}
    ]
    for idx, e in enumerate(extracted["equipment"][:12], 1):
        eq_list.append(
            {
                "id": f"UP_EQ_{idx}",
                "tag": e["tag"],
                "class": e["dexpi_class"],
                "service": f"{e['name_en']} ({e['name_fa']})",
                "node": "Node-1: Uploaded P&ID Process",
                "design_p": round(op_p * 1.25, 1),
                "op_p": op_p,
                "op_t": op_t,
                "fluid": ", ".join(s["code"] for s in extracted["services"][:3]) or "Process Hydrocarbon",
                "sour": str(is_sour).lower(),
                "cryogenic": str(is_cryo).lower(),
            }
        )
    if len(eq_list) == 1:
        eq_list.append(
            {
                "id": "UP_EQ_1",
                "tag": "MAIN-VESSEL-101",
                "class": "Drum",
                "service": "Primary Process Equipment (Detected from Drawing)",
                "node": "Node-1: Uploaded P&ID Process",
                "design_p": round(op_p * 1.25, 1),
                "op_p": op_p,
                "op_t": op_t,
                "fluid": "Process Fluid",
                "sour": str(is_sour).lower(),
                "cryogenic": str(is_cryo).lower(),
            }
        )
    eq_list.append({"id": "PROD_OUT_BL", "tag": "PRODUCT-OUTLET-BL", "class": "PackageUnit", "service": "Downstream Product Battery Limit", "node": "Node-1: Uploaded P&ID Process", "op_p": op_p, "op_t": op_t, "fluid": "Process Product"})
    eq_list.append({"id": "UP_FLARE", "tag": "PLANT-FLARE-HEADER", "class": "PackageUnit", "service": "Safety Relief & Blowdown Flare", "node": "Safety Relief & Flare", "fluid": "Flare Gas"})

    # Chain detected equipment with detected lines & valves
    valves_pool = list(extracted["safety_valves"])
    piping_list: list[dict[str, Any]] = []
    main_chain = [e["id"] for e in eq_list[:-1]]
    for i in range(len(main_chain) - 1):
        line_num = extracted["lines"][i] if i < len(extracted["lines"]) else f'8"-G.900.100{i+1:02d}-F01-N'
        comps = []
        if i < len(valves_pool):
            v = valves_pool[i]
            comps.append(
                {
                    "id": f"UP_V_{i+1}",
                    "tag": v["tag"],
                    "class": v["dexpi_class"],
                    "subtype": v["name_en"],
                    "fail_pos": "FO" if v["symbol"] == "BDV" else "FC",
                    "tso": "true" if v["symbol"] in ("ESDV", "SDV", "BDV", "KV") else "false",
                    "isolation_boundary": "true",
                }
            )
        piping_list.append(
            {
                "id": f"UP_P_{i+1}",
                "line_number": line_num,
                "fluid_code": "G",
                "piping_class": "F01",
                "size": "8",
                "op_p": op_p,
                "op_t": op_t,
                "sour": str(is_sour).lower(),
                "node": "Node-1: Uploaded P&ID Process",
                "from_id": main_chain[i],
                "to_id": main_chain[i + 1],
                "description": f"Inferred process connection from uploaded drawing {filename}",
                "components": comps,
            }
        )

    # Add flare relief edge from primary equipment
    relief_comps = [
        {"id": f"UP_RV_{idx}", "tag": v["tag"], "class": v["dexpi_class"], "subtype": v["name_en"], "set_p": round(op_p * 1.25, 1), "car_seal": "CSO"}
        for idx, v in enumerate(valves_pool)
        if v["symbol"] in ("PSV", "PRV", "TSV", "BDV")
    ]
    piping_list.append(
        {
            "id": "UP_P_FLARE",
            "line_number": '6"-FA.900.10099-B01-N',
            "fluid_code": "FA",
            "service_type": "RELIEF_TO_FLARE",
            "piping_class": "B01",
            "size": "6",
            "node": "Node-1: Uploaded P&ID Process",
            "from_id": main_chain[1],
            "to_id": "UP_FLARE",
            "description": "Relief / Blowdown path to Flare",
            "components": relief_comps,
        }
    )

    inst_list = []
    for idx, ins in enumerate(extracted["instruments"][:12], 1):
        inst_list.append(
            {
                "id": f"UP_I_{idx}",
                "tag": ins["tag"],
                "variable": ins["variable"],
                "function": ins["symbol"],
                "alarms": ins["symbol"] if "H" in ins["symbol"] or "L" in ins["symbol"] else "",
                "safety_level": extracted["interlocks"][0]["tag"] if extracted["interlocks"] else "",
                "measures": [main_chain[1]],
                "description": ins["safety_role"],
            }
        )

    unit_spec = {
        "unit_number": "UPLOAD",
        "unit_name": f"Auto-Parsed P&ID ({filename})",
        "trains": "1",
        "description": proc_info["what_is_happening_en"],
        "drawings": [filename],
        "equipment": eq_list,
        "piping": piping_list,
        "instrumentation": inst_list,
    }
    tree = build_dexpi_xml(unit_spec)
    xml_bytes = tree_to_bytes(tree)
    return xml_bytes.decode("utf-8"), parse_dexpi_xml(xml_bytes)


def tree_to_bytes(tree: Any) -> bytes:
    from lxml import etree

    return etree.tostring(tree, pretty_print=True, xml_declaration=True, encoding="UTF-8")


def analyze_pid_drawing(
    file_bytes: bytes,
    filename: str,
    llm_cfg: LLMConfig | None = None,
) -> dict[str, Any]:
    """
    Full End-to-End P&ID Image/PDF Analysis Pipeline:
      Image/PDF -> OpenCV CV Geometry + Stroke-Thickened Tiled OCR (+ Optional Vision LLM)
      -> Annotated Image + Recognized Symbols Catalog + Process Explanation + Hazards + Recommendations
      -> Auto-Synthesized DEXPI Proteus XML + NetworkX Graph ready for HAZOP / MOC / Isolation Plans!
    """
    cfg = llm_cfg or LLMConfig()
    rgb, native_text = _load_drawing_image(file_bytes, filename)
    cv_geom = _detect_cv_geometry(rgb)
    ocr_tokens = _run_tiled_windows_ocr(rgb)
    extracted = _extract_symbols_from_tokens(
        ocr_tokens,
        native_text,
        filename,
        excluded_tables=cv_geom.get("excluded_tables", []),
    )
    proc_info = _match_south_pars_drawing_or_process(extracted, filename)

    # Optional Vision LLM enhancement
    vision_llm_json, vision_engine = _call_vision_llm_if_enabled(rgb, extracted, filename, cfg)

    annotated_data_url = _annotate_drawing(rgb, cv_geom, extracted)
    dexpi_xml, plant_graph = _build_auto_dexpi_from_vision(filename, extracted, proc_info)

    # Build unified recognized symbols list (combining OCR+Legend + matched DEXPI symbols if South Pars sheet)
    recognized_symbols: list[dict[str, Any]] = []
    seen_tags: set[str] = set()

    def push_sym(tag: str, category: str, meaning_fa: str, meaning_en: str, role: str, source: str) -> None:
        if tag in seen_tags:
            return
        seen_tags.add(tag)
        recognized_symbols.append(
            {"tag": tag, "category": category, "meaning_fa": meaning_fa, "meaning_en": meaning_en, "safety_role": role, "source": source}
        )

    for v in extracted["safety_valves"]:
        push_sym(v["tag"], v["category"], v["name_fa"], v["name_en"], v["safety_role"], "CV/OCR + Legend")
    for il in extracted["interlocks"]:
        push_sym(il["tag"], il["category"], il["name_fa"], il["name_en"], il["safety_role"], "CV/OCR + Legend")
    for eq in extracted["equipment"]:
        push_sym(eq["tag"], "Equipment", eq["name_fa"], eq["name_en"], eq["role"], "CV/OCR + Legend")
    for ins in extracted["instruments"]:
        push_sym(ins["tag"], "Instrumentation", ins["name_fa"], ins["symbol"], ins["safety_role"], "CV/OCR + Legend")
    for svc in extracted["services"]:
        push_sym(svc["code"], "Fluid / Flare / Drain", svc["fa"], svc["en"], "کد سیال / فلر / درین طبق Legend 0003", "CV/OCR + Legend")

    # If Vision LLM returned extra symbols, merge them cleanly
    if vision_llm_json and isinstance(vision_llm_json.get("detected_symbols"), list):
        for s in vision_llm_json["detected_symbols"]:
            push_sym(
                str(s.get("tag", "SYM")),
                str(s.get("category", "Symbol")),
                str(s.get("meaning", "")),
                str(s.get("meaning", "")),
                str(s.get("safety_role", "")),
                vision_engine,
            )

    fa = cfg.language == "fa"
    process_title = (
        vision_llm_json.get("process_title")
        if vision_llm_json and vision_llm_json.get("process_title")
        else (proc_info["process_title_fa"] if fa else proc_info["process_title_en"])
    )
    what_is_happening = (
        vision_llm_json.get("what_is_happening")
        if vision_llm_json and vision_llm_json.get("what_is_happening")
        else (proc_info["what_is_happening_fa"] if fa else proc_info["what_is_happening_en"])
    )
    hazards = (
        vision_llm_json.get("hazards")
        if vision_llm_json and isinstance(vision_llm_json.get("hazards"), list) and vision_llm_json["hazards"]
        else proc_info["hazards_fa"]
    )
    recommendations = (
        vision_llm_json.get("recommendations")
        if vision_llm_json and isinstance(vision_llm_json.get("recommendations"), list) and vision_llm_json["recommendations"]
        else proc_info["recommendations_fa"]
    )

    return {
        "filename": filename,
        "engine": vision_engine,
        "image_dimensions": {"width": int(rgb.shape[1]), "height": int(rgb.shape[0])},
        "cv_stats": {
            "ocr_lines": len(ocr_tokens),
            "cv_instrument_bubbles": len(cv_geom["instrument_bubbles"]),
            "cv_safety_hexagons": len(cv_geom["safety_hexagons"]),
            "cv_equipment_shapes": len(cv_geom["major_equipment_boxes"]),
            "recognized_symbols_total": len(recognized_symbols),
            "detected_lines": len(extracted["lines"]),
        },
        "process_title": process_title,
        "what_is_happening": what_is_happening,
        "hazards": hazards,
        "recommendations": recommendations,
        "recognized_symbols": recognized_symbols,
        "detected_lines": extracted["lines"],
        "annotated_image": annotated_data_url,
        "dexpi_xml": dexpi_xml,
        "plant_graph": plant_graph,
    }
