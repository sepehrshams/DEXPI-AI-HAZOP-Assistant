"""
DEXPI 1.3 / Proteus XML 4.1 Generator for South Pars Phases 9 & 10 (Project 6340S)
Units: 101 (Acid Gas Removal), 102 (MEG Regeneration), 104 (Dehydration & Mercury Guard), 105 (Ethane Recovery)

Builds standards-compliant DEXPI Proteus XML PlantModel files containing:
- PlantInformation metadata
- Equipment (with Nozzles, Design/Operating P&T, Fluid, Material/Service attributes)
- PipingNetworkSystem & PipingNetworkSegment (Line Numbers, Piping Classes, Insulation, Connectivity)
- PipingComponent (ESDV, SDV, BDV, PSV, PRV, Control Valves, Manual Block Valves, Check Valves, KV Orbit Valves, Strainers, Blinds)
- ProcessInstrumentationFunction & ActuatingSystem (Transmitters, Controllers, Alarms, SIS/ESD Interlocks: ESD1, SD2, SD3, EDP1, USS)
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any
from lxml import etree

PROTEUS_NS = "http://www.proteusxml.com"
XSI_NS = "http://www.w3.org/2001/XMLSchema-instance"
NSMAP = {None: PROTEUS_NS, "xsi": XSI_NS}

# Standard POSC Caesar RDL / DEXPI Sandbox URIs
RDL_URIS = {
    "Equipment": "http://data.posccaesar.org/rdl/RDS267704",
    "Drum": "http://data.posccaesar.org/rdl/RDS415214",
    "Column": "http://data.posccaesar.org/rdl/RDS414854",
    "HeatExchanger": "http://data.posccaesar.org/rdl/RDS304199",
    "AirCooler": "http://data.posccaesar.org/rdl/RDS304379",
    "Filter": "http://data.posccaesar.org/rdl/RDS425024",
    "Pump": "http://data.posccaesar.org/rdl/RDS327239",
    "Compressor": "http://data.posccaesar.org/rdl/RDS327014",
    "Expander": "http://data.posccaesar.org/rdl/RDS416834",
    "Reactor": "http://data.posccaesar.org/rdl/RDS415889",
    "FiredHeater": "http://data.posccaesar.org/rdl/RDS416069",
    "StorageTank": "http://data.posccaesar.org/rdl/RDS415394",
    "PackageUnit": "http://sandbox.dexpi.org/rdl/PackageUnit",
    "PipingNetworkSystem": "http://data.posccaesar.org/rdl/RDS270359",
    "PipingNetworkSegment": "http://data.posccaesar.org/rdl/RDS267704",
    "Valve": "http://data.posccaesar.org/rdl/RDS416204",
    "ControlValve": "http://data.posccaesar.org/rdl/RDS416339",
    "SafetyValve": "http://data.posccaesar.org/rdl/RDS416564",
    "CheckValve": "http://data.posccaesar.org/rdl/RDS416294",
    "ProcessInstrumentationFunction": "http://sandbox.dexpi.org/rdl/ProcessInstrumentationFunction",
    "InstrumentationLoopFunction": "http://sandbox.dexpi.org/rdl/InstrumentationLoopFunction",
    "SafetyInterlockSystem": "http://sandbox.dexpi.org/rdl/SafetyInterlockSystem",
}


def _add_generic_attrs(parent: etree._Element, attrs: dict[str, Any], set_name: str = "DexpiAttributes") -> None:
    clean = {k: v for k, v in attrs.items() if v is not None and v != ""}
    if not clean:
        return
    ga_container = etree.SubElement(parent, "GenericAttributes", Number=str(len(clean)), Set=set_name)
    for k, v in clean.items():
        fmt = "double" if isinstance(v, (int, float)) and not isinstance(v, bool) else "string"
        etree.SubElement(ga_container, "GenericAttribute", Name=str(k), Format=fmt, Value=str(v))


def build_dexpi_xml(unit_spec: dict[str, Any]) -> etree._ElementTree:
    """Create a DEXPI 1.3 / Proteus XML 4.1 PlantModel from a structured unit specification."""
    root = etree.Element("PlantModel", nsmap=NSMAP)

    info = etree.SubElement(
        root,
        "PlantInformation",
        Application="DEXPI-AI-HAZOP",
        ApplicationVersion="1.0",
        Discipline="PID",
        Is3D="no",
        SchemaVersion="4.1.0",
        Date="2026-12-01",
        Time="12:00:00",
        OriginatingSystemName="SouthPars-6340S-DEXPI-Exporter",
        ProjectName="South Pars Gas Field Development Phases 9 & 10 (6340S)",
        UnitNumber=unit_spec["unit_number"],
        UnitName=unit_spec["unit_name"],
    )
    etree.SubElement(info, "UnitsOfMeasure", Pressure="barg", Temperature="degC", Diameter="inch")
    _add_generic_attrs(
        info,
        {
            "UnitDescription": unit_spec["description"],
            "Trains": unit_spec.get("trains", "4"),
            "ReferenceDrawings": ", ".join(unit_spec.get("drawings", [])),
            "HazardsSummary": unit_spec.get("hazards_summary", ""),
        },
        set_name="UnitMetadata",
    )

    # 1. Equipment
    for eq in unit_spec["equipment"]:
        eq_class = eq["class"]
        eq_el = etree.SubElement(
            root,
            "Equipment",
            ID=eq["id"],
            TagName=eq["tag"],
            ComponentClass=eq_class,
            ComponentClassURI=RDL_URIS.get(eq_class, RDL_URIS["Equipment"]),
        )
        _add_generic_attrs(
            eq_el,
            {
                "TagNameAssignmentClass": eq["tag"],
                "Service": eq["service"],
                "ProcessNode": eq.get("node", ""),
                "DesignPressureBarg": eq.get("design_p"),
                "OperatingPressureBara": eq.get("op_p"),
                "DesignTempC": eq.get("design_t"),
                "OperatingTempC": eq.get("op_t"),
                "Fluid": eq.get("fluid", ""),
                "ToxicOrSour": eq.get("sour", "false"),
                "Cryogenic": eq.get("cryogenic", "false"),
                "Insulation": eq.get("insulation", "N"),
                "Notes": eq.get("notes", ""),
            },
        )
        for noz in eq.get("nozzles", []):
            noz_el = etree.SubElement(
                eq_el,
                "Nozzle",
                ID=f"{eq['id']}_{noz['name']}",
                TagName=noz["name"],
                ComponentClass="Nozzle",
            )
            _add_generic_attrs(noz_el, {"Role": noz["role"], "SizeInch": noz.get("size", "")})

    # 2. Piping Network Systems & Segments (with inline PipingComponents)
    for pipe in unit_spec["piping"]:
        pns = etree.SubElement(
            root,
            "PipingNetworkSystem",
            ID=pipe["id"],
            TagName=pipe["line_number"],
            ComponentClass="PipingNetworkSystem",
            ComponentClassURI=RDL_URIS["PipingNetworkSystem"],
        )
        _add_generic_attrs(
            pns,
            {
                "LineNumber": pipe["line_number"],
                "FluidCode": pipe["fluid_code"],
                "ServiceType": pipe.get("service_type", "PROCESS_FLOW"),
                "PipingClassCode": pipe.get("piping_class", ""),
                "InsulationCode": pipe.get("insulation", "N"),
                "SizeInch": pipe.get("size", ""),
                "OperatingPressureBara": pipe.get("op_p"),
                "OperatingTempC": pipe.get("op_t"),
                "ProcessNode": pipe.get("node", ""),
                "SourService": pipe.get("sour", "false"),
                "Description": pipe.get("description", ""),
            },
        )

        seg = etree.SubElement(
            pns,
            "PipingNetworkSegment",
            ID=f"{pipe['id']}_seg",
            ComponentClass="PipingNetworkSegment",
            ComponentClassURI=RDL_URIS["PipingNetworkSegment"],
            DualFlow="false",
        )
        etree.SubElement(
            seg,
            "Connection",
            FromID=pipe["from_id"],
            ToID=pipe["to_id"],
            FromNode=pipe.get("from_nozzle", "OUT"),
            ToNode=pipe.get("to_nozzle", "IN"),
        )
        for comp in pipe.get("components", []):
            comp_class = comp.get("class", "Valve")
            c_el = etree.SubElement(
                seg,
                "PipingComponent",
                ID=comp["id"],
                TagName=comp["tag"],
                ComponentClass=comp_class,
                ComponentClassURI=RDL_URIS.get(comp_class, RDL_URIS["Valve"]),
            )
            _add_generic_attrs(
                c_el,
                {
                    "TagNameAssignmentClass": comp["tag"],
                    "SubType": comp.get("subtype", ""),
                    "FailPosition": comp.get("fail_pos", ""),
                    "NormalPosition": comp.get("normal_pos", "NO"),
                    "CarSeal": comp.get("car_seal", ""),
                    "TightShutOff": comp.get("tso", "false"),
                    "FullBore": comp.get("full_bore", "false"),
                    "SetPressureBarg": comp.get("set_p"),
                    "InterlockLevel": comp.get("interlock", ""),
                    "IsolationBoundary": comp.get("isolation_boundary", "false"),
                    "DoubleBlockAndBleed": comp.get("dbb", "false"),
                    "SpectacleBlind": comp.get("blind", "false"),
                    "Notes": comp.get("notes", ""),
                },
            )

    # 3. Process Instrumentation Functions & Safety Interlocks
    for inst in unit_spec["instrumentation"]:
        i_el = etree.SubElement(
            root,
            "ProcessInstrumentationFunction",
            ID=inst["id"],
            TagName=inst["tag"],
            ComponentClass="ProcessInstrumentationFunction",
            ComponentClassURI=RDL_URIS["ProcessInstrumentationFunction"],
        )
        _add_generic_attrs(
            i_el,
            {
                "TagNameAssignmentClass": inst["tag"],
                "Variable": inst["variable"],
                "Function": inst["function"],
                "Location": inst.get("location", "PCS"),
                "Alarms": inst.get("alarms", ""),
                "Voting": inst.get("voting", ""),
                "SafetyLevel": inst.get("safety_level", ""),
                "Setpoint": inst.get("setpoint", ""),
                "Description": inst.get("description", ""),
            },
        )
        for target_id in inst.get("measures", []):
            etree.SubElement(i_el, "Association", Type="measures", ItemID=target_id)
        for target_id in inst.get("controls", []):
            etree.SubElement(i_el, "Association", Type="actuates", ItemID=target_id)
        for target_id in inst.get("trips", []):
            etree.SubElement(i_el, "Association", Type="triggers_safety_trip", ItemID=target_id)

    return etree.ElementTree(root)


# ==============================================================================
# REAL SOUTH PARS PHASES 9 & 10 (6340S) UNIT SPECIFICATIONS
# Extracted directly from the PFD, Mass Balance, and P&ID drawings
# ==============================================================================

UNIT_101_SPEC: dict[str, Any] = {
    "unit_number": "101",
    "unit_name": "Gas Treatment / Acid Gas Removal (MDEA Sweetening)",
    "trains": "4 Identical Trains (Train 1 modeled)",
    "description": "Removes H2S and CO2 from raw sour gas using MDEA solvent, washes entrained amine, flashes dissolved HC to fuel gas, regenerates rich amine with LP steam, and sends acid gas to Unit 108 SRU.",
    "hazards_summary": "High pressure (66.3 bara, Design 82 barg), lethal H2S sour gas & rich amine, foaming/carryover, corrosion (amine/acid gas), thermal degradation of MDEA.",
    "drawings": [
        "PFD-6340S-101-0020-0001-Rev.5",
        "PFD-6340S-101-0020-0002-Rev.5",
        "PID-6340S-101-0030-0101-Rev.11",
        "PID-6340S-101-0030-0103-Rev.10",
    ],
    "equipment": [
        {"id": "U100_SRC", "tag": "UNIT-100-FEED", "class": "PackageUnit", "service": "Sour Raw Gas Battery Limit from Unit 100 (100-D-101/102)", "node": "Node-1: Feed Gas Reception & Filtration", "op_p": 66.3, "op_t": 24.4, "fluid": "Sour Raw Gas (H2S+CO2)", "sour": "true"},
        {"id": "EQ_101_D101", "tag": "101-D-101", "class": "Drum", "service": "Feed Gas K.O. Drum", "node": "Node-1: Feed Gas Reception & Filtration", "design_p": 82.0, "op_p": 66.3, "design_t": "-45/+85", "op_t": 24.4, "fluid": "Sour Raw Gas + Condensate", "sour": "true", "notes": "3500 x 8450 mm, high-efficiency inlet distributor, CC-0011 & ER-0011 corrosion probes"},
        {"id": "EQ_101_F101", "tag": "101-F-101", "class": "Filter", "service": "Feed Gas Filter Coalescer", "node": "Node-1: Feed Gas Reception & Filtration", "design_p": 82.0, "op_p": 66.1, "design_t": "-45/+85", "op_t": 24.0, "fluid": "Sour Raw Gas", "sour": "true"},
        {"id": "EQ_101_C101", "tag": "101-C-101", "class": "Column", "service": "Amine Absorber (34 Trays + Water Wash)", "node": "Node-2: Amine Absorption & Water Wash", "design_p": 82.0, "op_p": 66.0, "design_t": "-45/+85", "op_t": 45.0, "fluid": "Sour Gas + MDEA Amine", "sour": "true", "notes": "4100 x 27600 mm, 34 trays, top water wash section with 101-P-103A/B"},
        {"id": "EQ_101_P103", "tag": "101-P-103A/B", "class": "Pump", "service": "Water Wash Pumps (47.6 m3/h)", "node": "Node-2: Amine Absorption & Water Wash", "design_p": 82.0, "op_p": 69.0, "op_t": 40.0, "fluid": "Wash Water + Trace Amine", "sour": "true", "notes": "API Seal Plan 53M"},
        {"id": "EQ_101_D102", "tag": "101-D-102", "class": "Drum", "service": "Treated Gas K.O. Drum", "node": "Node-2: Amine Absorption & Water Wash", "design_p": 82.0, "op_p": 65.9, "design_t": "-45/+85", "op_t": 42.0, "fluid": "Sweet Treated Gas", "sour": "false"},
        {"id": "EQ_101_D103", "tag": "101-D-103", "class": "Drum", "service": "Rich Amine Flash Drum", "node": "Node-3: Rich Amine Flash & Exchanger", "design_p": 15.0, "op_p": 8.0, "design_t": "+120", "op_t": 55.0, "fluid": "Rich MDEA + Dissolved HC + H2S", "sour": "true"},
        {"id": "EQ_101_C103", "tag": "101-C-103", "class": "Column", "service": "Fuel Gas Absorber", "node": "Node-3: Rich Amine Flash & Exchanger", "design_p": 15.0, "op_p": 7.8, "op_t": 50.0, "fluid": "Flash HC Gas + Lean MDEA", "sour": "true"},
        {"id": "EQ_101_E101", "tag": "101-E-101A/B/C", "class": "HeatExchanger", "service": "Amine/Amine Exchanger (25.54 MW)", "node": "Node-3: Rich Amine Flash & Exchanger", "design_p": 15.0, "op_p": 7.5, "op_t": 103.2, "fluid": "Rich/Lean MDEA", "sour": "true", "insulation": "H"},
        {"id": "EQ_101_C102", "tag": "101-C-102", "class": "Column", "service": "Amine Regenerator (26 Trays)", "node": "Node-4: Amine Regeneration & Acid Gas Overhead", "design_p": 5.0, "op_p": 2.45, "design_t": "+160", "op_t": 122.0, "fluid": "Rich/Lean MDEA + Acid Gas (H2S/CO2)", "sour": "true", "insulation": "H"},
        {"id": "EQ_101_E102", "tag": "101-E-102", "class": "HeatExchanger", "service": "Regenerator Kettle Reboiler (LP Steam)", "node": "Node-4: Amine Regeneration & Acid Gas Overhead", "design_p": 6.0, "op_p": 2.6, "op_t": 130.0, "fluid": "MDEA / LP Steam (SL)", "sour": "true", "insulation": "H"},
        {"id": "EQ_101_A101", "tag": "101-A-101", "class": "AirCooler", "service": "Regenerator Overhead Condenser (8.40 MW)", "node": "Node-4: Amine Regeneration & Acid Gas Overhead", "design_p": 5.0, "op_p": 2.2, "op_t": 55.0, "fluid": "Acid Gas (H2S+CO2) + Steam", "sour": "true"},
        {"id": "EQ_101_D104", "tag": "101-D-104", "class": "Drum", "service": "Regenerator Reflux Drum", "node": "Node-4: Amine Regeneration & Acid Gas Overhead", "design_p": 5.0, "op_p": 2.1, "op_t": 55.0, "fluid": "Acid Gas + Sour Reflux Water", "sour": "true"},
        {"id": "EQ_101_E103", "tag": "101-E-103A/B", "class": "HeatExchanger", "service": "Lean Amine Cooler (Sea Water SW, 6.32 MW)", "node": "Node-5: Lean Amine Cooling, Surge & HP Pumping", "design_p": 10.0, "op_p": 4.0, "op_t": 40.0, "fluid": "Lean MDEA / Sea Water", "sour": "false"},
        {"id": "EQ_101_T101", "tag": "101-T-101", "class": "StorageTank", "service": "Amine Surge Tank (N2 Blanketed)", "node": "Node-5: Lean Amine Cooling, Surge & HP Pumping", "design_p": 0.5, "op_p": 1.0, "op_t": 40.0, "fluid": "Lean MDEA + N2 Blanket", "sour": "false"},
        {"id": "EQ_101_P101", "tag": "101-P-101A/B", "class": "Pump", "service": "Amine HP Circulation Pumps", "node": "Node-5: Lean Amine Cooling, Surge & HP Pumping", "design_p": 90.0, "op_p": 72.0, "op_t": 42.0, "fluid": "Lean MDEA", "sour": "false", "notes": "API Seal Plan 11+53+61 + CW HX"},
        {"id": "U104_DEST", "tag": "UNIT-104-DEHYDRATION", "class": "PackageUnit", "service": "Treated Sweet Gas Export to Unit 104", "node": "Node-2: Amine Absorption & Water Wash", "op_p": 65.9, "op_t": 42.0, "fluid": "Sweet Gas"},
        {"id": "U108_SRU", "tag": "UNIT-108-SRU", "class": "PackageUnit", "service": "Acid Gas Export to Unit 108 Sulfur Recovery", "node": "Node-4: Amine Regeneration & Acid Gas Overhead", "op_p": 2.0, "op_t": 55.0, "fluid": "Acid Gas (H2S+CO2)", "sour": "true"},
        {"id": "FLARE_FA9", "tag": "FA9-HP-FLARE", "class": "PackageUnit", "service": "HP Wet/Met Gas Flare Header (Phase 9)", "node": "Safety Relief & Flare", "fluid": "Flare Gas", "sour": "true"},
        {"id": "DRAIN_DR", "tag": "DR-CLOSED-DRAIN", "class": "PackageUnit", "service": "Closed Hydrocarbon/Amine Drain System (DR/DA)", "node": "Safety Relief & Flare", "fluid": "Closed Drain", "sour": "true"},
    ],
    "piping": [
        {
            "id": "P_101_FEED", "line_number": '24"-G.101.10001-F23S-C', "fluid_code": "G", "piping_class": "F23S", "insulation": "C", "size": "24", "op_p": 66.3, "op_t": 24.4, "sour": "true",
            "node": "Node-1: Feed Gas Reception & Filtration", "from_id": "U100_SRC", "to_id": "EQ_101_D101", "description": "Raw sour feed gas from Unit 100 into Feed Gas KO Drum",
            "components": [
                {"id": "V_101_ESDV0005", "tag": "101-ESDV-0005", "class": "ControlValve", "subtype": "ESDV (Ball FB)", "fail_pos": "FC", "tso": "true", "full_bore": "true", "interlock": "ESD1-101/USS-160", "isolation_boundary": "true", "dbb": "true", "blind": "true", "notes": "Battery limit ESDV outside Fire Zone Limit"},
                {"id": "V_101_SDV0007", "tag": "101-SDV-0007", "class": "ControlValve", "subtype": "SDV (Ball)", "fail_pos": "FC", "tso": "true", "interlock": "SD2-101", "isolation_boundary": "true"},
            ],
        },
        {
            "id": "P_101_D101_FLARE", "line_number": '10"-FA9.101.10001-B23S-N', "fluid_code": "FA9", "service_type": "RELIEF_TO_FLARE", "piping_class": "B23S", "size": "10", "sour": "true",
            "node": "Node-1: Feed Gas Reception & Filtration", "from_id": "EQ_101_D101", "to_id": "FLARE_FA9", "description": "PSV & Emergency Blowdown from 101-D-101 to HP Flare FA9",
            "components": [
                {"id": "V_101_PSV0006", "tag": "101-PSV-0006", "class": "SafetyValve", "subtype": "PSV (3H2, CSO upstream/downstream)", "set_p": 82.0, "car_seal": "CSO", "notes": "Fire case relief valve, set 82 barg"},
                {"id": "V_101_BDV0011", "tag": "101-BDV-0011", "class": "ControlValve", "subtype": "BDV + RO-0011", "fail_pos": "FO", "tso": "true", "interlock": "EDP1-102", "notes": "Emergency depressurisation to FA9 via RO-0011"},
            ],
        },
        {
            "id": "P_101_D101_COND", "line_number": '2"-HC.101.10001-F03S-N', "fluid_code": "HC", "service_type": "DRAIN", "piping_class": "F03S", "size": "2", "sour": "true",
            "node": "Node-1: Feed Gas Reception & Filtration", "from_id": "EQ_101_D101", "to_id": "DRAIN_DR", "description": "Condensate outlet from 101-D-101 to Unit 103/Closed Drain",
            "components": [
                {"id": "V_101_SDV0010", "tag": "101-SDV-0010", "class": "ControlValve", "subtype": "SDV", "fail_pos": "FC", "tso": "true", "interlock": "SD3-101", "isolation_boundary": "true", "dbb": "true"},
                {"id": "V_101_LV0006", "tag": "101-LV-0006", "class": "ControlValve", "subtype": "Level Control Valve + Bypass", "fail_pos": "FC"},
            ],
        },
        {
            "id": "P_101_D101_F101", "line_number": '24"-G.101.10002-F23S-C', "fluid_code": "G", "piping_class": "F23S", "insulation": "C", "size": "24", "op_p": 66.2, "op_t": 24.2, "sour": "true",
            "node": "Node-1: Feed Gas Reception & Filtration", "from_id": "EQ_101_D101", "to_id": "EQ_101_F101", "description": "Feed gas from KO drum to Filter Coalescer",
            "components": [
                {"id": "V_101_BV101", "tag": "101-BV-1001", "class": "Valve", "subtype": "Ball Valve FB + Blind", "full_bore": "true", "isolation_boundary": "true", "dbb": "true", "blind": "true"},
            ],
        },
        {
            "id": "P_101_F101_C101", "line_number": '24"-G.101.10004-F23S-S', "fluid_code": "G", "piping_class": "F23S", "insulation": "S", "size": "24", "op_p": 66.1, "op_t": 24.0, "sour": "true",
            "node": "Node-2: Amine Absorption & Water Wash", "from_id": "EQ_101_F101", "to_id": "EQ_101_C101", "description": "Filtered sour gas into Amine Absorber bottom",
            "components": [
                {"id": "V_101_BV102", "tag": "101-BV-1002", "class": "Valve", "subtype": "Ball Valve FB", "full_bore": "true", "isolation_boundary": "true", "dbb": "true", "blind": "true"},
            ],
        },
        {
            "id": "P_101_C101_FLARE", "line_number": '10"-FA9.101.10005-B23S-N', "fluid_code": "FA9", "service_type": "RELIEF_TO_FLARE", "piping_class": "B23S", "size": "10", "sour": "true",
            "node": "Node-2: Amine Absorption & Water Wash", "from_id": "EQ_101_C101", "to_id": "FLARE_FA9", "description": "Amine Absorber PSV relief to HP Flare FA9",
            "components": [
                {"id": "V_101_PSV0026", "tag": "101-PSV-0026", "class": "SafetyValve", "subtype": "PSV (CSO, FB)", "set_p": 82.0, "car_seal": "CSO", "notes": "Fire case / blocked outlet PSV on 101-C-101"},
            ],
        },
        {
            "id": "P_101_C101_D102", "line_number": '24"-G.101.10008-F23S-N', "fluid_code": "G", "piping_class": "F23S", "size": "24", "op_p": 65.9, "op_t": 42.0, "sour": "false",
            "node": "Node-2: Amine Absorption & Water Wash", "from_id": "EQ_101_C101", "to_id": "EQ_101_D102", "description": "Treated sweet gas from Absorber overhead to Treated Gas KO Drum",
            "components": [
                {"id": "V_101_BV103", "tag": "101-BV-1003", "class": "Valve", "subtype": "Ball Valve FB", "full_bore": "true", "isolation_boundary": "true", "blind": "true"},
            ],
        },
        {
            "id": "P_101_D102_U104", "line_number": '24"-G.101.10010-F23S-N', "fluid_code": "G", "piping_class": "F23S", "size": "24", "op_p": 65.9, "op_t": 42.0, "sour": "false",
            "node": "Node-2: Amine Absorption & Water Wash", "from_id": "EQ_101_D102", "to_id": "U104_DEST", "description": "Sweet gas export from Unit 101 to Unit 104 Dehydration",
            "components": [
                {"id": "V_101_SDV_OUT", "tag": "101-SDV-0040", "class": "ControlValve", "subtype": "Outlet SDV", "fail_pos": "FC", "tso": "true", "interlock": "ESD1-101", "isolation_boundary": "true"},
            ],
        },
        {
            "id": "P_101_RICH_AMINE", "line_number": '10"-AM.101.10001-F23S-N', "fluid_code": "AM", "piping_class": "F23S", "size": "10", "op_p": 66.0, "op_t": 58.0, "sour": "true",
            "node": "Node-3: Rich Amine Flash & Exchanger", "from_id": "EQ_101_C101", "to_id": "EQ_101_D103", "description": "Rich MDEA from Absorber bottom letdown to Flash Drum",
            "components": [
                {"id": "V_101_SDV0030", "tag": "101-SDV-0030", "class": "ControlValve", "subtype": "Rich Amine SDV", "fail_pos": "FC", "tso": "true", "interlock": "SD3-101", "isolation_boundary": "true", "dbb": "true", "notes": "Closes on LALL-0035 to prevent HP gas blowby to LP Flash Drum!"},
                {"id": "V_101_LV0035", "tag": "101-LV-0035", "class": "ControlValve", "subtype": "Rich Amine Letdown Control Valve", "fail_pos": "FC"},
            ],
        },
        {
            "id": "P_101_FLASH_C103", "line_number": '4"-G.101.10050-B03N-N', "fluid_code": "G", "piping_class": "B03N", "size": "4", "op_p": 8.0, "op_t": 55.0, "sour": "true",
            "node": "Node-3: Rich Amine Flash & Exchanger", "from_id": "EQ_101_D103", "to_id": "EQ_101_C103", "description": "Flash hydrocarbon gas from 101-D-103 to Fuel Gas Absorber",
            "components": [{"id": "V_101_PV_FLASH", "tag": "101-PV-0050", "class": "ControlValve", "subtype": "Pressure Control Valve", "fail_pos": "FO"}],
        },
        {
            "id": "P_101_D103_E101", "line_number": '10"-AM.101.10010-B03N-N', "fluid_code": "AM", "piping_class": "B03N", "size": "10", "op_p": 8.0, "op_t": 55.0, "sour": "true",
            "node": "Node-3: Rich Amine Flash & Exchanger", "from_id": "EQ_101_D103", "to_id": "EQ_101_E101", "description": "Rich amine to Amine/Amine Exchanger",
            "components": [{"id": "V_101_LV_D103", "tag": "101-LV-0052", "class": "ControlValve", "subtype": "Level Control Valve", "fail_pos": "FC", "isolation_boundary": "true"}],
        },
        {
            "id": "P_101_E101_C102", "line_number": '10"-AM.101.10012-B03N-H', "fluid_code": "AM", "piping_class": "B03N", "insulation": "H", "size": "10", "op_p": 3.0, "op_t": 103.2, "sour": "true",
            "node": "Node-4: Amine Regeneration & Acid Gas Overhead", "from_id": "EQ_101_E101", "to_id": "EQ_101_C102", "description": "Preheated rich amine to Regenerator top trays",
            "components": [{"id": "V_101_BV104", "tag": "101-BV-1004", "class": "Valve", "subtype": "Ball Valve", "isolation_boundary": "true", "blind": "true"}],
        },
        {
            "id": "P_101_C102_E102", "line_number": '12"-AM.101.10020-B03N-H', "fluid_code": "AM", "piping_class": "B03N", "insulation": "H", "size": "12", "op_p": 2.6, "op_t": 122.0, "sour": "true",
            "node": "Node-4: Amine Regeneration & Acid Gas Overhead", "from_id": "EQ_101_C102", "to_id": "EQ_101_E102", "description": "Regenerator bottom amine circulation to Kettle Reboiler",
            "components": [{"id": "V_101_TV_SL", "tag": "101-FV-0070", "class": "ControlValve", "subtype": "LP Steam Flow Control Valve to Reboiler", "fail_pos": "FC"}],
        },
        {
            "id": "P_101_C102_A101", "line_number": '16"-AG.101.10030-B03N-H', "fluid_code": "AG", "piping_class": "B03N", "insulation": "H", "size": "16", "op_p": 2.35, "op_t": 100.0, "sour": "true",
            "node": "Node-4: Amine Regeneration & Acid Gas Overhead", "from_id": "EQ_101_C102", "to_id": "EQ_101_A101", "description": "Acid gas overhead from Regenerator to Air Cooler",
            "components": [{"id": "V_101_PSV_C102", "tag": "101-PSV-0065", "class": "SafetyValve", "subtype": "PSV to Sour Flare FS9", "set_p": 5.0, "car_seal": "CSO"}],
        },
        {
            "id": "P_101_A101_D104", "line_number": '14"-AG.101.10032-B03N-N', "fluid_code": "AG", "piping_class": "B03N", "size": "14", "op_p": 2.1, "op_t": 55.0, "sour": "true",
            "node": "Node-4: Amine Regeneration & Acid Gas Overhead", "from_id": "EQ_101_A101", "to_id": "EQ_101_D104", "description": "Cooled acid gas + condensate to Reflux Drum",
            "components": [],
        },
        {
            "id": "P_101_D104_SRU", "line_number": '12"-AG.101.10035-B03N-N', "fluid_code": "AG", "piping_class": "B03N", "size": "12", "op_p": 2.0, "op_t": 55.0, "sour": "true",
            "node": "Node-4: Amine Regeneration & Acid Gas Overhead", "from_id": "EQ_101_D104", "to_id": "U108_SRU", "description": "Acid gas product to Unit 108 SRU",
            "components": [{"id": "V_101_PV_AG", "tag": "101-PV-0075", "class": "ControlValve", "subtype": "Regenerator Pressure Control Valve", "fail_pos": "FO", "isolation_boundary": "true"}],
        },
        {
            "id": "P_101_LEAN_E101", "line_number": '10"-AM.101.10040-B03N-H', "fluid_code": "AM", "piping_class": "B03N", "insulation": "H", "size": "10", "op_p": 2.6, "op_t": 124.0, "sour": "false",
            "node": "Node-5: Lean Amine Cooling, Surge & HP Pumping", "from_id": "EQ_101_E102", "to_id": "EQ_101_E103", "description": "Hot lean amine cooled through 101-E-101 to Sea Water Cooler 101-E-103",
            "components": [],
        },
        {
            "id": "P_101_E103_T101", "line_number": '10"-AM.101.10044-B03N-N', "fluid_code": "AM", "piping_class": "B03N", "size": "10", "op_p": 1.5, "op_t": 40.0, "sour": "false",
            "node": "Node-5: Lean Amine Cooling, Surge & HP Pumping", "from_id": "EQ_101_E103", "to_id": "EQ_101_T101", "description": "Cooled lean amine into N2-blanketed Surge Tank",
            "components": [{"id": "V_101_BV105", "tag": "101-BV-1005", "class": "Valve", "subtype": "Ball Valve", "isolation_boundary": "true"}],
        },
        {
            "id": "P_101_T101_P101", "line_number": '12"-AM.101.10046-B03N-N', "fluid_code": "AM", "piping_class": "B03N", "size": "12", "op_p": 1.2, "op_t": 40.0, "sour": "false",
            "node": "Node-5: Lean Amine Cooling, Surge & HP Pumping", "from_id": "EQ_101_T101", "to_id": "EQ_101_P101", "description": "Suction line to HP Amine Pumps",
            "components": [{"id": "V_101_BV106", "tag": "101-BV-1006", "class": "Valve", "subtype": "Suction Ball Valve + Strainer", "isolation_boundary": "true"}],
        },
        {
            "id": "P_101_P101_C101", "line_number": '10"-AM.101.10048-G23S-N', "fluid_code": "AM", "piping_class": "G23S", "size": "10", "op_p": 70.0, "op_t": 42.0, "sour": "false",
            "node": "Node-5: Lean Amine Cooling, Surge & HP Pumping", "from_id": "EQ_101_P101", "to_id": "EQ_101_C101", "description": "HP Lean Amine discharge to Amine Absorber",
            "components": [
                {"id": "V_101_CHK001", "tag": "101-CHK-1001", "class": "CheckValve", "subtype": "Discharge Check Valve", "notes": "Prevents high-pressure sour gas reverse flow into LP Amine Surge Tank"},
                {"id": "V_101_SDV0029", "tag": "101-SDV-0029", "class": "ControlValve", "subtype": "Lean Amine SDV", "fail_pos": "FC", "tso": "true", "interlock": "SD3-101", "isolation_boundary": "true", "dbb": "true"},
                {"id": "V_101_FV_LEAN", "tag": "101-FV-0028", "class": "ControlValve", "subtype": "Lean Amine Flow Control Valve", "fail_pos": "FC"},
            ],
        },
    ],
    "instrumentation": [
        {"id": "I_101_PT0012", "tag": "101-PT-0012", "variable": "Pressure", "function": "PT/PAHH", "alarms": "PAH, PAHH", "safety_level": "SD2-101", "setpoint": "75 barg", "measures": ["EQ_101_D101"], "trips": ["V_101_ESDV0005", "V_101_SDV0007"], "description": "Feed Gas KO Drum high pressure alarm & trip"},
        {"id": "I_101_LT0007", "tag": "101-LT-0007", "variable": "Level", "function": "LT/LAHH/LALL", "alarms": "LAHH, LALL", "safety_level": "SD3-101", "measures": ["EQ_101_D101"], "trips": ["V_101_SDV0007", "V_101_SDV0010"], "description": "101-D-101 LAHH trips feed; LALL closes SDV-0010 against gas blowby"},
        {"id": "I_101_LIC0006", "tag": "101-LIC-0006", "variable": "Level", "function": "LIC", "alarms": "LAH, LAL", "measures": ["EQ_101_D101"], "controls": ["V_101_LV0006"], "description": "Condensate level control loop on 101-D-101"},
        {"id": "I_101_PDT0028", "tag": "101-PDT-0028", "variable": "DifferentialPressure", "function": "PDT/PDAH", "alarms": "PDAH", "measures": ["EQ_101_C101"], "description": "Absorber differential pressure for foaming / flooding detection"},
        {"id": "I_101_LIC0035", "tag": "101-LIC-0035", "variable": "Level", "function": "LIC/LALL", "alarms": "LAH, LAL, LALL", "safety_level": "SD3-101", "measures": ["EQ_101_C101"], "controls": ["V_101_LV0035"], "trips": ["V_101_SDV0030"], "description": "Absorber sump LALL closes SDV-0030 to prevent 66 bara gas blowby into 8 bara Flash Drum 101-D-103"},
        {"id": "I_101_FIC0028", "tag": "101-FIC-0028", "variable": "Flow", "function": "FIC/FALL", "alarms": "FAL, FALL", "safety_level": "SD3-101", "measures": ["P_101_P101_C101"], "controls": ["V_101_FV_LEAN"], "trips": ["V_101_SDV0029"], "description": "Lean amine flow control & low-low flow trip"},
        {"id": "I_101_TIC_C102", "tag": "101-TIC-0070", "variable": "Temperature", "function": "TIC/TAHH", "alarms": "TAH, TAHH", "safety_level": "SD3-101", "setpoint": "135 degC", "measures": ["EQ_101_C102", "EQ_101_E102"], "controls": ["V_101_TV_SL"], "description": "Regenerator reboiler temperature control prevents MDEA thermal degradation"},
        {"id": "I_101_PIC_C102", "tag": "101-PIC-0075", "variable": "Pressure", "function": "PIC/PAHH", "alarms": "PAH, PAHH", "safety_level": "SD2-101", "setpoint": "3.5 barg", "measures": ["EQ_101_D104"], "controls": ["V_101_PV_AG"], "description": "Regenerator overhead pressure control to SRU"},
    ],
}

UNIT_102_SPEC: dict[str, Any] = {
    "unit_number": "102",
    "unit_name": "MEG Regeneration & High-Pressure Injection",
    "trains": "6 Parallel Regeneration Packages (4+2: 102-U-101 to 601)",
    "description": "Receives rich glycolated water (84% H2O, 15% MEG + H2S/HC) from Units 103/110/203, flashes gases/HC, distills water out in Still Columns + Reboilers, and injects 70 wt% Lean MEG at 200 bara to offshore platforms SPD10/SPD11 and Unit 100.",
    "hazards_summary": "Very high injection discharge pressure (200 bara), toxic H2S in rich MEG & sour water, tank overpressure/vacuum collapse on fixed-roof storage tanks (102-T-101A/B), MEG thermal degradation & salt fouling.",
    "drawings": [
        "PFD-6340S-102-0020-0001-Rev.9",
        "PFD-6340S-102-0020-0002-Rev.3",
        "PID-6340S-102-0030-0101A-Rev.9",
        "PID-6340S-102-0030-0103-Rev.10",
    ],
    "equipment": [
        {"id": "U103_MEG_SRC", "tag": "UNITS-103/110/203-RICH-MEG", "class": "PackageUnit", "service": "Rich Glycolated Water Feed Battery Limit", "node": "Node-1: Rich MEG Reception & Flash", "op_p": 13.0, "op_t": 59.0, "fluid": "Rich MEG (84% H2O, 15% MEG, H2S)", "sour": "true"},
        {"id": "EQ_102_D106", "tag": "102-D-106A/B", "class": "Drum", "service": "Rich MEG Flash Drum", "node": "Node-1: Rich MEG Reception & Flash", "design_p": 6.0, "op_p": 1.5, "op_t": 59.0, "fluid": "Rich MEG + Sour Flash Gas", "sour": "true"},
        {"id": "EQ_102_T102", "tag": "102-T-102A/B", "class": "StorageTank", "service": "Rich MEG Storage Tanks", "node": "Node-1: Rich MEG Reception & Flash", "design_p": 0.025, "op_p": 1.01, "op_t": 55.0, "fluid": "Rich MEG + N2 Blanket", "sour": "true"},
        {"id": "EQ_102_P105", "tag": "102-P-105A/B", "class": "Pump", "service": "Rich MEG Feed Pumps", "node": "Node-1: Rich MEG Reception & Flash", "design_p": 25.0, "op_p": 14.8, "op_t": 59.0, "fluid": "Rich MEG", "sour": "true"},
        {"id": "EQ_102_C101", "tag": "102-C-101/D-102", "class": "Column", "service": "MEG Still Column & LP Steam Reboiler (Train 102-U-101)", "node": "Node-2: MEG Regeneration Column & Overhead", "design_p": 3.5, "op_p": 1.2, "op_t": 125.0, "fluid": "Rich/Lean MEG + Steam", "sour": "true", "insulation": "H"},
        {"id": "EQ_102_D103", "tag": "102-D-103", "class": "Drum", "service": "Overhead Reflux Drum (External Condenser 102-A-101)", "node": "Node-2: MEG Regeneration Column & Overhead", "design_p": 3.5, "op_p": 1.1, "op_t": 90.0, "fluid": "Sour Water + Acid Offgas", "sour": "true"},
        {"id": "EQ_102_T101", "tag": "102-T-101A/B", "class": "StorageTank", "service": "Lean MEG Storage Tanks (2 x 1244 m3 Fixed Roof)", "node": "Node-3: Lean MEG Storage & 200 bara Injection", "design_p": 0.025, "op_p": 1.01, "design_t": "-5/+85", "op_t": 70.0, "fluid": "Lean MEG (70 wt%) + N2 Blanket", "sour": "false", "notes": "PRV set -5/+25 mbar, Emergency Vent EV, Flame Arrestor GH"},
        {"id": "EQ_102_P103", "tag": "102-P-103A/B", "class": "Pump", "service": "Lean MEG Booster Pumps", "node": "Node-3: Lean MEG Storage & 200 bara Injection", "design_p": 16.0, "op_p": 8.0, "op_t": 70.0, "fluid": "Lean MEG", "sour": "false", "notes": "API Seal Plan 11+52"},
        {"id": "EQ_102_P102", "tag": "102-P-102A/B/C", "class": "Pump", "service": "HP MEG Injection Pumps (200 bara, Variable Speed)", "node": "Node-3: Lean MEG Storage & 200 bara Injection", "design_p": 250.0, "op_p": 200.0, "op_t": 70.0, "fluid": "Lean MEG", "sour": "false", "notes": "102-P-102C common spare for A & B; variable speed fluid coupling"},
        {"id": "OFFSHORE_SPD", "tag": "OFFSHORE-SPD10/11-AND-U100", "class": "PackageUnit", "service": "Lean MEG Export to Offshore Platforms & Unit 100", "node": "Node-3: Lean MEG Storage & 200 bara Injection", "op_p": 200.0, "op_t": 70.0, "fluid": "Lean MEG"},
        {"id": "U109_SWS", "tag": "UNIT-109-SOUR-WATER", "class": "PackageUnit", "service": "Sour Water Export to Unit 109 (109-D-101/102)", "node": "Node-2: MEG Regeneration Column & Overhead", "op_p": 4.3, "op_t": 90.0, "fluid": "Sour Water", "sour": "true"},
        {"id": "FLARE_FS9", "tag": "FS9/FB9-FLARE", "class": "PackageUnit", "service": "Sour Flare FS9 & LP Flare FB9", "node": "Safety Relief & Flare", "fluid": "Sour/LP Flare", "sour": "true"},
    ],
    "piping": [
        {
            "id": "P_102_RICH_IN", "line_number": '10"-GM.102.00035-D03S-N', "fluid_code": "GM", "piping_class": "D03S", "size": "10", "op_p": 13.0, "op_t": 59.0, "sour": "true",
            "node": "Node-1: Rich MEG Reception & Flash", "from_id": "U103_MEG_SRC", "to_id": "EQ_102_D106", "description": "Rich MEG from Units 103/110/203 to Flash Drum",
            "components": [{"id": "V_102_SDV01", "tag": "102-SDV-0101", "class": "ControlValve", "subtype": "Inlet SDV", "fail_pos": "FC", "tso": "true", "interlock": "USS-101", "isolation_boundary": "true", "dbb": "true"}],
        },
        {
            "id": "P_102_D106_T102", "line_number": '8"-GM.102.00040-B03N-N', "fluid_code": "GM", "piping_class": "B03N", "size": "8", "op_p": 1.5, "op_t": 59.0, "sour": "true",
            "node": "Node-1: Rich MEG Reception & Flash", "from_id": "EQ_102_D106", "to_id": "EQ_102_T102", "description": "Flashed Rich MEG to storage tanks",
            "components": [{"id": "V_102_LV106", "tag": "102-LV-0136", "class": "ControlValve", "subtype": "Level Control Valve", "fail_pos": "FC", "isolation_boundary": "true"}],
        },
        {
            "id": "P_102_T102_P105", "line_number": '8"-GM.102.00045-B03N-N', "fluid_code": "GM", "piping_class": "B03N", "size": "8", "op_p": 1.2, "op_t": 59.0, "sour": "true",
            "node": "Node-1: Rich MEG Reception & Flash", "from_id": "EQ_102_T102", "to_id": "EQ_102_P105", "description": "Rich MEG suction to feed pumps",
            "components": [{"id": "V_102_BV01", "tag": "102-BV-0101", "class": "Valve", "subtype": "Ball Valve", "isolation_boundary": "true"}],
        },
        {
            "id": "P_102_P105_U101", "line_number": '6"-GM.102.10001-B03N-N', "fluid_code": "GM", "piping_class": "B03N", "size": "6", "op_p": 14.8, "op_t": 59.0, "sour": "true",
            "node": "Node-2: MEG Regeneration Column & Overhead", "from_id": "EQ_102_P105", "to_id": "EQ_102_C101", "description": "Rich MEG distributed to Regeneration Train 102-U-101",
            "components": [
                {"id": "V_102_SDV5010", "tag": "102-SDV-5010", "class": "ControlValve", "subtype": "Train Feed SDV", "fail_pos": "FC", "tso": "true", "interlock": "SD3-102", "isolation_boundary": "true", "blind": "true"},
                {"id": "V_102_FV5012", "tag": "102-FV-5012", "class": "ControlValve", "subtype": "Equalized Flow Control Valve", "fail_pos": "FC"},
            ],
        },
        {
            "id": "P_102_C101_D103", "line_number": '6"-WS.102.10003-B01-H', "fluid_code": "WS", "piping_class": "B01", "insulation": "H", "size": "6", "op_p": 1.1, "op_t": 95.0, "sour": "true",
            "node": "Node-2: MEG Regeneration Column & Overhead", "from_id": "EQ_102_C101", "to_id": "EQ_102_D103", "description": "Still Column overhead vapor through 102-A-101 to Reflux Drum",
            "components": [{"id": "V_102_PSV_C101", "tag": "102-PSV-5020", "class": "SafetyValve", "subtype": "PSV to FB9/FB10", "set_p": 3.5, "car_seal": "CSO"}],
        },
        {
            "id": "P_102_D103_U109", "line_number": '4"-WS.102.10001-B03-H', "fluid_code": "WS", "piping_class": "B03", "insulation": "H", "size": "4", "op_p": 4.3, "op_t": 90.0, "sour": "true",
            "node": "Node-2: MEG Regeneration Column & Overhead", "from_id": "EQ_102_D103", "to_id": "U109_SWS", "description": "Excess sour water to Unit 109",
            "components": [{"id": "V_102_LV5039", "tag": "102-LV-5039", "class": "ControlValve", "subtype": "Sour Water Level Control", "fail_pos": "FC", "isolation_boundary": "true"}],
        },
        {
            "id": "P_102_C101_FLARE", "line_number": '4"-FS10.102.60003-B03-N', "fluid_code": "FS10", "service_type": "RELIEF_TO_FLARE", "piping_class": "B03", "size": "4", "sour": "true",
            "node": "Node-2: MEG Regeneration Column & Overhead", "from_id": "EQ_102_D103", "to_id": "FLARE_FS9", "description": "Offgas & relief to Sour/LP Flare",
            "components": [],
        },
        {
            "id": "P_102_LEAN_T101", "line_number": '6"-GM.102.00039-B01-P', "fluid_code": "GM", "piping_class": "B01", "insulation": "P", "size": "6", "op_p": 4.0, "op_t": 70.0, "sour": "false",
            "node": "Node-3: Lean MEG Storage & 200 bara Injection", "from_id": "EQ_102_C101", "to_id": "EQ_102_T101", "description": "Regenerated Lean MEG from 102-P-107 to Lean MEG Tanks 102-T-101A/B",
            "components": [
                {"id": "V_102_PRV_T101", "tag": "102-PRV-0106A/B", "class": "SafetyValve", "subtype": "Pressure/Vacuum Relief Valve (-5/+25 mbar) + Flame Arrestor GH", "set_p": 0.025, "car_seal": "CSO"},
                {"id": "V_102_BV_T101_IN", "tag": "102-BV-0108", "class": "Valve", "subtype": "Tank Inlet Ball Valve", "isolation_boundary": "true", "blind": "true"},
            ],
        },
        {
            "id": "P_102_T101_P103", "line_number": '6"-GM.102.00006-B01-N', "fluid_code": "GM", "piping_class": "B01", "size": "6", "op_p": 1.2, "op_t": 70.0, "sour": "false",
            "node": "Node-3: Lean MEG Storage & 200 bara Injection", "from_id": "EQ_102_T101", "to_id": "EQ_102_P103", "description": "Lean MEG tank outlet to Booster Pumps",
            "components": [{"id": "V_102_BV_T101_OUT", "tag": "102-BV-0109", "class": "Valve", "subtype": "Tank Outlet Ball Valve", "isolation_boundary": "true"}],
        },
        {
            "id": "P_102_P103_P102", "line_number": '6"-GM.102.00008-B01-N', "fluid_code": "GM", "piping_class": "B01", "size": "6", "op_p": 8.0, "op_t": 70.0, "sour": "false",
            "node": "Node-3: Lean MEG Storage & 200 bara Injection", "from_id": "EQ_102_P103", "to_id": "EQ_102_P102", "description": "Booster pump discharge to HP MEG Injection Pumps",
            "components": [{"id": "V_102_BV_P102_IN", "tag": "102-BV-0110", "class": "Valve", "subtype": "HP Pump Suction Valve", "isolation_boundary": "true"}],
        },
        {
            "id": "P_102_P102_OFFSHORE", "line_number": '4"-GM.102.00020-H01-N', "fluid_code": "GM", "piping_class": "H01", "size": "4", "op_p": 200.0, "op_t": 70.0, "sour": "false",
            "node": "Node-3: Lean MEG Storage & 200 bara Injection", "from_id": "EQ_102_P102", "to_id": "OFFSHORE_SPD", "description": "200 bara Lean MEG injection to Offshore SPD10/SPD11 & Unit 100",
            "components": [
                {"id": "V_102_PSV_P102", "tag": "102-PSV-0120", "class": "SafetyValve", "subtype": "Thermal/Blocked-Discharge PSV (Return to 102-T-101)", "set_p": 250.0, "car_seal": "CSO"},
                {"id": "V_102_CHK_P102", "tag": "102-CHK-0120", "class": "CheckValve", "subtype": "HP Discharge Check Valve", "notes": "Prevents offshore pipeline backflow"},
                {"id": "V_102_SDV_EXP", "tag": "102-SDV-0122", "class": "ControlValve", "subtype": "HP Export SDV", "fail_pos": "FC", "tso": "true", "interlock": "ESD1-102", "isolation_boundary": "true", "dbb": "true", "blind": "true"},
            ],
        },
    ],
    "instrumentation": [
        {"id": "I_102_LT0106", "tag": "102-LT-0106A/B", "variable": "Level", "function": "LT/LAHH/LALL", "alarms": "LAH, LAHH, LAL, LALL", "safety_level": "SD3-102", "measures": ["EQ_102_T101"], "trips": ["EQ_102_P103", "EQ_102_P102"], "description": "Lean MEG tank LALL trips booster & HP injection pumps to prevent dry-run"},
        {"id": "I_102_PCV0106", "tag": "102-PCV-0106A/B", "variable": "Pressure", "function": "PCV", "setpoint": "+10 mbar", "measures": ["EQ_102_T101"], "description": "Nitrogen blanketing pressure regulator preventing air ingress and tank vacuum collapse"},
        {"id": "I_102_TIC5045", "tag": "102-TIC-5045", "variable": "Temperature", "function": "TIC/TAHH", "alarms": "TAH, TAHH", "safety_level": "SD3-102", "setpoint": "140 degC", "measures": ["EQ_102_C101"], "description": "Reboiler high temperature trip prevents MEG thermal degradation"},
        {"id": "I_102_PT_INJ", "tag": "102-PT-0125", "variable": "Pressure", "function": "PT/PAHH", "alarms": "PAH, PAHH", "safety_level": "SD2-102", "setpoint": "225 barg", "measures": ["P_102_P102_OFFSHORE"], "trips": ["EQ_102_P102", "V_102_SDV_EXP"], "description": "HP injection discharge PAHH trips 102-P-102A/B/C"},
    ],
}

UNIT_104_SPEC: dict[str, Any] = {
    "unit_number": "104",
    "unit_name": "Gas Dehydration & Mercury Guard",
    "trains": "4 Identical Trains (Train 1 modeled)",
    "description": "Chills sweet gas from Unit 101 to 22 degC using Cold Gas/Gas exchanger and Propane chiller, separates water/condensate, dehydrates to <0.1 ppmv H2O via 3 cyclic Molecular Sieve Driers (regenerated at 280 degC by fired furnace), and removes elemental Mercury before Unit 105 Cold Box.",
    "hazards_summary": "Moisture breakthrough causing ice/hydrate plugging in Unit 105 Cold Box (-87 degC), Mercury breakthrough causing liquid metal embrittlement (catastrophic failure) of Unit 105 aluminum Cold Box, fired heater 104-H-101 tube rupture (280 degC / 61 bara), KV Orbit Valve switching error.",
    "drawings": [
        "PFD-6340S-104-0020-0001-Rev.9",
        "PFD-6340S-104-0020-0002-Rev.7",
        "PID-6340S-104-0030-0101-Rev.12",
        "PID-6340S-104-0030-0103-Rev.11",
    ],
    "equipment": [
        {"id": "U101_FEED", "tag": "UNIT-101-SWEET-GAS", "class": "PackageUnit", "service": "Wet Sweet Gas from Unit 101", "node": "Node-1: Wet Gas Chilling & Inlet Separation", "op_p": 65.0, "op_t": 45.0, "fluid": "Wet Sweet Gas"},
        {"id": "EQ_104_E101", "tag": "104-E-101", "class": "HeatExchanger", "service": "Gas/Gas Exchanger (BEM, 4.1 MW)", "node": "Node-1: Wet Gas Chilling & Inlet Separation", "design_p": 82.0, "op_p": 65.0, "design_t": "-46/+95", "op_t": 34.0, "fluid": "Wet Sweet Gas / Cold Treated Gas", "insulation": "C"},
        {"id": "EQ_104_E102", "tag": "104-E-102", "class": "HeatExchanger", "service": "Wet Gas Chiller (BKU Kettle, 4.6 MW, Propane PR)", "node": "Node-1: Wet Gas Chilling & Inlet Separation", "design_p": 82.0, "op_p": 64.5, "design_t": "-46/+95", "op_t": 22.0, "fluid": "Wet Sweet Gas / Propane Refrigerant", "insulation": "C", "notes": "Methanol injection ME upstream for hydrate prevention"},
        {"id": "EQ_104_D101", "tag": "104-D-101", "class": "Drum", "service": "Driers Inlet 3-Phase Separator", "node": "Node-1: Wet Gas Chilling & Inlet Separation", "design_p": 82.0, "op_p": 64.1, "op_t": 22.0, "fluid": "Wet Sweet Gas + Free Water + Condensate"},
        {"id": "EQ_104_R101A", "tag": "104-R-101A/B/C", "class": "Reactor", "service": "Molecular Sieve Driers (3 Beds: 2 Adsorb / 1 Regen)", "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "design_p": 82.0, "op_p": 63.3, "design_t": "-45/+315", "op_t": 23.0, "fluid": "Sweet Gas + Mol Sieve", "insulation": "H0", "notes": "3500 x 11700 mm, Orbit KV sequential valves"},
        {"id": "EQ_104_F101", "tag": "104-F-101A/B", "class": "Filter", "service": "Driers After Filters (Dust Removal)", "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "design_p": 82.0, "op_p": 62.8, "op_t": 23.0, "fluid": "Dry Sweet Gas"},
        {"id": "EQ_104_H101", "tag": "104-H-101", "class": "FiredHeater", "service": "Driers Regeneration Furnace (Fuel Gas Fired)", "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "design_p": 82.0, "op_p": 61.0, "design_t": "+315", "op_t": 280.0, "fluid": "Regeneration Gas / Fuel Gas", "insulation": "H"},
        {"id": "EQ_104_A101", "tag": "104-A-101", "class": "AirCooler", "service": "Regeneration Gas Air Cooler", "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "design_p": 82.0, "op_p": 60.4, "op_t": 60.0, "fluid": "Wet Regen Gas"},
        {"id": "EQ_104_D102", "tag": "104-D-102", "class": "Drum", "service": "Regeneration Gas Separator", "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "design_p": 82.0, "op_p": 60.4, "op_t": 60.0, "fluid": "Regen Gas + Condensed Water"},
        {"id": "EQ_104_K101", "tag": "104-K-101A/B", "class": "Compressor", "service": "Driers Regeneration Compressors", "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "design_p": 82.0, "op_p": 66.9, "op_t": 69.6, "fluid": "Regen Gas Recycle"},
        {"id": "EQ_104_E103", "tag": "104-E-103", "class": "HeatExchanger", "service": "Dry Gas Heater (LP Steam)", "node": "Node-3: Mercury Guard & Export to Unit 105", "design_p": 82.0, "op_p": 62.3, "op_t": 27.7, "fluid": "Dry Sweet Gas / LP Steam"},
        {"id": "EQ_104_R102", "tag": "104-R-102", "class": "Reactor", "service": "Mercury Guard Reactor", "node": "Node-3: Mercury Guard & Export to Unit 105", "design_p": 82.0, "op_p": 61.8, "op_t": 27.7, "fluid": "Dry Sweet Gas (Hg Removal)", "notes": "Critical safeguard protecting Unit 105 aluminum Cold Box from Hg liquid metal embrittlement"},
        {"id": "EQ_104_F102", "tag": "104-F-102", "class": "Filter", "service": "Treated Gas Final Filter", "node": "Node-3: Mercury Guard & Export to Unit 105", "design_p": 82.0, "op_p": 61.5, "op_t": 27.7, "fluid": "Dry Hg-Free Sweet Gas"},
        {"id": "U105_DEST", "tag": "UNIT-105-COLD-BOX", "class": "PackageUnit", "service": "Dehydrated Hg-Free Gas to Unit 105 (105-E-101)", "node": "Node-3: Mercury Guard & Export to Unit 105", "op_p": 61.5, "op_t": 27.7, "fluid": "Dry Hg-Free Gas"},
        {"id": "FLARE_FA9_104", "tag": "FA9/FT9-FLARE", "class": "PackageUnit", "service": "HP Wet Flare FA9 & MP Cold Flare FT9", "node": "Safety Relief & Flare", "fluid": "Flare Gas"},
    ],
    "piping": [
        {
            "id": "P_104_IN", "line_number": '26"-G.104.10004-F03S-N', "fluid_code": "G", "piping_class": "F03S", "size": "26", "op_p": 65.0, "op_t": 45.0,
            "node": "Node-1: Wet Gas Chilling & Inlet Separation", "from_id": "U101_FEED", "to_id": "EQ_104_E101", "description": "Wet sweet gas from Unit 101 into Gas/Gas Exchanger",
            "components": [{"id": "V_104_SDV0012", "tag": "104-SDV-0012", "class": "ControlValve", "subtype": "Inlet SDV", "fail_pos": "FC", "tso": "true", "interlock": "SD2-104", "isolation_boundary": "true", "dbb": "true", "blind": "true"}],
        },
        {
            "id": "P_104_E101_E102", "line_number": '26"-HC.104.10001-F48-C', "fluid_code": "HC", "piping_class": "F48", "insulation": "C", "size": "26", "op_p": 64.7, "op_t": 34.0,
            "node": "Node-1: Wet Gas Chilling & Inlet Separation", "from_id": "EQ_104_E101", "to_id": "EQ_104_E102", "description": "Partially cooled wet gas to Propane Chiller (with ME injection)",
            "components": [
                {"id": "V_104_PSV0005", "tag": "104-PSV-0005A/B", "class": "SafetyValve", "subtype": "Dual PSV on 104-E-101 to FA9", "set_p": 82.0, "car_seal": "CSO"},
                {"id": "V_104_PSV0008", "tag": "104-PSV-0008A/B", "class": "SafetyValve", "subtype": "Dual PSV on 104-E-102 Propane side to FT9", "set_p": 18.0, "car_seal": "CSO"},
            ],
        },
        {
            "id": "P_104_E102_D101", "line_number": '26"-HC.104.10002-F48-C', "fluid_code": "HC", "piping_class": "F48", "insulation": "C", "size": "26", "op_p": 64.1, "op_t": 22.0,
            "node": "Node-1: Wet Gas Chilling & Inlet Separation", "from_id": "EQ_104_E102", "to_id": "EQ_104_D101", "description": "Chilled wet gas to Driers Inlet Separator",
            "components": [{"id": "V_104_BDV0002", "tag": "104-BDV-0002", "class": "ControlValve", "subtype": "BDV to FA9", "fail_pos": "FO", "tso": "true", "interlock": "EDP1-103"}],
        },
        {
            "id": "P_104_D101_R101", "line_number": '24"-G.104.10009-F03-E', "fluid_code": "G", "piping_class": "F03", "insulation": "E", "size": "24", "op_p": 64.1, "op_t": 22.0,
            "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "from_id": "EQ_104_D101", "to_id": "EQ_104_R101A", "description": "Wet gas to Molecular Sieve Driers 104-R-101A/B/C",
            "components": [
                {"id": "V_104_KV0031", "tag": "104-KV-0031A/B/C", "class": "ControlValve", "subtype": "Sequential Orbit Valve (Gas In)", "tso": "true", "isolation_boundary": "true", "dbb": "true", "blind": "true"},
                {"id": "V_104_PSV0031", "tag": "104-PSV-0031A/B/C", "class": "SafetyValve", "subtype": "Drier Bed PSV to FA9", "set_p": 82.0, "car_seal": "CSO"},
                {"id": "V_104_BDV0032", "tag": "104-BDV-0032A/B/C", "class": "ControlValve", "subtype": "Drier Depressurisation BDV", "fail_pos": "FO", "tso": "true", "interlock": "EDP1-103"},
            ],
        },
        {
            "id": "P_104_R101_F101", "line_number": '24"-G.104.10026-F01-C', "fluid_code": "G", "piping_class": "F01", "insulation": "C", "size": "24", "op_p": 63.3, "op_t": 23.0,
            "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "from_id": "EQ_104_R101A", "to_id": "EQ_104_F101", "description": "Dry gas from Molecular Sieve Driers to Dust After Filters",
            "components": [{"id": "V_104_KV0034", "tag": "104-KV-0034A/B/C", "class": "ControlValve", "subtype": "Sequential Orbit Valve (Gas Out)", "tso": "true", "isolation_boundary": "true"}],
        },
        {
            "id": "P_104_REGEN_H101", "line_number": '10"-G.104.10030-G01-H', "fluid_code": "G", "piping_class": "G01", "insulation": "H", "size": "10", "op_p": 61.0, "op_t": 280.0,
            "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "from_id": "EQ_104_F101", "to_id": "EQ_104_H101", "description": "7% dry slipstream to Regeneration Furnace 104-H-101",
            "components": [{"id": "V_104_KV0035", "tag": "104-KV-0035A/B/C", "class": "ControlValve", "subtype": "Sequential Orbit Valve (Regen In)", "tso": "true", "isolation_boundary": "true"}],
        },
        {
            "id": "P_104_H101_R101", "line_number": '10"-G.104.10031-G01-H', "fluid_code": "G", "piping_class": "G01", "insulation": "H", "size": "10", "op_p": 61.0, "op_t": 280.0,
            "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "from_id": "EQ_104_H101", "to_id": "EQ_104_R101A", "description": "Hot 280 degC regeneration gas to regenerating drier bed",
            "components": [],
        },
        {
            "id": "P_104_R101_A101", "line_number": '10"-G.104.10017-G03N-P', "fluid_code": "G", "piping_class": "G03N", "insulation": "P", "size": "10", "op_p": 60.4, "op_t": 200.0,
            "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "from_id": "EQ_104_R101A", "to_id": "EQ_104_A101", "description": "Wet regeneration gas to Air Cooler 104-A-101",
            "components": [{"id": "V_104_KV0032", "tag": "104-KV-0032A/B/C", "class": "ControlValve", "subtype": "Sequential Orbit Valve (Regen Out)", "tso": "true"}],
        },
        {
            "id": "P_104_A101_D102", "line_number": '10"-G.104.10018-G03N-N', "fluid_code": "G", "piping_class": "G03N", "size": "10", "op_p": 60.4, "op_t": 60.0,
            "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "from_id": "EQ_104_A101", "to_id": "EQ_104_D102", "description": "Cooled regen gas to Separator",
            "components": [],
        },
        {
            "id": "P_104_D102_K101", "line_number": '8"-G.104.10019-G03N-N', "fluid_code": "G", "piping_class": "G03N", "size": "8", "op_p": 60.4, "op_t": 60.0,
            "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "from_id": "EQ_104_D102", "to_id": "EQ_104_K101", "description": "Regen gas to Recycle Compressor",
            "components": [],
        },
        {
            "id": "P_104_K101_REC", "line_number": '8"-G.104.10006-F03N-P', "fluid_code": "G", "piping_class": "F03N", "insulation": "P", "size": "8", "op_p": 66.9, "op_t": 69.6,
            "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "from_id": "EQ_104_K101", "to_id": "EQ_104_E102", "description": "Recompressed regen gas recycled upstream of Wet Gas Chiller",
            "components": [{"id": "V_104_CHK_K101", "tag": "104-CHK-0040", "class": "CheckValve", "subtype": "Compressor Discharge Check Valve"}],
        },
        {
            "id": "P_104_F101_E103", "line_number": '24"-G.104.10040-F01-N', "fluid_code": "G", "piping_class": "F01", "size": "24", "op_p": 62.8, "op_t": 23.0,
            "node": "Node-3: Mercury Guard & Export to Unit 105", "from_id": "EQ_104_F101", "to_id": "EQ_104_E103", "description": "Dry gas to Dry Gas Heater",
            "components": [{"id": "V_104_BV_HG_IN", "tag": "104-BV-0050", "class": "Valve", "subtype": "Ball Valve FB", "full_bore": "true", "isolation_boundary": "true", "dbb": "true", "blind": "true"}],
        },
        {
            "id": "P_104_E103_R102", "line_number": '24"-G.104.10042-F01-N', "fluid_code": "G", "piping_class": "F01", "size": "24", "op_p": 62.3, "op_t": 27.7,
            "node": "Node-3: Mercury Guard & Export to Unit 105", "from_id": "EQ_104_E103", "to_id": "EQ_104_R102", "description": "Warmed dry gas into Mercury Guard Reactor",
            "components": [{"id": "V_104_BV_R102_IN", "tag": "104-BV-0051", "class": "Valve", "subtype": "Reactor Isolation Ball Valve", "isolation_boundary": "true", "blind": "true"}],
        },
        {
            "id": "P_104_R102_F102", "line_number": '24"-G.104.10044-F01-N', "fluid_code": "G", "piping_class": "F01", "size": "24", "op_p": 61.8, "op_t": 27.7,
            "node": "Node-3: Mercury Guard & Export to Unit 105", "from_id": "EQ_104_R102", "to_id": "EQ_104_F102", "description": "Hg-free dry gas to Treated Gas Filter",
            "components": [{"id": "V_104_BV_R102_OUT", "tag": "104-BV-0052", "class": "Valve", "subtype": "Reactor Outlet Ball Valve", "isolation_boundary": "true", "blind": "true"}],
        },
        {
            "id": "P_104_F102_U105", "line_number": '24"-G.104.10002-F21-C', "fluid_code": "G", "piping_class": "F21", "insulation": "C", "size": "24", "op_p": 61.5, "op_t": 27.7,
            "node": "Node-3: Mercury Guard & Export to Unit 105", "from_id": "EQ_104_F102", "to_id": "U105_DEST", "description": "Dehydrated Hg-free gas exported to Unit 105 Cold Box",
            "components": [],
        },
        {
            "id": "P_104_FLARE", "line_number": '10"-FA9.104.10006-B21-N', "fluid_code": "FA9", "service_type": "RELIEF_TO_FLARE", "piping_class": "B21", "size": "10",
            "node": "Node-2: Molecular Sieve Dehydration & Regeneration", "from_id": "EQ_104_R101A", "to_id": "FLARE_FA9_104", "description": "Driers PSV & BDV header to HP Flare FA9",
            "components": [],
        },
    ],
    "instrumentation": [
        {"id": "I_104_AI0033", "tag": "104-AI-0033A/B/C", "variable": "Analysis (H2O)", "function": "AE/AI/AAH", "alarms": "AAH, AAHH", "safety_level": "PCS/SD3-104", "setpoint": "0.1 ppmv H2O", "measures": ["EQ_104_R101A", "P_104_R101_F101"], "description": "Moisture breakthrough analyzer triggers bed switchover & alarms before ice plugs Unit 105 Cold Box"},
        {"id": "I_104_TIC_H101", "tag": "104-TIC-0045", "variable": "Temperature", "function": "TIC/TAHH", "alarms": "TAH, TAHH", "safety_level": "SD3-104", "setpoint": "300 degC", "measures": ["EQ_104_H101"], "description": "Regeneration furnace outlet high temperature trips fuel gas burners"},
        {"id": "I_104_TIC_E102", "tag": "104-TIC-0009", "variable": "Temperature", "function": "TIC/TALL", "alarms": "TAL, TALL", "setpoint": "18 degC (Hydrate margin)", "measures": ["EQ_104_E102"], "description": "Wet Gas Chiller low temperature alarm against gas hydrate formation"},
        {"id": "I_104_PDI_F101", "tag": "104-PDI-0038", "variable": "DifferentialPressure", "function": "PDT/PDAH", "alarms": "PDAH", "measures": ["EQ_104_F101"], "description": "After-filter dust plugging alarm"},
        {"id": "I_104_AI_HG", "tag": "104-AI-0055", "variable": "Analysis (Hg)", "function": "AE/AI/AAH", "alarms": "AAH", "setpoint": "0.01 ug/Nm3 Hg", "measures": ["EQ_104_R102"], "description": "Mercury breakthrough monitoring downstream of 104-R-102"},
    ],
}

UNIT_105_SPEC: dict[str, Any] = {
    "unit_number": "105",
    "unit_name": "Ethane Recovery (Cryogenic NGL / Turbo-Expander)",
    "trains": "4 Identical Trains (Train 1 modeled)",
    "description": "Cools dry sweet gas to -35 degC in 36.1 MW Aluminum Cold Box (105-E-101), expands vapor through Turbo-Expander (105-X-101) to -66.5 degC / 30.4 bara, separates Sales Gas (93.3% CH4) overhead from C2+ liquids in Demethanizer (105-C-101 at -87 degC), and splits Ethane Cut (91.8% C2 to Unit 116) from C3+ NGL (to Unit 107) in Deethanizer (105-C-102).",
    "hazards_summary": "Cryogenic temperatures (-87 degC, brittle fracture of carbon steel if cold liquid enters warm lines), CO2 freeze-out in Demethanizer, Cold Box aluminum thermal shock / perlite box gas leak (monitored by GD), Turbo-Expander overspeed / compressor surge, JT Upset mode transition.",
    "drawings": [
        "PFD-6340S-105-0020-0001-Rev.10",
        "PID-6340S-105-0030-0101-Rev.11",
        "PID-6340S-105-0030-0103-Rev.10",
    ],
    "equipment": [
        {"id": "U104_SRC", "tag": "UNIT-104-DRY-GAS", "class": "PackageUnit", "service": "Dry Hg-Free Gas from Unit 104", "node": "Node-1: Cryogenic Cold Box & Feed Flash", "op_p": 61.5, "op_t": 27.7, "fluid": "Dry Sweet Gas"},
        {"id": "EQ_105_E101", "tag": "105-E-101", "class": "HeatExchanger", "service": "Cryogenic Cold Box (Brazed Aluminum Plate-Fin, 36.1 MW, Perlite+N2)", "node": "Node-1: Cryogenic Cold Box & Feed Flash", "design_p": 82.0, "op_p": 60.5, "design_t": "-110/+65", "op_t": -35.0, "fluid": "Dry Gas / Cryogenic NGL / Propane", "cryogenic": "true", "insulation": "C", "notes": "Perlite filled, N2 purged, GD gas detector on vent, emergency hatch, ME spray nozzles"},
        {"id": "EQ_105_D101", "tag": "105-D-101", "class": "Drum", "service": "Feed Flash K.O. Drum", "node": "Node-1: Cryogenic Cold Box & Feed Flash", "design_p": 82.0, "op_p": 60.5, "design_t": "-80/+65", "op_t": -35.0, "fluid": "Chilled Gas + Heavy NGL Liquid", "cryogenic": "true", "insulation": "C"},
        {"id": "EQ_105_X101", "tag": "105-X-101", "class": "Expander", "service": "Feed Gas Turbo-Expander (293.3 t/h, 30 bar drop)", "node": "Node-2: Turbo-Expander / Compressor & JT Bypass", "design_p": 82.0, "op_p": 30.4, "design_t": "-130/+80", "op_t": -66.5, "fluid": "Cryogenic Expanding Gas", "cryogenic": "true", "insulation": "C", "notes": "Mechanically coupled to 105-K-101 via UCP 105-XK-101; parallel JT bypass PV-0041C/D"},
        {"id": "EQ_105_K101", "tag": "105-K-101", "class": "Compressor", "service": "Treated Gas Compressor (376.3 t/h, Driven by 105-X-101)", "node": "Node-2: Turbo-Expander / Compressor & JT Bypass", "design_p": 47.0, "op_p": 33.0, "design_t": "0/+85", "op_t": 49.4, "fluid": "Lean Sales Gas (93.3% CH4)", "notes": "Equipped with Anti-Surge control & Mokveld check valve"},
        {"id": "EQ_105_C101", "tag": "105-C-101", "class": "Column", "service": "Demethanizer Column (31 Trays, -87 degC Top / +28 degC Bottom)", "node": "Node-3: Demethanizer Column & Reboiler", "design_p": 40.0, "op_p": 30.0, "design_t": "-110/+85", "op_t": -87.0, "fluid": "CH4 Overhead / C2+ Liquid Bottom", "cryogenic": "true", "insulation": "C"},
        {"id": "EQ_105_E103", "tag": "105-E-103", "class": "HeatExchanger", "service": "Demethanizer LP Steam Reboiler", "node": "Node-3: Demethanizer Column & Reboiler", "design_p": 40.0, "op_p": 30.2, "op_t": 28.4, "fluid": "C2+ NGL / LP Steam (SL)"},
        {"id": "EQ_105_P101", "tag": "105-P-101A/B", "class": "Pump", "service": "Deethanizer Transfer Pumps", "node": "Node-4: Deethanizer & Ethane/NGL Export", "design_p": 45.0, "op_p": 30.6, "op_t": 39.2, "fluid": "C2+ NGL Liquid", "notes": "API Seal Plan 11+53M+61"},
        {"id": "EQ_105_C102", "tag": "105-C-102", "class": "Column", "service": "Deethanizer Column (39 Trays)", "node": "Node-4: Deethanizer & Ethane/NGL Export", "design_p": 40.0, "op_p": 30.5, "op_t": 12.2, "fluid": "Ethane Overhead / C3+ NGL Bottom", "insulation": "C"},
        {"id": "EQ_105_E105", "tag": "105-E-105", "class": "HeatExchanger", "service": "Deethanizer Condenser (Propane PR)", "node": "Node-4: Deethanizer & Ethane/NGL Export", "design_p": 40.0, "op_p": 30.5, "op_t": 8.8, "fluid": "Ethane Vapor / Propane Refrigerant", "insulation": "C"},
        {"id": "EQ_105_D102", "tag": "105-D-102", "class": "Drum", "service": "Deethanizer Reflux Drum", "node": "Node-4: Deethanizer & Ethane/NGL Export", "design_p": 40.0, "op_p": 30.0, "op_t": 8.8, "fluid": "Ethane Cut (91.8% C2, 5.4% CO2)", "insulation": "C"},
        {"id": "EQ_105_E104", "tag": "105-E-104", "class": "HeatExchanger", "service": "Deethanizer Reboiler (LP Steam)", "node": "Node-4: Deethanizer & Ethane/NGL Export", "design_p": 40.0, "op_p": 30.8, "op_t": 108.5, "fluid": "C3+ NGL / LP Steam (SL)", "insulation": "H"},
        {"id": "EQ_105_E106", "tag": "105-E-106", "class": "HeatExchanger", "service": "Ethane Heater (Propane Warm)", "node": "Node-4: Deethanizer & Ethane/NGL Export", "design_p": 40.0, "op_p": 29.5, "op_t": 43.0, "fluid": "Ethane Product Gas"},
        {"id": "U106_EXPORT", "tag": "UNIT-106-EXPORT-GAS", "class": "PackageUnit", "service": "Sales Gas to Unit 106 Export Compressors", "node": "Node-2: Turbo-Expander / Compressor & JT Bypass", "op_p": 33.0, "op_t": 49.4, "fluid": "Sales Gas (93.3% CH4)"},
        {"id": "U116_ETHANE", "tag": "UNIT-116-ETHANE", "class": "PackageUnit", "service": "Ethane Cut Export to Unit 116 Decarbonation", "node": "Node-4: Deethanizer & Ethane/NGL Export", "op_p": 29.5, "op_t": 43.0, "fluid": "Ethane Cut (91.8% C2)"},
        {"id": "U107_NGL", "tag": "UNIT-107-FRACTIONATION", "class": "PackageUnit", "service": "C3+ Hydrocarbons Export to Unit 107", "node": "Node-4: Deethanizer & Ethane/NGL Export", "op_p": 30.8, "op_t": 93.0, "fluid": "C3+ NGL"},
        {"id": "FLARE_FC9", "tag": "FC9/FT9-COLD-FLARE", "class": "PackageUnit", "service": "HP Cold Flare FC9 & MP Cold Flare FT9", "node": "Safety Relief & Flare", "fluid": "Cryogenic Flare Gas", "cryogenic": "true"},
    ],
    "piping": [
        {
            "id": "P_105_FEED", "line_number": '24"-G.105.10001-F21-C', "fluid_code": "G", "piping_class": "F21", "insulation": "C", "size": "24", "op_p": 61.5, "op_t": 27.7,
            "node": "Node-1: Cryogenic Cold Box & Feed Flash", "from_id": "U104_SRC", "to_id": "EQ_105_E101", "description": "Dehydrated feed gas from Unit 104 into Cold Box",
            "components": [
                {"id": "V_105_ESDV0001", "tag": "105-ESDV-0001", "class": "ControlValve", "subtype": "Inlet ESDV", "fail_pos": "FC", "tso": "true", "full_bore": "true", "interlock": "ESD1-105/USS-105", "isolation_boundary": "true", "dbb": "true", "blind": "true"},
                {"id": "V_105_SDV0001", "tag": "105-SDV-0001", "class": "ControlValve", "subtype": "Inlet SDV", "fail_pos": "FC", "tso": "true", "interlock": "SD2-105", "isolation_boundary": "true"},
            ],
        },
        {
            "id": "P_105_E101_D101", "line_number": '24"-G.105.10001-G46-C', "fluid_code": "G", "piping_class": "G46", "insulation": "C", "size": "24", "op_p": 60.5, "op_t": -35.0,
            "node": "Node-1: Cryogenic Cold Box & Feed Flash", "from_id": "EQ_105_E101", "to_id": "EQ_105_D101", "description": "Chilled -35 degC gas from Cold Box to Feed Flash KO Drum",
            "components": [{"id": "V_105_PSV_CB", "tag": "105-PSV-0010", "class": "SafetyValve", "subtype": "Cold Box Thermal/Overpressure PSV to FC9", "set_p": 82.0, "car_seal": "CSO"}],
        },
        {
            "id": "P_105_D101_X101", "line_number": '20"-G.105.10002-G46-C', "fluid_code": "G", "piping_class": "G46", "insulation": "C", "size": "20", "op_p": 60.5, "op_t": -35.0,
            "node": "Node-2: Turbo-Expander / Compressor & JT Bypass", "from_id": "EQ_105_D101", "to_id": "EQ_105_X101", "description": "Cold vapor feed to Turbo-Expander 105-X-101 (and parallel JT bypass PV-0041C/D)",
            "components": [
                {"id": "V_105_SDV0041", "tag": "105-SDV-0041", "class": "ControlValve", "subtype": "Expander Quick-Closing Trip Valve", "fail_pos": "FC", "tso": "true", "interlock": "UCP-105-XK-101/SD3", "isolation_boundary": "true", "dbb": "true"},
                {"id": "V_105_PV0041", "tag": "105-PV-0041C/D", "class": "ControlValve", "subtype": "Parallel JT Bypass Control Valves (50% each)", "fail_pos": "FC", "notes": "Auto-opens in JT Upset mode if 105-X-101 trips"},
            ],
        },
        {
            "id": "P_105_X101_C101", "line_number": '20"-HC.105.10006-D46-C', "fluid_code": "HC", "piping_class": "D46", "insulation": "C", "size": "20", "op_p": 30.4, "op_t": -66.5,
            "node": "Node-3: Demethanizer Column & Reboiler", "from_id": "EQ_105_X101", "to_id": "EQ_105_C101", "description": "Expanded -66.5 degC two-phase stream to Demethanizer tray 24",
            "components": [{"id": "V_105_BV_X101_OUT", "tag": "105-BV-0046", "class": "Valve", "subtype": "Cryogenic Ball Valve (Cavity Vented)", "isolation_boundary": "true", "blind": "true"}],
        },
        {
            "id": "P_105_D101_LIQ_C101", "line_number": '12"-L.105.10001-G46-C', "fluid_code": "L", "piping_class": "G46", "insulation": "C", "size": "12", "op_p": 29.9, "op_t": -48.5,
            "node": "Node-3: Demethanizer Column & Reboiler", "from_id": "EQ_105_D101", "to_id": "EQ_105_C101", "description": "Feed Flash KO liquid expanded via LV valve to Demethanizer tray 17",
            "components": [{"id": "V_105_LV_D101", "tag": "105-LV-0020", "class": "ControlValve", "subtype": "Cryogenic Level/JT Valve", "fail_pos": "FC"}],
        },
        {
            "id": "P_105_C101_OVHD", "line_number": '24"-G.105.10001-D46-C', "fluid_code": "G", "piping_class": "D46", "insulation": "C", "size": "24", "op_p": 30.0, "op_t": -87.0,
            "node": "Node-3: Demethanizer Column & Reboiler", "from_id": "EQ_105_C101", "to_id": "EQ_105_E101", "description": "-87 degC Demethanizer overhead sales gas back through Cold Box (105-E-102/101)",
            "components": [{"id": "V_105_PSV_C101", "tag": "105-PSV-0060", "class": "SafetyValve", "subtype": "Cryogenic PSV to FC9", "set_p": 40.0, "car_seal": "CSO"}],
        },
        {
            "id": "P_105_CB_K101", "line_number": '28"-G.105.10011-D01-N', "fluid_code": "G", "piping_class": "D01", "size": "28", "op_p": 28.3, "op_t": 33.8,
            "node": "Node-2: Turbo-Expander / Compressor & JT Bypass", "from_id": "EQ_105_E101", "to_id": "EQ_105_K101", "description": "Warmed lean sales gas to Treated Gas Compressor 105-K-101 suction",
            "components": [{"id": "V_105_MOV0051", "tag": "105-MOV-0051", "class": "ControlValve", "subtype": "Compressor Suction MOV", "isolation_boundary": "true", "blind": "true"}],
        },
        {
            "id": "P_105_K101_U106", "line_number": '24"-G.105.10014-D01-N', "fluid_code": "G", "piping_class": "D01", "size": "24", "op_p": 33.0, "op_t": 49.4,
            "node": "Node-2: Turbo-Expander / Compressor & JT Bypass", "from_id": "EQ_105_K101", "to_id": "U106_EXPORT", "description": "Compressed Sales Gas to Unit 106 Export Gas Compression",
            "components": [
                {"id": "V_105_CHK_K101", "tag": "105-CHK-0055", "class": "CheckValve", "subtype": "Mokveld Low-dP Check Valve"},
                {"id": "V_105_ESDV0055", "tag": "105-ESDV-0055", "class": "ControlValve", "subtype": "Export ESDV", "fail_pos": "FC", "tso": "true", "full_bore": "true", "interlock": "ESD1-105", "isolation_boundary": "true", "dbb": "true", "blind": "true"},
                {"id": "V_105_BDV0055", "tag": "105-BDV-0055", "class": "ControlValve", "subtype": "Compressor Loop BDV to FC9", "fail_pos": "FO", "tso": "true", "interlock": "EDP1-105"},
            ],
        },
        {
            "id": "P_105_C101_E103", "line_number": '14"-L.105.10030-D46-C', "fluid_code": "L", "piping_class": "D46", "insulation": "C", "size": "14", "op_p": 30.2, "op_t": 28.4,
            "node": "Node-3: Demethanizer Column & Reboiler", "from_id": "EQ_105_C101", "to_id": "EQ_105_E103", "description": "Demethanizer bottom reboiler circuit (LP Steam)",
            "components": [{"id": "V_105_TV_E103", "tag": "105-TV-0070", "class": "ControlValve", "subtype": "LP Steam Temp Control Valve", "fail_pos": "FC"}],
        },
        {
            "id": "P_105_C101_P101", "line_number": '10"-L.105.10032-D46-C', "fluid_code": "L", "piping_class": "D46", "insulation": "C", "size": "10", "op_p": 30.2, "op_t": 38.7,
            "node": "Node-4: Deethanizer & Ethane/NGL Export", "from_id": "EQ_105_C101", "to_id": "EQ_105_P101", "description": "C2+ NGL bottom liquid to Deethanizer Transfer Pumps",
            "components": [{"id": "V_105_BV_P101", "tag": "105-BV-0072", "class": "Valve", "subtype": "Suction Ball Valve", "isolation_boundary": "true"}],
        },
        {
            "id": "P_105_P101_C102", "line_number": '10"-L.105.10034-D46-C', "fluid_code": "L", "piping_class": "D46", "insulation": "C", "size": "10", "op_p": 30.6, "op_t": 39.2,
            "node": "Node-4: Deethanizer & Ethane/NGL Export", "from_id": "EQ_105_P101", "to_id": "EQ_105_C102", "description": "C2+ feed into Deethanizer tray 27/28",
            "components": [{"id": "V_105_LV_C101", "tag": "105-LV-0075", "class": "ControlValve", "subtype": "Demethanizer Bottom Level Control", "fail_pos": "FC", "isolation_boundary": "true"}],
        },
        {
            "id": "P_105_C102_E105", "line_number": '12"-G.105.10040-D46-C', "fluid_code": "G", "piping_class": "D46", "insulation": "C", "size": "12", "op_p": 30.5, "op_t": 12.2,
            "node": "Node-4: Deethanizer & Ethane/NGL Export", "from_id": "EQ_105_C102", "to_id": "EQ_105_E105", "description": "Deethanizer overhead Ethane vapor to Propane Condenser",
            "components": [{"id": "V_105_PSV_C102", "tag": "105-PSV-0080", "class": "SafetyValve", "subtype": "Deethanizer PSV to FC9", "set_p": 40.0, "car_seal": "CSO"}],
        },
        {
            "id": "P_105_E105_D102", "line_number": '10"-HC.105.10042-D46-C', "fluid_code": "HC", "piping_class": "D46", "insulation": "C", "size": "10", "op_p": 30.0, "op_t": 8.8,
            "node": "Node-4: Deethanizer & Ethane/NGL Export", "from_id": "EQ_105_E105", "to_id": "EQ_105_D102", "description": "Condensed ethane + vapor to Reflux Drum",
            "components": [],
        },
        {
            "id": "P_105_D102_E106", "line_number": '8"-G.105.10044-D46-C', "fluid_code": "G", "piping_class": "D46", "insulation": "C", "size": "8", "op_p": 30.0, "op_t": 8.8,
            "node": "Node-4: Deethanizer & Ethane/NGL Export", "from_id": "EQ_105_D102", "to_id": "EQ_105_E106", "description": "Ethane vapor product to Ethane Heater",
            "components": [{"id": "V_105_PV_C102", "tag": "105-PV-0085", "class": "ControlValve", "subtype": "Deethanizer Pressure Control", "fail_pos": "FO", "isolation_boundary": "true"}],
        },
        {
            "id": "P_105_E106_U116", "line_number": '8"-G.105.10046-D01-N', "fluid_code": "G", "piping_class": "D01", "size": "8", "op_p": 29.5, "op_t": 43.0,
            "node": "Node-4: Deethanizer & Ethane/NGL Export", "from_id": "EQ_105_E106", "to_id": "U116_ETHANE", "description": "Warmed Ethane Cut (91.8% C2) exported to Unit 116",
            "components": [{"id": "V_105_SDV_ETH", "tag": "105-SDV-0088", "class": "ControlValve", "subtype": "Ethane Export SDV", "fail_pos": "FC", "tso": "true", "interlock": "ESD1-105", "isolation_boundary": "true"}],
        },
        {
            "id": "P_105_C102_U107", "line_number": '8"-L.105.10050-D01-H', "fluid_code": "L", "piping_class": "D01", "insulation": "H", "size": "8", "op_p": 30.8, "op_t": 93.0,
            "node": "Node-4: Deethanizer & Ethane/NGL Export", "from_id": "EQ_105_C102", "to_id": "U107_NGL", "description": "C3+ NGL product from Deethanizer bottom (via 105-E-104) to Unit 107",
            "components": [
                {"id": "V_105_LV_C102", "tag": "105-LV-0090", "class": "ControlValve", "subtype": "Deethanizer Bottom Level Control", "fail_pos": "FC"},
                {"id": "V_105_SDV_NGL", "tag": "105-SDV-0092", "class": "ControlValve", "subtype": "NGL Export SDV", "fail_pos": "FC", "tso": "true", "interlock": "ESD1-105", "isolation_boundary": "true", "dbb": "true"},
            ],
        },
        {
            "id": "P_105_FLARE", "line_number": '24"-FC9.105.10001-B46-N', "fluid_code": "FC9", "service_type": "RELIEF_TO_FLARE", "piping_class": "B46", "size": "24",
            "node": "Node-1: Cryogenic Cold Box & Feed Flash", "from_id": "EQ_105_E101", "to_id": "FLARE_FC9", "description": "Cryogenic relief & blowdown header to HP Cold Flare FC9",
            "components": [],
        },
    ],
    "instrumentation": [
        {"id": "I_105_GD5406", "tag": "105-GD-5406", "variable": "GasDetection", "function": "GD/AAHH", "alarms": "AAH, AAHH", "safety_level": "F&G/ESD1-105", "measures": ["EQ_105_E101"], "trips": ["V_105_ESDV0001"], "description": "Hydrocarbon gas detector on Cold Box perlite casing vent detects internal aluminum core leak"},
        {"id": "I_105_PT0041", "tag": "105-PT-0041A/B/C", "variable": "Pressure", "function": "PIC (2oo3 Voting)", "voting": "2oo3", "alarms": "PAH, PAHH", "safety_level": "SD3-105", "measures": ["P_105_D101_X101"], "controls": ["V_105_PV0041"], "description": "2oo3 pressure transmitters controlling JT bypass valves PV-0041C/D on expander trip"},
        {"id": "I_105_UCP", "tag": "105-XK-101 (UCP)", "variable": "Speed/Vibration/Surge", "function": "UCP Trip & Anti-Surge", "alarms": "SAHH, VAHH", "safety_level": "SD3-105", "measures": ["EQ_105_X101", "EQ_105_K101"], "trips": ["V_105_SDV0041"], "description": "Expander/Compressor UCP handles overspeed, bearing vibration, and anti-surge protection"},
        {"id": "I_105_TT_CB", "tag": "105-TT-0006", "variable": "Temperature", "function": "TI/TALL", "alarms": "TAL, TALL", "safety_level": "SD3-105", "setpoint": "-100 degC", "measures": ["EQ_105_E101", "EQ_105_C101"], "description": "Cryogenic low temperature protection against CO2 freeze-out and thermal shock"},
        {"id": "I_105_TT_K101", "tag": "105-TT-0054", "variable": "Temperature", "function": "TI/TAHH/TALL", "alarms": "TAHH, TALL", "safety_level": "SD3-105", "setpoint": "0 / 85 degC", "measures": ["EQ_105_K101"], "trips": ["V_105_ESDV0055"], "description": "Protects carbon-steel downstream export piping from cryogenic gas ingress (brittle fracture)"},
    ],
}

ALL_UNITS = [UNIT_101_SPEC, UNIT_102_SPEC, UNIT_104_SPEC, UNIT_105_SPEC]


def generate_all_dexpi_files(output_dir: str | Path) -> list[Path]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    filenames = {
        "101": "unit_101_gas_treatment.xml",
        "102": "unit_102_meg_regeneration.xml",
        "104": "unit_104_dehydration_mercury.xml",
        "105": "unit_105_ethane_recovery.xml",
    }
    written: list[Path] = []
    for spec in ALL_UNITS:
        tree = build_dexpi_xml(spec)
        path = out / filenames[spec["unit_number"]]
        tree.write(str(path), pretty_print=True, xml_declaration=True, encoding="UTF-8")
        written.append(path)
    return written


if __name__ == "__main__":
    base = Path(__file__).parent / "data" / "dexpi"
    files = generate_all_dexpi_files(base)
    for f in files:
        print(f"Generated DEXPI Proteus XML: {f}")
