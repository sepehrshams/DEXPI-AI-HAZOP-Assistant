"""
CLI Runner for DEXPI AI-Assisted HAZOP, MOC, and Maintenance Isolation Plans.

Generates all South Pars Phases 9 & 10 DEXPI Proteus XML models, parses them
into NetworkX graphs, runs HAZOP / MOC / Maintenance Isolation Plans, and saves
exportable CSV and JSON reports under outputs/.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from dexpi_generator import generate_all_dexpi_files
from dexpi_parser import parse_dexpi_xml
from llm_client import LLMConfig
from pha_engine import (
    export_hazop_csv,
    generate_isolation_plan,
    run_hazop_for_node,
    run_moc_analysis,
)

BASE_DIR = Path(__file__).parent
DEXPI_DIR = BASE_DIR / "data" / "dexpi"
OUT_DIR = BASE_DIR / "outputs"


def main() -> None:
    parser = argparse.ArgumentParser(description="DEXPI + LLM AI-Assisted PHA Pipeline (HAZOP, MOC, Isolation)")
    parser.add_argument("--unit", default="all", choices=["all", "101", "102", "104", "105"], help="Unit to analyze")
    parser.add_argument("--lang", default="fa", choices=["fa", "en"], help="Report language")
    parser.add_argument("--mode", default="offline", choices=["offline", "live", "auto"], help="LLM execution mode")
    args = parser.parse_args()

    xml_files = generate_all_dexpi_files(DEXPI_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cfg = LLMConfig(mode=args.mode, language=args.lang)

    target_files = xml_files if args.unit == "all" else [f for f in xml_files if f"unit_{args.unit}_" in f.name]

    sample_moc_cases = {
        "101": ("EQ_101_D101", "Pressure Increase", "Increase 101-D-101 operating pressure to 79 bara", 79.0, 35.0),
        "102": ("EQ_102_P102", "Discharge Pressure Increase", "Increase 102-P-102 MEG injection pressure to 240 bara", 240.0, 75.0),
        "104": ("EQ_104_R102", "Temporary Bypass", "Temporary bypass of Mercury Guard Reactor 104-R-102 during adsorbent changeout", 62.0, 28.0),
        "105": ("EQ_105_K101", "Low Temp Excursion", "Reduce 105-K-101 suction temp to -15 degC", 34.0, -15.0),
    }
    sample_iso_targets = {
        "101": ("EQ_101_D101", "Internal Inspection / Vessel Entry"),
        "102": ("EQ_102_T101", "Internal Tank Cleaning & Coating"),
        "104": ("EQ_104_R101A", "Molecular Sieve Adsorbent Replacement"),
        "105": ("EQ_105_E101", "Cold Box Warm-Up & Valve Maintenance"),
    }

    for xf in target_files:
        pg = parse_dexpi_xml(xf)
        u_num = pg.metadata.get("UnitNumber", xf.stem)
        print(f"\n=== Unit {u_num}: {pg.metadata.get('UnitName')} ===")
        print(f"    Parsed DEXPI XML -> Equipment: {len(pg.equipment)}, Piping: {len(pg.piping)}, Components: {len(pg.components)}, Instruments: {len(pg.instrumentation)}")

        # 1. Full-unit HAZOP
        hazop_nodes = [run_hazop_for_node(pg, n["name"], llm_cfg=cfg) for n in pg.list_nodes()]
        total_rows = sum(len(r["rows"]) for r in hazop_nodes)
        csv_path = OUT_DIR / f"HAZOP_Unit_{u_num}.csv"
        csv_path.write_text(export_hazop_csv(hazop_nodes), encoding="utf-8")
        print(f"    [HAZOP] {len(hazop_nodes)} nodes, {total_rows} deviation rows -> {csv_path.name}")

        # 2. Sample MOC
        if u_num in sample_moc_cases:
            eq_id, ctype, cdesc, pp, pt = sample_moc_cases[u_num]
            moc_res = run_moc_analysis(pg, eq_id, ctype, cdesc, pp, pt, llm_cfg=cfg)
            safe_tag = moc_res["target_tag"].replace("/", "_")
            moc_path = OUT_DIR / f"MOC_Unit_{u_num}_{safe_tag}.json"
            moc_path.write_text(json.dumps(moc_res, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"    [MOC]   {moc_res['target_tag']} -> Risk={moc_res['overall_risk_level']} ({len(moc_res['impacted_areas'])} findings) -> {moc_path.name}")

        # 3. Sample Isolation Plan
        if u_num in sample_iso_targets:
            eq_id, scope = sample_iso_targets[u_num]
            iso_res = generate_isolation_plan(pg, eq_id, scope, llm_cfg=cfg)
            iso_path = OUT_DIR / f"Isolation_Unit_{u_num}_{iso_res['target_tag'].replace('/', '_')}.json"
            iso_path.write_text(json.dumps(iso_res, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"    [LOTO]  {iso_res['target_tag']} -> {len(iso_res['boundary_isolation_points'])} boundary points, {len(iso_res['isolation_steps'])} steps -> {iso_path.name}")


if __name__ == "__main__":
    main()
