"""
AI-Assisted Process Hazard Analysis (PHA) Engine powered by DEXPI P&ID Graphs.

Implements the three industrial AI safety workflows:
  1. HAZOP Study (IEC 61882) — Node-by-Node Deviation Analysis with Auto-Extracted Safeguards
  2. MOC (Management of Change) — Graph-Propagated Safety Impact Assessment
  3. Maintenance Isolation Plan (LOTO & Positive Blinding) — Automated Boundary Valve & Purge Plan
"""

from __future__ import annotations

import csv
import io
from typing import Any

from dexpi_parser import DexpiPlantGraph
from llm_client import LLMConfig, call_llm_json

STANDARD_GUIDEWORDS = [
    "No / Less Flow",
    "More Flow",
    "Reverse Flow",
    "High Pressure",
    "Low Pressure",
    "High Temperature",
    "Low Temperature",
    "High Level",
    "Low Level",
    "Composition / Contamination",
]


def _risk_band(severity: int, likelihood: int) -> str:
    score = severity * likelihood
    if score >= 15 or severity == 5 and likelihood >= 3:
        return "CRITICAL"
    if score >= 10:
        return "HIGH"
    if score >= 5:
        return "MEDIUM"
    return "LOW"


def _fmt_safeguards(node_ctx: dict[str, Any], keywords: tuple[str, ...] | None = None) -> list[str]:
    """Extract real safeguard tags from the DEXPI node context."""
    found: list[str] = []
    for p in node_ctx.get("piping_segments", []):
        for c in p.get("inline_components", []):
            tag = c["tag"]
            cls = c.get("class", "")
            sub = c.get("subtype", "")
            il = c.get("interlock", "")
            sp = c.get("set_p_barg")
            label = f"{tag} ({sub or cls}"
            if sp is not None:
                label += f", Set={sp} barg"
            if il:
                label += f", {il}"
            if c.get("fail_pos"):
                label += f", {c['fail_pos']}"
            label += ")"
            if keywords is None or any(k.lower() in (tag + " " + sub + " " + cls).lower() for k in keywords):
                found.append(label)

    for inst in node_ctx.get("instrumentation_and_interlocks", []):
        tag = inst["tag"]
        fn = inst.get("function", "")
        al = inst.get("alarms", "")
        sl = inst.get("safety_level", "")
        var = inst.get("variable", "")
        desc = inst.get("description", "")
        label = f"{tag} [{fn}"
        if al:
            label += f", {al}"
        if sl:
            label += f", {sl}"
        label += "]"
        if keywords is None or any(k.lower() in (tag + " " + var + " " + fn + " " + desc).lower() for k in keywords):
            found.append(label)

    # Deduplicate preserving order
    return list(dict.fromkeys(found))


# ==============================================================================
# 1. AI-ASSISTED HAZOP ENGINE (IEC 61882)
# ==============================================================================

HAZOP_SYSTEM_PROMPT = """You are a Senior Process Safety Engineer (IEC 61882 HAZOP Facilitator) analyzing an oil & gas processing unit from a parsed DEXPI P&ID Knowledge Graph.
Given the JSON representation of a DEXPI HAZOP node (equipment, design/operating P&T, piping lines, inline valves/PSVs/ESDVs/SDVs/BDVs, and instrumentation/interlocks), return ONLY valid JSON matching this schema:
{
  "node_summary": "concise technical summary of the node design intent",
  "rows": [
    {
      "guideword": "e.g., High Pressure",
      "deviation": "specific process deviation",
      "causes": ["cause 1 citing exact equipment/valve tags"],
      "consequences": ["consequence 1 citing exact downstream equipment and hazards (H2S, overpressure, brittle fracture, etc.)"],
      "safeguards": ["ONLY safeguards explicitly present in the DEXPI graph (exact tags)"],
      "severity": 1-5,
      "likelihood": 1-5,
      "recommendations": ["actionable engineering recommendation"]
    }
  ]
}
Cite exact DEXPI tags (equipment, line numbers, PSVs, ESDVs, SDVs, BDVs, transmitters). Do NOT invent non-existent safeguards."""


def run_hazop_for_node(
    plant: DexpiPlantGraph,
    node_name: str,
    guidewords: list[str] | None = None,
    llm_cfg: LLMConfig | None = None,
) -> dict[str, Any]:
    cfg = llm_cfg or LLMConfig()
    ctx = plant.build_llm_context_for_node(node_name)
    selected_gw = guidewords or STANDARD_GUIDEWORDS

    # Try Live LLM if configured
    payload = {
        "language": "Persian explanations with exact English engineering tags/terms" if cfg.language == "fa" else "English",
        "guidewords": selected_gw,
        "dexpi_node_context": ctx,
    }
    llm_json, engine_used = call_llm_json(HAZOP_SYSTEM_PROMPT, payload, cfg)
    if llm_json and isinstance(llm_json.get("rows"), list) and llm_json["rows"]:
        rows = []
        for idx, r in enumerate(llm_json["rows"], 1):
            sev = int(r.get("severity", 3))
            lik = int(r.get("likelihood", 2))
            rows.append(
                {
                    "id": f"HZ-{idx:02d}",
                    "node": node_name,
                    "guideword": r.get("guideword", ""),
                    "deviation": r.get("deviation", ""),
                    "causes": r.get("causes", []),
                    "consequences": r.get("consequences", []),
                    "safeguards": r.get("safeguards", []),
                    "severity": sev,
                    "likelihood": lik,
                    "risk_score": sev * lik,
                    "risk_band": _risk_band(sev, lik),
                    "recommendations": r.get("recommendations", []),
                }
            )
        return {
            "unit": plant.metadata.get("UnitNumber", ""),
            "unit_name": plant.metadata.get("UnitName", ""),
            "node": node_name,
            "node_summary": llm_json.get("node_summary", ""),
            "engine": engine_used,
            "dexpi_context": ctx,
            "rows": rows,
        }

    # Offline DEXPI-Graph-Driven HAZOP Synthesis
    return _offline_hazop_node(plant, ctx, selected_gw, cfg.language, engine_used)


def _offline_hazop_node(
    plant: DexpiPlantGraph,
    ctx: dict[str, Any],
    guidewords: list[str],
    lang: str,
    engine_note: str,
) -> dict[str, Any]:
    eqs = ctx["equipment"]
    pipes = ctx["piping_segments"]
    eq_tags = [e["tag"] for e in eqs]
    main_eq = eqs[0] if eqs else {"tag": "NODE", "service": "", "fluid": "Process Fluid"}
    primary_tags = ", ".join(eq_tags[:4])

    is_sour = any(str(e.get("sour_or_toxic", "false")).lower() == "true" for e in eqs)
    is_cryo = any(str(e.get("cryogenic", "false")).lower() == "true" for e in eqs)
    has_column_or_drum = any(e["class"] in ("Drum", "Column", "StorageTank") for e in eqs)
    has_pump_or_comp = any(e["class"] in ("Pump", "Compressor", "Expander") for e in eqs)
    has_heater_or_hx = any(e["class"] in ("HeatExchanger", "FiredHeater", "AirCooler") for e in eqs)
    has_reactor = any(e["class"] == "Reactor" for e in eqs)

    max_op_p = max([float(e["operating_pressure_bara"]) for e in eqs if isinstance(e.get("operating_pressure_bara"), (int, float))] or [10.0])
    max_des_p = max([float(e["design_pressure_barg"]) for e in eqs if isinstance(e.get("design_pressure_barg"), (int, float))] or [max_op_p * 1.2])
    min_op_t = min([float(e["operating_temp_c"]) for e in eqs if isinstance(e.get("operating_temp_c"), (int, float))] or [25.0])
    max_op_t = max([float(e["operating_temp_c"]) for e in eqs if isinstance(e.get("operating_temp_c"), (int, float))] or [45.0])

    # Specific tag detection for rich South Pars domain accuracy
    all_tags_str = " ".join(eq_tags)
    fa = lang == "fa"

    def _sg(kws: tuple[str, ...]) -> list[str]:
        s = _fmt_safeguards(ctx, kws)
        return s if s else (_fmt_safeguards(ctx)[:3] or ["No dedicated automated safeguard found in DEXPI node — manual operator monitoring only"])

    rows: list[dict[str, Any]] = []
    idx = 0

    def add_row(gw: str, dev: str, causes: list[str], cons: list[str], sgs: list[str], sev: int, lik: int, recs: list[str]) -> None:
        nonlocal idx
        if gw not in guidewords:
            return
        idx += 1
        rows.append(
            {
                "id": f"HZ-{idx:02d}",
                "node": ctx["node_name"],
                "guideword": gw,
                "deviation": dev,
                "causes": causes,
                "consequences": cons,
                "safeguards": sgs,
                "severity": sev,
                "likelihood": lik,
                "risk_score": sev * lik,
                "risk_band": _risk_band(sev, lik),
                "recommendations": recs,
            }
        )

    # 1. No / Less Flow
    add_row(
        "No / Less Flow",
        f"قطع یا کاهش جریان در {primary_tags}" if fa else f"Loss or reduction of process flow through {primary_tags}",
        [
            (f"بسته‌شدن ناخواسته شیرهای قطع/کنترلی بالادست در خطوط {', '.join(p['line_number'] for p in pipes[:2])}" if fa else f"Spurious closure of upstream ESDV/SDV/control valve on {', '.join(p['line_number'] for p in pipes[:2])}"),
            ("تریپ پمپ/کمپرسور یا گرفتگی فیلتر/صافی در بالادست نود" if fa else "Upstream pump/compressor trip or strainer/filter plugging") if has_pump_or_comp or "F-" in all_tags_str else ("قطع خوراک از واحد بالادست" if fa else "Loss of feed from upstream unit"),
        ],
        [
            ("از دست رفتن ظرفیت تولید، افزایش دمای موضعی (Dead-heading پمپ‌ها) یا افت راندمان جداسازی" if fa else "Loss of production throughput, pump dead-heading/overheating, or degraded separation performance"),
            ("در صورت تداوم در واحدهای ترش/کرایوژنیک: نوسان فشار و تریپ زنجیره‌ای واحدهای پایین‌دست" if fa else "Cascading upset/trip in downstream units"),
        ],
        _sg(("FV", "FIC", "SDV", "ESDV", "UCP", "PDI", "KV")),
        3 if not has_pump_or_comp else 4,
        3,
        [
            ("بررسی عملکرد خط حداقل جریان (Minimum Flow Recycle) و آلارم FALL روی پمپ‌ها/کمپرسورها" if fa else "Verify minimum-flow recycle / anti-surge protection and FALL alarm testing"),
            ("تایید وضعیت Fail-Safe شیرهای کنترلی (FC/FO) هنگام قطع هوای ابزاردقیق (IA)" if fa else "Verify fail-safe positions (FC/FO) on instrument air failure"),
        ],
    )

    # 2. More Flow
    if has_column_or_drum or has_pump_or_comp:
        add_row(
            "More Flow",
            f"افزایش بیش از حد دبی به سمت {primary_tags}" if fa else f"Excessive flow rate into {primary_tags}",
            [
                ("بازشدن کامل شیر کنترلی (Fail Open) یا خطای کنترلر دبی/سطح در بالادست" if fa else "Upstream control valve failing fully open or controller malfunction"),
                ("راه‌اندازی همزمان پمپ رزرو (Spare Pump) همراه با پمپ اصلی" if fa else "Simultaneous operation of duty and standby pumps"),
            ],
            [
                ("ایجاد Flooding / Foaming در برج‌ها و سرریز مایع (Liquid Carryover) به تجهیزات پایین‌دست" if fa else "Column flooding/foaming and liquid carryover to downstream compressors/driers/cold box"),
                ("افزایش افت فشار (dP) و ریسک آسیب به سینی‌ها یا فیلترهای کوالسر" if fa else "High differential pressure (dP) and internals/coalescer damage"),
            ],
            _sg(("PDT", "PDI", "LAHH", "LT", "LIC", "FV", "FIC")),
            4 if ("C-101" in all_tags_str or "D-101" in all_tags_str) else 3,
            2,
            [
                ("پایش مداوم اختلاف فشار (PDT) و تزریق به‌موقع ضدفوم (Anti-Foam) در برج‌های جذب/احیا" if fa else "Monitor column dP continuously and maintain anti-foam injection readiness"),
            ],
        )

    # 3. Reverse Flow
    if has_pump_or_comp or max_op_p >= 30.0:
        add_row(
            "Reverse Flow",
            f"برگشت جریان از بخش پرفشار به بخش کم‌فشار ({primary_tags})" if fa else f"Backflow from high-pressure downstream system into {primary_tags}",
            [
                ("تریپ ناگهانی پمپ پرفشار یا کمپرسور همزمان با گیرکردن شیر یک‌طرفه (Check Valve) در حالت باز" if fa else "Sudden pump/compressor trip combined with discharge check valve failing to seat"),
                ("افت فشار بالادست هنگام اتصال به شبکه پرفشار (~" + f"{max_op_p:.0f} bara)" if fa else f"Upstream depressurization while tied to {max_op_p:.0f} bara system"),
            ],
            [
                ("فشار بیش از حد (Overpressure) تجهیزات و مخازن کم‌فشار بالادست و احتمال پارگی/نشت گاز ترش یا هیدروکربن" if (fa and is_sour) else ("افزایش فشار مخرب روی بخش مکش و چرخش معکوس روتور پمپ/کمپرسور" if fa else "Overpressurization of low-pressure suction equipment, reverse rotation, and potential loss of containment")),
            ],
            _sg(("CHK", "SDV", "ESDV", "PSV", "UCP")),
            5 if is_sour or max_op_p >= 60 else 4,
            2,
            [
                ("بازرسی دوره‌ای شیرهای یک‌طرفه حیاتی (به‌ویژه چک‌ولوهای کلاس بالا و Mokveld) و تست عملکرد SDV/ESDV" if fa else "Schedule periodic PM/inspection of critical check valves and verify ESDV/SDV closure time"),
            ],
        )

    # 4. High Pressure
    sev_hp = 5 if (is_sour or max_op_p >= 60 or is_cryo) else 4
    add_row(
        "High Pressure",
        f"افزایش فشار بالاتر از فشار کاری ({max_op_p:.1f} bara) به سمت فشار طراحی ({max_des_p:.1f} barg) در {primary_tags}" if fa else f"Overpressure above operating {max_op_p:.1f} bara toward design {max_des_p:.1f} barg in {primary_tags}",
        [
            ("مسدود شدن خروجی (Blocked Outlet) ناشی از بسته‌شدن ناخواسته SDV/ESDV/KV یا شیر دستی پایین‌دست" if fa else "Blocked outlet due to inadvertent closure of downstream SDV/ESDV/KV or block valve"),
            ("عبور گاز پرفشار به سیستم کم‌فشار (Gas Blowby) یا آتش‌سوزی خارجی (External Fire Case)" if fa else "High-pressure gas blowby from upstream or external pool/jet fire"),
            ("قطع سیستم خنک‌کاری (Air Cooler / Propane Chiller / Sea Water) و تجمع بخار" if fa else "Loss of cooling/condensation (Air Cooler / Propane / SW)"),
        ],
        [
            (f"احتمال پارگی ظرف/خط لوله و رهایش فاجعه‌بار {'گاز ترش سمی H2S' if is_sour else 'هیدروکربن پرفشار/کرایوژنیک'}، آتش‌سوزی، انفجار و تلفات جانی" if fa else f"Loss of containment of {'lethal sour H2S gas' if is_sour else 'high-pressure/cryogenic hydrocarbon'}, jet fire, explosion, or toxic dispersion"),
        ],
        _sg(("PSV", "PRV", "BDV", "PAHH", "PT", "PIC", "ESDV", "SDV", "2oo3")),
        sev_hp,
        2,
        [
            ("اطمینان از وضعیت Car Seal Open (CSO) شیرهای ایزوله بالادست/پایین‌دست تمام PSVها و کالیبراسیون دوره‌ای" if fa else "Audit Car Seal Open (CSO) locks on all PSV isolation valves and verify relief sizing for fire & blowby cases"),
            ("تست دوره‌ای حلقه PAHH و زمان بازشدن BDV در سناریوی EDP1" if fa else "Perform proof-testing on PAHH SIS trips and EDP1 BDV opening times"),
        ],
    )

    # 5. Low Pressure
    if any(e["class"] == "StorageTank" for e in eqs) or is_cryo:
        add_row(
            "Low Pressure",
            f"افت فشار / ایجاد خلأ در {primary_tags}" if fa else f"Underpressure / vacuum condition in {primary_tags}",
            [
                ("پمپاژ سریع از مخزن سقف‌ثابت همزمان با خرابی رگولاتور نیتروژن (N2 Blanketing PCV)" if fa else "Rapid pump-out from fixed-roof tank combined with N2 blanketing PCV failure") if any(e["class"] == "StorageTank" for e in eqs) else ("تخلیه اضطراری سریع (Blowdown) و تبخیر آنی مایعات کرایوژنیک" if fa else "Rapid depressurization causing auto-refrigeration"),
            ],
            [
                ("مچاله‌شدن مکانیکی مخزن (Tank Implosion / Vacuum Collapse) و مکش هوا/تشکیل مخلوط انفجاری" if any(e["class"] == "StorageTank" for e in eqs) else "افت شدید دما به زیر دمای طراحی فلز (Auto-refrigeration / Brittle Fracture)") if fa else "Tank vacuum collapse / air ingress or cryogenic auto-refrigeration below MDMT",
            ],
            _sg(("PRV", "PCV", "PT", "TT", "BDV")),
            4,
            2,
            [
                ("بازرسی دوره‌ای شیرهای تنفسی فشار/خلأ (PRV) و شعله‌گیر (Flame Arrestor GH) و اطمینان از تداوم شبکه N2" if fa else "Inspect P/V relief valves (PRV), flame arrestors, and N2 blanketing header reliability"),
            ],
        )

    # 6. High Temperature
    if has_heater_or_hx or has_reactor or max_op_t >= 80:
        add_row(
            "High Temperature",
            f"افزایش بیش از حد دما در {primary_tags} (دمای کاری فعلی تا {max_op_t:.0f}°C)" if fa else f"Excessive temperature excursion in {primary_tags} (operating up to {max_op_t:.0f} degC)",
            [
                ("افزایش سوخت کوره احیا / بازماندن شیر بخار ری‌بویلر (SL Control Valve Fail Open)" if fa else "Excess fuel gas to fired heater or LP steam reboiler control valve failing open"),
                ("قطع جریان سیال خنک‌کن (آب دریا SW، ایرکولر یا مبرد پروپان PR)" if fa else "Loss of cooling medium (Sea Water, Air Cooler fan trip, or Propane refrigerant loss)"),
            ],
            [
                ("تخریب حرارتی حلال (MDEA/MEG)، افزایش شدید خوردگی، یا آسیب به تیوب‌های کوره/بستر غربال مولکولی و عبور از دمای طراحی" if fa else "Thermal degradation of MDEA/MEG solvent, accelerated corrosion, fired tube creep, or design temperature exceedance"),
            ],
            _sg(("TIC", "TAHH", "TT", "TV", "FV", "PSV")),
            4,
            2,
            [
                ("تست اینترلاک دمای بالا (TAHH) روی کوره و ری‌بویلرها و کنترل حداکثر دمای پوسته‌/حلال" if fa else "Proof-test TAHH shutdown interlocks on fired heater and steam reboilers"),
            ],
        )

    # 7. Low Temperature
    if is_cryo or "104-E-102" in all_tags_str or "105-" in all_tags_str:
        add_row(
            "Low Temperature",
            f"افت شدید دما در {primary_tags} (تا {min_op_t:.1f}°C)" if fa else f"Low temperature excursion in {primary_tags} (operating down to {min_op_t:.1f} degC)",
            [
                ("افت فشار ناگهانی روی شیر JT / تریپ توربواکسپندر یا کنترل نامناسب مبرد پروپان" if fa else "Sudden JT expansion, turbo-expander upset, or excessive propane refrigeration"),
                ("ورود گاز/مایع کرایوژنیک (-87°C) به خطوط فولاد کربنی گرم (مانند خروجی کمپرسور 105-K-101)" if fa else "Cryogenic fluid breakthrough into warm carbon steel piping (MDMT violation)"),
            ],
            [
                ("تشکیل هیدرات/یخ و انسداد مبدل‌ها، یخ‌زدگی CO2 در دی‌متانایزر، یا شکست ترد (Brittle Fracture) در لوله‌کشی فولاد کربنی" if fa else "Hydrate/ice plugging, CO2 freeze-out in Demethanizer, or catastrophic brittle fracture of carbon steel piping"),
            ],
            _sg(("TALL", "TT", "TIC", "ESDV", "ME", "GD")),
            5 if is_cryo else 4,
            2,
            [
                ("حفظ آماده‌باش تزریق متانول (ME) و تست اینترلاک TALL برای ایزولاسیون خطوط کربن‌استیل پایین‌دست" if fa else "Maintain Methanol (ME) injection readiness and verify TALL trips protecting warm carbon-steel lines"),
            ],
        )

    # 8. High Level / Low Level
    if has_column_or_drum:
        add_row(
            "High Level",
            f"بالا رفتن بیش از حد سطح مایع در ظروف/برج‌های {primary_tags}" if fa else f"High liquid level in drums/columns ({primary_tags})",
            [
                ("بسته‌شدن یا گرفتگی شیر کنترلی سطح (LV Fail Close) یا تریپ پمپ تخلیه پایین‌دست" if fa else "Level control valve failing closed / plugged, or downstream pump trip"),
                ("ورود لخته مایع (Liquid Slug) از واحد بالادست" if fa else "Upstream liquid slug arrival"),
            ],
            [
                ("سرریز مایع (Carryover) به سمت برج‌ها، غربال مولکولی، کمپرسور یا کلدباکس و آسیب جدی مکانیکی/فرایندی" if fa else "Liquid carryover to downstream columns, molecular sieves, compressors, or Cold Box"),
            ],
            _sg(("LAHH", "LT", "LIC", "LV", "SDV")),
            4,
            3,
            [
                ("تست دوره‌ای ترانسمیترهای مستقل سطح (Standpipe/DP) و عملکرد قطع SD3 روی LAHH" if fa else "Proof-test independent LAHH level trips (SD3) and verify standpipe drains are clear"),
            ],
        )
        add_row(
            "Low Level",
            f"افت شدید سطح مایع (Loss of Liquid Seal) در {primary_tags}" if fa else f"Low liquid level / loss of liquid seal in {primary_tags}",
            [
                ("بازماندن شیر کنترلی سطح (LV Fail Open) یا خطای کالیبراسیون ترانسمیتر سطح (LT)" if fa else "Level control valve failing open or level transmitter drift"),
            ],
            [
                ("عبور گاز پرفشار به سیستم کم‌فشار پایین‌دست (Gas Blowby — مثلاً از 101-C-101 با 66 bar به 101-D-103 با 8 bar) یا کاویتاسیون و آسیب به سیل پمپ‌ها" if fa else "High-pressure gas blowby into low-pressure downstream vessel/drain (e.g., 66 bar to 8 bar) or pump dry-run/seal failure"),
            ],
            _sg(("LALL", "LT", "LIC", "SDV", "PSV")),
            5 if max_op_p >= 30 else 4,
            2,
            [
                ("تایید SIL و تست دوره‌ای شیر قطع LALL (مانند 101-SDV-0010 / 101-SDV-0030) و کفایت PSV ظرف کم‌فشار برای سناریوی Gas Blowby" if fa else "Verify SIL proof-test of LALL SDV isolation and confirm downstream vessel PSV is sized for gas blowby"),
            ],
        )

    # 9. Composition / Contamination
    comp_causes = [
        ("کاهش کارایی جذب H2S/CO2 (واحد ۱۰۱)، اشباع بستر غربال مولکولی یا راکتور جیوه‌زدایی (واحد ۱۰۴)، یا نشت داخلی مبدل/کلدباکس (واحد ۱۰۵)" if fa else "Reduced acid-gas absorption, molecular sieve / mercury guard breakthrough, or internal exchanger/Cold Box tube leak"),
    ]
    if "104-R-102" in all_tags_str:
        comp_cons = ["عبور جیوه (Hg) به واحد ۱۰۵ و بروز تردی فلز مایع (Liquid Metal Embrittlement) و تخریب فاجعه‌بار کلدباکس آلومینیومی 105-E-101!" if fa else "Mercury (Hg) breakthrough into Unit 105 causing catastrophic Liquid Metal Embrittlement (LME) of Aluminum Cold Box 105-E-101!"]
        comp_sev = 5
    elif "104-R-101" in all_tags_str:
        comp_cons = ["عبور رطوبت (>0.1 ppmv H2O) به واحد ۱۰۵، یخ‌زدگی و مسدودشدن مسیرهای ظریف کلدباکس 105-E-101 در دمای -87°C" if fa else "Moisture (>0.1 ppmv H2O) breakthrough causing ice plugging inside Unit 105 Cold Box at -87 degC"]
        comp_sev = 4
    elif "105-E-101" in all_tags_str:
        comp_cons = ["نشت گاز هیدروکربنی از هسته آلومینیومی داخل محفظه پرلیت Cold Box و خطر انفجار محفظه در صورت تجمع گاز" if fa else "Internal aluminum core hydrocarbon leak into Perlite Cold Box casing creating explosion hazard"]
        comp_sev = 5
    elif is_sour:
        comp_cons = ["عبور H2S به گاز شیرین خروجی (خارج از Spec)، خوردگی اسیدی تجهیزات پایین‌دست و خطر مسمومیت پرسنل" if fa else "Off-spec H2S breakthrough to downstream sweet gas units, sour corrosion, and toxic exposure"]
        comp_sev = 5
    else:
        comp_cons = ["خارج شدن محصول از مشخصات (Off-spec)، فومینگ، خوردگی یا افت کیفیت خوراک واحد بعدی" if fa else "Off-spec product composition, foaming, fouling, or downstream upset"]
        comp_sev = 3

    add_row(
        "Composition / Contamination",
        f"تغییر ترکیب شیمیایی / عبور ناخالصی (H2S / H2O / Hg / نشت داخلی) در {primary_tags}" if fa else f"Composition upset / contaminant breakthrough (H2S, H2O, Hg, or internal leak) in {primary_tags}",
        comp_causes,
        comp_cons,
        _sg(("AI", "AE", "GD", "AAH", "AAHH", "ESDV")),
        comp_sev,
        2,
        [
            ("کالیبراسیون منظم آنالایزرهای آنلاین (H2O, Hg, H2S, Gas Detector GD) و نمونه‌برداری دوره‌ای آزمایشگاهی طبق Legend 0009" if fa else "Maintain online analyzer calibration (H2O, Hg, H2S, Cold Box GD) and routine lab sampling per Legend 0009"),
        ],
    )

    node_summary = (
        f"تحلیل HAZOP نود «{ctx['node_name']}» شامل {len(eqs)} تجهیز اصلی ({primary_tags}) با حداکثر فشار کاری {max_op_p:.1f} bara و بازه دمایی {min_op_t:.1f}°C تا {max_op_t:.1f}°C."
        if fa
        else f"HAZOP study for {ctx['node_name']} covering {len(eqs)} equipment items ({primary_tags}), max operating pressure {max_op_p:.1f} bara, temp range {min_op_t:.1f} to {max_op_t:.1f} degC."
    )

    return {
        "unit": plant.metadata.get("UnitNumber", ""),
        "unit_name": plant.metadata.get("UnitName", ""),
        "node": ctx["node_name"],
        "node_summary": node_summary,
        "engine": engine_note,
        "dexpi_context": ctx,
        "rows": rows,
    }


def export_hazop_csv(hazop_results: list[dict[str, Any]]) -> str:
    """Export one or more node HAZOP results to Excel-friendly UTF-8 CSV (with BOM)."""
    buf = io.StringIO()
    buf.write("\ufeff")
    writer = csv.writer(buf)
    writer.writerow(
        ["Unit", "Node", "ID", "Guideword", "Deviation", "Causes", "Consequences", "Existing Safeguards (from DEXPI)", "Severity", "Likelihood", "Risk Score", "Risk Band", "Recommendations"]
    )
    for res in hazop_results:
        for r in res["rows"]:
            writer.writerow(
                [
                    res.get("unit", ""),
                    r["node"],
                    r["id"],
                    r["guideword"],
                    r["deviation"],
                    " | ".join(r["causes"]),
                    " | ".join(r["consequences"]),
                    " | ".join(r["safeguards"]),
                    r["severity"],
                    r["likelihood"],
                    r["risk_score"],
                    r["risk_band"],
                    " | ".join(r["recommendations"]),
                ]
            )
    return buf.getvalue()


# ==============================================================================
# 2. AI-ASSISTED MANAGEMENT OF CHANGE (MOC) ANALYZER
# ==============================================================================

MOC_SYSTEM_PROMPT = """You are a Process Safety Management (PSM) Lead Engineer performing a Management of Change (MOC) safety impact review based on a DEXPI P&ID Knowledge Graph.
Return ONLY valid JSON:
{
  "change_classification": "Temporary | Permanent | Emergency",
  "overall_risk_level": "LOW | MEDIUM | HIGH | CRITICAL",
  "executive_summary": "concise technical assessment",
  "impacted_areas": [
    {"discipline": "Process | Relief/Flare | Materials/Corrosion | SIS/Instrumentation | Operations", "severity": "LOW|MEDIUM|HIGH|CRITICAL", "finding": "...", "affected_tags": ["..."]}
  ],
  "mandatory_actions_before_startup": ["action 1", "action 2"],
  "required_approvals": ["Process Engineer", "HSE / Process Safety Lead", "..."]
}"""


def run_moc_analysis(
    plant: DexpiPlantGraph,
    target_equipment_id: str,
    change_type: str,
    change_description: str,
    proposed_pressure_bara: float | None = None,
    proposed_temp_c: float | None = None,
    llm_cfg: LLMConfig | None = None,
) -> dict[str, Any]:
    cfg = llm_cfg or LLMConfig()
    topo = plant.get_upstream_downstream(target_equipment_id, max_depth=3)
    target = topo["target"]
    safeguards = plant.get_equipment_safeguards(target_equipment_id)

    moc_context = {
        "unit": plant.metadata,
        "target_equipment": target,
        "change_type": change_type,
        "change_description": change_description,
        "proposed_pressure_bara": proposed_pressure_bara,
        "proposed_temp_c": proposed_temp_c,
        "upstream_equipment": [{"tag": e["tag"], "op_p": e.get("OperatingPressureBara"), "design_p": e.get("DesignPressureBarg"), "service": e.get("Service")} for e in topo["upstream"]],
        "downstream_equipment": [{"tag": e["tag"], "op_p": e.get("OperatingPressureBara"), "design_p": e.get("DesignPressureBarg"), "service": e.get("Service"), "cryogenic": e.get("Cryogenic")} for e in topo["downstream"]],
        "connected_lines": [{"line": l["line_number"], "class": l.get("PipingClassCode"), "components": [c["tag"] for c in l.get("components", [])]} for l in topo["connected_lines"]],
        "attached_valves": [{"tag": v["tag"], "subtype": v.get("SubType"), "set_p": v.get("SetPressureBarg"), "interlock": v.get("InterlockLevel")} for v in safeguards["valves"]],
        "attached_instruments": [{"tag": i["tag"], "function": i.get("Function"), "safety_level": i.get("SafetyLevel"), "setpoint": i.get("Setpoint")} for i in safeguards["instruments"]],
    }

    llm_json, engine_used = call_llm_json(
        MOC_SYSTEM_PROMPT,
        {"language": "Persian with English engineering tags" if cfg.language == "fa" else "English", "moc_context": moc_context},
        cfg,
    )
    if llm_json and isinstance(llm_json.get("impacted_areas"), list):
        return {
            "engine": engine_used,
            "target_tag": target.get("tag", target_equipment_id),
            "upstream_tags": [e["tag"] for e in topo["upstream"]],
            "downstream_tags": [e["tag"] for e in topo["downstream"]],
            "affected_lines": [l["line_number"] for l in topo["connected_lines"]],
            **llm_json,
        }

    # Offline DEXPI Graph MOC Impact Reasoning
    fa = cfg.language == "fa"
    findings: list[dict[str, Any]] = []
    highest_sev = "MEDIUM"
    rank = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}

    def add_finding(disc: str, sev: str, text: str, tags: list[str]) -> None:
        nonlocal highest_sev
        if rank[sev] > rank[highest_sev]:
            highest_sev = sev
        findings.append({"discipline": disc, "severity": sev, "finding": text, "affected_tags": tags})

    tag = target.get("tag", target_equipment_id)
    des_p = target.get("DesignPressureBarg")
    op_p = target.get("OperatingPressureBara")
    is_sour = str(target.get("ToxicOrSour", "false")).lower() == "true"
    is_cryo = str(target.get("Cryogenic", "false")).lower() == "true"
    desc_low = (change_type + " " + change_description).lower()

    # 1. Pressure / PSV adequacy check
    psvs = [v for v in safeguards["valves"] if v.get("class") == "SafetyValve" or "PSV" in v["tag"] or "PRV" in v["tag"]]
    if proposed_pressure_bara is not None and isinstance(des_p, (int, float)):
        margin = des_p - proposed_pressure_bara
        if proposed_pressure_bara >= des_p:
            add_finding(
                "Relief / Mechanical Integrity",
                "CRITICAL",
                (f"فشار پیشنهادی ({proposed_pressure_bara} bara) برابر یا بیشتر از فشار طراحی تجهیز {tag} ({des_p} barg) است! تغییر غیرمجاز بدون بازطراحی مکانیکی و تعویض کلاس لوله‌کشی." if fa else f"Proposed pressure ({proposed_pressure_bara} bara) exceeds Design Pressure of {tag} ({des_p} barg)!"),
                [tag] + [v["tag"] for v in psvs] + [l["line_number"] for l in topo["connected_lines"]],
            )
        elif margin < 0.1 * des_p:
            add_finding(
                "Relief / Flare",
                "HIGH",
                (f"حاشیه اطمینان بین فشار پیشنهادی ({proposed_pressure_bara} bara) و فشار طراحی/تنظیم PSV ({des_p} barg) کمتر از ۱۰٪ است؛ ریسک بازشدن مکرر (Simmering/Chattering) روی PSV و افزایش بار فلر وجود دارد." if fa else f"Operating margin to design/PSV set pressure ({des_p} barg) drops below 10%; high risk of PSV simmering/chattering."),
                [tag] + [v["tag"] for v in psvs],
            )
        else:
            add_finding(
                "Relief / Flare",
                "MEDIUM",
                (f"فشار پیشنهادی ({proposed_pressure_bara} bara) در محدوده طراحی {des_p} barg قرار دارد، اما محاسبه مجدد ظرفیت PSVها و افت فشار خطوط پایین‌دست الزامی است." if fa else f"Proposed pressure ({proposed_pressure_bara} bara) is within design ({des_p} barg), but PSV capacity re-verification is required."),
                [tag] + [v["tag"] for v in psvs],
            )

    # 2. Temperature / Material / Degradation / Cryogenic Check
    if proposed_temp_c is not None:
        if proposed_temp_c < 0 and not is_cryo:
            add_finding(
                "Materials / Cryogenic Brittle Fracture",
                "CRITICAL",
                (f"دمای پیشنهادی ({proposed_temp_c}°C) زیر صفر است در حالی که {tag} برای سرویس کرایوژنیک طراحی نشده؛ ریسک شکست ترد (Brittle Fracture) در فولاد کربنی وجود دارد!" if fa else f"Proposed temp ({proposed_temp_c} degC) risks carbon-steel brittle fracture on non-cryogenic {tag}!"),
                [tag] + [e["tag"] for e in topo["downstream"][:3]],
            )
        elif proposed_temp_c > 130 and ("101" in tag or "102" in tag):
            add_finding(
                "Materials / Chemical Degradation",
                "HIGH",
                (f"دمای پیشنهادی ({proposed_temp_c}°C) موجب تخریب حرارتی حلال MDEA/MEG، افزایش فومینگ و تشدید خوردگی در {tag} و تجهیزات پایین‌دست می‌شود." if fa else f"Proposed temp ({proposed_temp_c} degC) accelerates thermal degradation of MDEA/MEG and corrosion."),
                [tag] + [e["tag"] for e in topo["downstream"][:3]],
            )

    # 3. Bypass / Safeguard / Mercury / Moisture specific checks
    if any(k in desc_low for k in ("bypass", "بای‌پس", "بایپس", "disable", "غیرفعال", "override", "حذف")):
        extra_sev = "CRITICAL" if ("104-R-102" in tag or "105-E-101" in tag or is_sour or is_cryo) else "HIGH"
        extra_msg = (
            f"بای‌پس یا غیرفعال‌سازی {tag} یک لایه حفاظتی/فرایندی حیاتی را حذف می‌کند. "
            + ("در صورت عبور جیوه از 104-R-102، کلدباکس آلومینیومی 105-E-101 دچار تردی فلز مایع (LME) و پارگی فاجعه‌بار می‌شود!" if "104-R-102" in tag else f"تجهیزات پایین‌دست ({', '.join(e['tag'] for e in topo['downstream'][:4])}) مستقیماً در معرض ریسک قرار می‌گیرند.")
            if fa
            else f"Bypassing/disabling {tag} removes a critical safeguard/process barrier, directly exposing downstream units ({', '.join(e['tag'] for e in topo['downstream'][:4])})."
        )
        add_finding("Process Safety / LOPA Barrier", extra_sev, extra_msg, [tag] + [e["tag"] for e in topo["downstream"][:4]])

    # 4. Upstream/Downstream Propagation Finding
    ds_tags = [e["tag"] for e in topo["downstream"]]
    us_tags = [e["tag"] for e in topo["upstream"]]
    add_finding(
        "Process Topology Propagation (DEXPI Graph)",
        "HIGH" if (is_sour or is_cryo or len(ds_tags) >= 3) else "MEDIUM",
        (f"بر اساس پیمایش گراف DEXPI، تغییر در {tag} به صورت مستقیم بر {len(us_tags)} تجهیز بالادست ({', '.join(us_tags[:4]) or '—'}) و {len(ds_tags)} تجهیز پایین‌دست ({', '.join(ds_tags[:5]) or '—'}) اثر می‌گذارد." if fa else f"DEXPI graph traversal identifies {len(us_tags)} upstream and {len(ds_tags)} downstream impacted equipment items."),
        us_tags[:3] + ds_tags[:4],
    )

    # 5. Instrumentation & SIS Interlock Impact
    sis_insts = [i for i in safeguards["instruments"] if i.get("SafetyLevel")]
    sis_valves = [v for v in safeguards["valves"] if v.get("InterlockLevel")]
    if sis_insts or sis_valves:
        add_finding(
            "SIS / ESD Interlocks & Control",
            "HIGH" if sis_insts else "MEDIUM",
            (f"حلقه‌های ایمنی متصل به {tag} نیاز به بازبینی Cause & Effect Matrix و Setpoint دارند: {', '.join([i['tag'] for i in sis_insts] + [v['tag'] for v in sis_valves])}." if fa else f"Connected SIS/ESD loops require Cause & Effect matrix review: {', '.join([i['tag'] for i in sis_insts] + [v['tag'] for v in sis_valves])}."),
            [i["tag"] for i in sis_insts] + [v["tag"] for v in sis_valves],
        )

    actions = [
        (f"به‌روزرسانی نقشه‌های P&ID، مدل DEXPI و ماتریس Cause & Effect برای {tag} و خطوط متصل" if fa else f"Update P&IDs, DEXPI PlantModel, and Cause & Effect Matrix for {tag}"),
        ("انجام بازبینی HAZOP / LOPA متمرکز بر نود تغییریافته و تایید کفایت PSVها" if fa else "Conduct focused HAZOP/LOPA revalidation and PSV relief load verification"),
        ("اجرای چک‌لیست ایمنی پیش از راه‌اندازی (PSSR) و آموزش اپراتورهای اتاق کنترل (PCS)" if fa else "Complete Pre-Startup Safety Review (PSSR) and PCS operator training"),
    ]
    if is_sour:
        actions.append("تایید انطباق متریال با استاندارد NACE MR0175 (سرویس ترش H2S)" if fa else "Verify NACE MR0175 sour-service material compliance")
    if is_cryo:
        actions.append("کنترل حداقل دمای طراحی فلز (MDMT) و ریسک شوک حرارتی/یخ‌زدگی" if fa else "Verify MDMT brittle-fracture limits and thermal shock protection")

    approvals = ["Process Engineering Lead", "Process Safety / HSE Manager", "Instrumentation & SIS Lead", "Operations Superintendent"]
    if highest_sev == "CRITICAL":
        approvals.insert(0, "Plant Manager / Technical Authority (Mandatory for CRITICAL MOC)")

    return {
        "engine": engine_used,
        "target_tag": tag,
        "change_classification": "Temporary" if "temp" in desc_low or "موقت" in desc_low or "bypass" in desc_low else "Permanent",
        "overall_risk_level": highest_sev,
        "upstream_tags": us_tags,
        "downstream_tags": ds_tags,
        "affected_lines": [l["line_number"] for l in topo["connected_lines"]],
        "executive_summary": (
            f"تحلیل MOC برای «{change_type}» روی تجهیز {tag} ({target.get('Service', '')}) با سطح ریسک کلی {highest_sev}. تعداد {len(findings)} حوزه تخصصی و {len(ds_tags)} تجهیز پایین‌دست در گراف DEXPI تحت تأثیر شناسایی شدند."
            if fa
            else f"MOC safety review for '{change_type}' on {tag} ({target.get('Service', '')}): Overall Risk = {highest_sev}, {len(findings)} disciplines and {len(ds_tags)} downstream equipment items impacted."
        ),
        "impacted_areas": findings,
        "mandatory_actions_before_startup": actions,
        "required_approvals": approvals,
    }


# ==============================================================================
# 3. AI-ASSISTED MAINTENANCE ISOLATION PLAN (LOTO & POSITIVE BLINDING)
# ==============================================================================

ISOLATION_SYSTEM_PROMPT = """You are a Maintenance Safety & Energy Isolation Specialist creating a LOTO and Positive Isolation (Blinding) Plan from a parsed DEXPI P&ID Knowledge Graph for South Pars Phases 9 & 10.
Return ONLY valid JSON:
{
  "isolation_standard": "e.g., Double Block & Bleed (DBB) + Positive Isolation (Spade/Spectacle Blind)",
  "hazard_warnings": ["..."],
  "boundary_isolation_points": [
    {"line_number": "...", "direction": "INLET|OUTLET|RELIEF|DRAIN", "valves": ["..."], "isolation_method": "DBB + Blind | Single Block + Blind | Car Seal Check", "loto_tag": "LOTO-01"}
  ],
  "depressurization_and_purge": {
    "blowdown_path": "...",
    "drain_path": "...",
    "purge_medium": "Nitrogen (N2)",
    "gas_test_criteria": ["H2S < 1 ppm", "LEL = 0%", "O2 = 20.9% (for confined space)"]
  },
  "isolation_steps": ["Step 1...", "Step 2..."],
  "deisolation_steps": ["Step 1...", "Step 2..."]
}"""


def generate_isolation_plan(
    plant: DexpiPlantGraph,
    target_equipment_id: str,
    work_scope: str = "Internal Inspection / Vessel Entry",
    llm_cfg: LLMConfig | None = None,
) -> dict[str, Any]:
    cfg = llm_cfg or LLMConfig()
    topo = plant.get_upstream_downstream(target_equipment_id, max_depth=2)
    target = topo["target"]
    safeguards = plant.get_equipment_safeguards(target_equipment_id)

    tag = target.get("tag", target_equipment_id)
    op_p = float(target["OperatingPressureBara"]) if isinstance(target.get("OperatingPressureBara"), (int, float)) else 0.0
    op_t = float(target["OperatingTempC"]) if isinstance(target.get("OperatingTempC"), (int, float)) else 25.0
    is_sour = str(target.get("ToxicOrSour", "false")).lower() == "true"
    is_cryo = str(target.get("Cryogenic", "false")).lower() == "true"
    eq_class = target.get("class", "Equipment")
    is_rotating_or_fired = eq_class in ("Pump", "Compressor", "Expander", "FiredHeater", "AirCooler")

    # Determine required isolation class per South Pars Legend 0005/0006/0007
    requires_positive_blind = is_sour or is_cryo or op_p >= 15.0 or "entry" in work_scope.lower() or "بازرسی" in work_scope or "جوشکاری" in work_scope or "hot" in work_scope.lower()
    requires_dbb = is_sour or op_p >= 40.0 or is_cryo

    boundary_points: list[dict[str, Any]] = []
    bdv_paths: list[str] = []
    drain_paths: list[str] = []
    loto_idx = 0

    for line in topo["connected_lines"]:
        direction = "OUTLET" if line["from_id"] == target_equipment_id else "INLET"
        stype = line.get("service_type", "PROCESS_FLOW")
        comps = line.get("components", [])
        valve_tags = [c["tag"] for c in comps if c.get("class") in ("Valve", "ControlValve")]
        check_tags = [c["tag"] for c in comps if c.get("class") == "CheckValve"]
        psv_tags = [c["tag"] for c in comps if c.get("class") == "SafetyValve"]

        for c in comps:
            if "BDV" in c["tag"]:
                bdv_paths.append(f"{c['tag']} on {line['line_number']} → {plant.equipment.get(line['to_id'], {}).get('tag', line['to_id'])}")
        if stype == "DRAIN":
            drain_paths.append(f"{line['line_number']} → {plant.equipment.get(line['to_id'], {}).get('tag', line['to_id'])}")
        if stype == "RELIEF_TO_FLARE":
            if not bdv_paths:
                bdv_paths.append(f"Relief/Vent via {line['line_number']} → {plant.equipment.get(line['to_id'], {}).get('tag', line['to_id'])}")

        loto_idx += 1
        if stype == "RELIEF_TO_FLARE":
            method = "Close & Lock ONLY AFTER full depressurization & draining (Verify CSO on PSV bypass/isolation)"
        elif requires_dbb and requires_positive_blind:
            method = "Double Block & Bleed (DBB) + Positive Isolation (Spade / Spectacle Blind SP/BL)"
        elif requires_positive_blind:
            method = "Single Block Valve + Positive Isolation (Spade / Spectacle Blind SP/BL)"
        else:
            method = "Single Block Valve Closed, Locked & Tagged (LOTO)"

        if check_tags:
            method += f" [Note: Check valve {', '.join(check_tags)} is NOT an acceptable isolation barrier]"

        peer_id = line["to_id"] if direction == "OUTLET" else line["from_id"]
        peer_tag = plant.equipment.get(peer_id, {}).get("tag", peer_id)

        boundary_points.append(
            {
                "loto_tag": f"LOTO-{loto_idx:02d}",
                "line_number": line["line_number"],
                "direction": f"{direction} ({stype})",
                "connected_to": peer_tag,
                "valves": valve_tags if valve_tags else [f"Nearest upstream/downstream block valve on {line['line_number']}"],
                "psv_or_check": psv_tags + check_tags,
                "isolation_method": method,
                "piping_class": line.get("PipingClassCode", ""),
            }
        )

    iso_context = {
        "unit": plant.metadata,
        "target_equipment": target,
        "work_scope": work_scope,
        "requires_dbb": requires_dbb,
        "requires_positive_blind": requires_positive_blind,
        "boundary_points": boundary_points,
        "bdv_paths": bdv_paths,
        "drain_paths": drain_paths,
        "instruments": safeguards["instruments"],
    }

    llm_json, engine_used = call_llm_json(
        ISOLATION_SYSTEM_PROMPT,
        {"language": "Persian with English engineering tags" if cfg.language == "fa" else "English", "isolation_context": iso_context},
        cfg,
    )
    if llm_json and isinstance(llm_json.get("isolation_steps"), list):
        return {
            "engine": engine_used,
            "target_tag": tag,
            "target_service": target.get("Service", ""),
            "work_scope": work_scope,
            "highlighted_lines": [bp["line_number"] for bp in boundary_points],
            "highlighted_equipment": [target_equipment_id],
            **llm_json,
        }

    # Offline Deterministic Isolation Plan (South Pars 6340S Legend Standard)
    fa = cfg.language == "fa"
    warnings: list[str] = []
    if is_sour:
        warnings.append("خطر گاز سمی و کشنده H2S: استفاده از دستگاه تنفسی SCBA، دتکتور شخصی H2S و حضور نفر ایمنی (Standby Man) حین نصب بلیند الزامی است." if fa else "LETHAL H2S SOUR SERVICE: Mandatory SCBA, personal H2S monitor, and standby rescue during line breaking/blinding.")
    if is_cryo:
        warnings.append(f"خطر سرمای شدید کرایوژنیک ({op_t}°C): پیش از بازکردن فلنج باید دیفراستینگ و گرم‌کردن تدریجی با نیتروژن گرم تا دمای محیط انجام شود." if fa else f"CRYOGENIC HAZARD ({op_t} degC): Complete warm N2 defrosting and warm-up to ambient before breaking containment.")
    if op_p >= 60:
        warnings.append(f"فشار کاری بسیار بالا ({op_p:.1f} bara): شیر کنترلی (CV) و چک‌ولو به‌تنهایی مجاز به ایزولاسیون نیستند؛ DBB + بلیند مکانیکی (SP/BL) اجباری است." if fa else f"HIGH PRESSURE ({op_p:.1f} bara): Control/check valves are NOT valid isolation barriers; DBB + Positive Blinding mandatory.")
    if op_t >= 70:
        warnings.append(f"خطر سوختگی حرارتی ({op_t:.1f}°C): تجهیز باید تا زیر 45°C خنک شود." if fa else f"THERMAL BURN HAZARD ({op_t:.1f} degC): Cool equipment below 45 degC prior to opening.")
    if not warnings:
        warnings.append("رعایت کامل استاندارد LOTO و تست فشار صفر پیش از بازکردن فلنج‌ها الزامی است." if fa else "Enforce LOTO and zero-energy verification before breaking containment.")

    iso_standard = (
        "Double Block & Bleed (DBB) + ایزولاسیون قطعی با بلیند (Spade / Spectacle Blind)"
        if (requires_dbb and requires_positive_blind and fa)
        else ("Double Block & Bleed (DBB) + Positive Isolation (Spade / Spectacle Blind)" if (requires_dbb and requires_positive_blind) else "Single Block + Positive Isolation (Blinding) & LOTO")
    )

    steps = [
        (f"۱. صدور پروانه کار (PTW) و گواهی ایزولاسیون (ICC) برای تجهیز {tag} ({work_scope}) و هماهنگی با اتاق کنترل PCS." if fa else f"1. Issue Permit to Work (PTW) and Isolation Certificate (ICC) for {tag} ({work_scope}); coordinate with PCS Control Room."),
        (f"۲. توقف عادی/تخلیه بار {tag} و انتقال به ردیف/تجهیز رزرو (در صورت وجود)." if fa else f"2. Ramp down / switch to standby train or spare pump for {tag}."),
    ]
    if is_rotating_or_fired:
        steps.append(f"۳. قطع برق کلیدخانه (MCC Breaker Racked Out & Locked) / قطع گاز سوخت مشعل و نصب قفل شخصی LOTO روی کلید محلی {tag}." if fa else f"3. Rack out & padlock MCC electrical breaker (or isolate fuel gas) for {tag}; verify Try-Start.")
    steps.append(
        (f"۴. بستن و قفل‌کردن (LOTO) تمامی شیرهای مرزی روی {len(boundary_points)} خط متصل ({', '.join(bp['valves'][0] for bp in boundary_points[:5])})." if fa else f"4. Close, padlock, and tag all boundary valves across {len(boundary_points)} connected lines.")
    )
    steps.append(
        (f"۵. تخلیه فشار (Depressurization) به فلر از مسیر: {bdv_paths[0] if bdv_paths else 'مسیر ونت/فلر نود'} تا رسیدن گیج محلی (PG) به فشار صفر (0 barg)." if fa else f"5. Depressurize to flare via {bdv_paths[0] if bdv_paths else 'node blowdown/vent'} and verify 0 barg on local PG.")
    )
    steps.append(
        (f"۶. تخلیه کامل مایعات به شبکه درین بسته ({drain_paths[0] if drain_paths else 'DR / DA / DP / MD Closed Drain'}) از نقاط LPT و چک‌کردن عدم نشتی شیرهای مرزی (Bleed Check)." if fa else f"6. Drain all residual liquids to closed drain ({drain_paths[0] if drain_paths else 'DR/DA/DP/MD'}) via LPT and verify zero-leakage across boundary valves.")
    )
    steps.append(
        ("۷. پرجینگ با نیتروژن (N2 Purge) از اتصال Utility Station تا رسیدن به LEL < 1% و H2S < 1 ppm (در صورت ورود به فضای بسته: تهویه هوا تا O2 = 20.9%)." if fa else "7. Nitrogen (N2) purge via utility connection until LEL < 1% and H2S < 1 ppm (for vessel entry: air ventilate to O2 = 20.9%).")
    )
    if requires_positive_blind:
        steps.append(f"۸. نصب بلیند/اسپید (SP/BL) با کلاس فشاری منطبق با کلاس لوله‌کشی روی تمام نقاط مرزی ({', '.join(bp['loto_tag'] for bp in boundary_points[:5])}) و ثبت در دفترچه Blind List." if fa else "8. Install rated Spades / Spectacle Blinds at all boundary flanges and log in Blind Register.")
    steps.append("۹. انجام تست گاز نهایی توسط افسر ایمنی (Gas Tester)، تایید Zero-Energy و تحویل تجهیز به تیم تعمیرات." if fa else "9. Perform final gas test (LEL/H2S/O2), confirm Zero-Energy, and hand over to Maintenance.")

    deiso_steps = [
        ("۱. اتمام تعمیرات، بستن منهول‌ها (MW) و بازرسی نهایی نظافت داخلی (Box-Up Inspection)." if fa else "1. Complete maintenance, box-up inspection, and close manways (MW)."),
        ("۲. بازکردن بلیندها (De-blinding) مطابق Blind List و جایگزینی گسکت‌های نو." if fa else "2. Remove all spades/blinds per Blind Register with new gaskets."),
        ("۳. پرجینگ با نیتروژن تا حذف کامل اکسیژن (O2 < 1%) و انجام تست نشتی (Leak Test) با N2/گاز فرایندی." if fa else "3. N2 purge until O2 < 1% and perform pneumatic/service leak test."),
        ("۴. حصول اطمینان از وضعیت CSO روی تمام PSVها و برداشتن قفل‌های LOTO از شیرهای مرزی و MCC." if fa else "4. Verify all PSV isolation valves are Car Sealed Open (CSO) and remove LOTO locks."),
        ("۵. هم‌فشارسازی تدریجی (Pressurization) و برگرداندن تجهیز به سرویس تحت نظارت PCS." if fa else "5. Slowly equalize pressure and return equipment to service under PCS monitoring."),
    ]

    return {
        "engine": engine_used,
        "target_tag": tag,
        "target_service": target.get("Service", ""),
        "work_scope": work_scope,
        "isolation_standard": iso_standard,
        "hazard_warnings": warnings,
        "boundary_isolation_points": boundary_points,
        "depressurization_and_purge": {
            "blowdown_path": bdv_paths[0] if bdv_paths else ("تخلیه به فلر واحد از نزدیک‌ترین BDV / Vent" if fa else "Depressurize via unit BDV / Flare vent"),
            "drain_path": drain_paths[0] if drain_paths else ("تخلیه به شبکه درین بسته واحد (DR/DA/DP/MD)" if fa else "Drain via closed drain header (DR/DA/DP/MD)"),
            "purge_medium": "Nitrogen (N2) → Air (only if confined-space entry)",
            "gas_test_criteria": ["LEL = 0%", "H2S < 1 ppm" if is_sour else "Toxic Gas = 0 ppm", "O2 = 20.9% (Entry) / < 1% (Pre-startup inerting)", "Pressure = 0 barg (Zero Energy)"],
        },
        "isolation_steps": steps,
        "deisolation_steps": deiso_steps,
        "highlighted_lines": [bp["line_number"] for bp in boundary_points],
        "highlighted_equipment": [target_equipment_id],
    }
