"""
FastAPI Backend for DEXPI AI-Assisted PHA Platform:
  - P&ID Image (PNG/JPG) & PDF Vision Analyzer (Symbol Detection + Process Explanation + Hazards + Recommendations + Auto-DEXPI)
  - DEXPI 1.3 / Proteus XML 4.1 Reader & Interactive Knowledge Graph
  - AI-Assisted HAZOP (IEC 61882) + Excel CSV Export
  - Management of Change (MOC) Graph Impact Analyzer
  - Maintenance Isolation Plan (LOTO & Positive Blinding) Generator
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, PlainTextResponse, Response
from pydantic import BaseModel

from dexpi_generator import generate_all_dexpi_files
from dexpi_parser import DexpiPlantGraph, parse_dexpi_xml
from llm_client import LLMConfig
from pha_engine import (
    STANDARD_GUIDEWORDS,
    export_hazop_csv,
    generate_isolation_plan,
    run_hazop_for_node,
    run_moc_analysis,
)
from pid_vision_analyzer import analyze_pid_drawing

BASE_DIR = Path(__file__).parent
DEXPI_DIR = BASE_DIR / "data" / "dexpi"
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="DEXPI + Vision AI-Assisted HAZOP / MOC / Isolation Platform", version="2.0.0")

# In-memory registry of loaded DEXPI models
PLANT_REGISTRY: dict[str, DexpiPlantGraph] = {}


def ensure_models_loaded() -> None:
    if not DEXPI_DIR.exists() or not list(DEXPI_DIR.glob("*.xml")):
        generate_all_dexpi_files(DEXPI_DIR)
    for xml_file in sorted(DEXPI_DIR.glob("*.xml")):
        key = xml_file.stem
        if key not in PLANT_REGISTRY:
            PLANT_REGISTRY[key] = parse_dexpi_xml(xml_file)


@app.on_event("startup")
def _startup() -> None:
    ensure_models_loaded()


def _get_plant(model_id: str) -> DexpiPlantGraph:
    ensure_models_loaded()
    if model_id not in PLANT_REGISTRY:
        raise HTTPException(status_code=404, detail=f"DEXPI model '{model_id}' not found")
    return PLANT_REGISTRY[model_id]


class LLMSettingsModel(BaseModel):
    mode: str = "auto"
    api_key: str = ""
    base_url: str = ""
    model: str = "gpt-4o-mini"
    language: str = "fa"

    def to_cfg(self) -> LLMConfig:
        return LLMConfig(
            mode=self.mode,
            api_key=self.api_key,
            base_url=self.base_url,
            model=self.model,
            language=self.language,
        )


class HazopRequest(BaseModel):
    model_id: str
    node_name: str = "__ALL__"
    guidewords: list[str] | None = None
    llm: LLMSettingsModel = LLMSettingsModel()


class MocRequest(BaseModel):
    model_id: str
    target_equipment_id: str
    change_type: str
    change_description: str
    proposed_pressure_bara: float | None = None
    proposed_temp_c: float | None = None
    llm: LLMSettingsModel = LLMSettingsModel()


class IsolationRequest(BaseModel):
    model_id: str
    target_equipment_id: str
    work_scope: str = "Internal Inspection / Vessel Entry"
    llm: LLMSettingsModel = LLMSettingsModel()


@app.get("/", response_class=HTMLResponse)
def serve_index() -> str:
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/models")
def list_models() -> dict[str, Any]:
    ensure_models_loaded()
    items = []
    for key, pg in PLANT_REGISTRY.items():
        items.append(
            {
                "id": key,
                "unit_number": pg.metadata.get("UnitNumber", key),
                "unit_name": pg.metadata.get("UnitName", key),
                "description": pg.metadata.get("UnitDescription", ""),
                "stats": {
                    "equipment": len(pg.equipment),
                    "piping": len(pg.piping),
                    "components": len(pg.components),
                    "instrumentation": len(pg.instrumentation),
                },
            }
        )
    return {"models": items, "guidewords": STANDARD_GUIDEWORDS}


@app.get("/api/models/{model_id}")
def get_model_graph(model_id: str) -> dict[str, Any]:
    pg = _get_plant(model_id)
    return pg.to_visualization_json()


@app.get("/api/models/{model_id}/xml", response_class=PlainTextResponse)
def get_model_xml(model_id: str) -> str:
    pg = _get_plant(model_id)
    return pg.raw_xml


@app.post("/api/models/upload")
async def upload_dexpi_xml(file: UploadFile = File(...)) -> dict[str, Any]:
    content = await file.read()
    try:
        pg = parse_dexpi_xml(content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid DEXPI XML: {exc}") from exc

    stem = Path(file.filename or "uploaded_dexpi").stem
    key = f"uploaded_{stem}"
    PLANT_REGISTRY[key] = pg
    return {"id": key, "graph": pg.to_visualization_json()}


@app.post("/api/analyze-drawing")
async def api_analyze_drawing(
    file: UploadFile = File(...),
    mode: str = Form("offline"),
    api_key: str = Form(""),
    base_url: str = Form(""),
    model: str = Form("gpt-4o-mini"),
    language: str = Form("fa"),
) -> dict[str, Any]:
    """
    Upload ANY P&ID / PFD image (PNG/JPG/WEBP) or PDF drawing:
      - Recognizes process & safety symbols (CV + OCR + Legend + optional Vision LLM)
      - Explains what process is happening, its hazards, and safety recommendations
      - Returns annotated P&ID image with color-coded symbol boxes
      - Auto-generates & registers a DEXPI Proteus XML PlantModel for HAZOP / MOC / Isolation!
    """
    ensure_models_loaded()
    content = await file.read()
    fname = file.filename or "uploaded_pid.png"
    ext = Path(fname).suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff", ".pdf"):
        raise HTTPException(status_code=400, detail=f"Unsupported file format '{ext}'. Upload PNG, JPG, or PDF.")

    cfg = LLMConfig(mode=mode, api_key=api_key, base_url=base_url, model=model, language=language)
    try:
        res = analyze_pid_drawing(content, fname, cfg)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Drawing analysis error: {exc}") from exc

    pg: DexpiPlantGraph = res.pop("plant_graph")
    safe_stem = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in Path(fname).stem)[:40]
    model_id = f"vision_{safe_stem}"
    PLANT_REGISTRY[model_id] = pg

    # Save auto-generated DEXPI XML to data/dexpi/generated_uploads
    out_xml_dir = DEXPI_DIR / "from_images"
    out_xml_dir.mkdir(parents=True, exist_ok=True)
    (out_xml_dir / f"{model_id}.xml").write_text(res["dexpi_xml"], encoding="utf-8")

    return {
        "model_id": model_id,
        "graph": pg.to_visualization_json(),
        **res,
    }


@app.post("/api/hazop")
def api_run_hazop(req: HazopRequest) -> dict[str, Any]:
    pg = _get_plant(req.model_id)
    cfg = req.llm.to_cfg()
    nodes = [n["name"] for n in pg.list_nodes()]
    target_nodes = nodes if req.node_name == "__ALL__" else [req.node_name]

    results = []
    for n in target_nodes:
        results.append(run_hazop_for_node(pg, n, req.guidewords, cfg))

    all_rows = [r for res in results for r in res["rows"]]
    return {
        "model_id": req.model_id,
        "unit": pg.metadata.get("UnitNumber", ""),
        "unit_name": pg.metadata.get("UnitName", ""),
        "engine": results[0]["engine"] if results else "offline",
        "node_count": len(results),
        "row_count": len(all_rows),
        "results": results,
    }


@app.post("/api/hazop/csv")
def api_export_hazop_csv(req: HazopRequest) -> Response:
    data = api_run_hazop(req)
    csv_text = export_hazop_csv(data["results"])
    filename = f"HAZOP_{req.model_id}.csv"
    return Response(
        content=csv_text.encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/api/moc")
def api_run_moc(req: MocRequest) -> dict[str, Any]:
    pg = _get_plant(req.model_id)
    return run_moc_analysis(
        plant=pg,
        target_equipment_id=req.target_equipment_id,
        change_type=req.change_type,
        change_description=req.change_description,
        proposed_pressure_bara=req.proposed_pressure_bara,
        proposed_temp_c=req.proposed_temp_c,
        llm_cfg=req.llm.to_cfg(),
    )


@app.post("/api/isolation")
def api_run_isolation(req: IsolationRequest) -> dict[str, Any]:
    pg = _get_plant(req.model_id)
    return generate_isolation_plan(
        plant=pg,
        target_equipment_id=req.target_equipment_id,
        work_scope=req.work_scope,
        llm_cfg=req.llm.to_cfg(),
    )


if __name__ == "__main__":
    import uvicorn

    ensure_models_loaded()
    uvicorn.run(app, host="127.0.0.1", port=8050)
