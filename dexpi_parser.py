"""
DEXPI Proteus XML Parser & Process Knowledge Graph Engine.

Reads any DEXPI 1.3 / Proteus XML 4.1 PlantModel file (including custom uploaded
DEXPI XML files) and builds a structured NetworkX MultiDiGraph supporting:
  1. Automatic HAZOP Node partitioning & context extraction for LLMs
  2. Upstream / downstream impact propagation (for HAZOP & MOC)
  3. Automatic Safeguard discovery (PSV, PRV, ESDV, SDV, BDV, Check Valves, SIS/ESD loops)
  4. Boundary Isolation Cut-Set analysis (for Maintenance LOTO & Blinding Plans)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from lxml import etree
import networkx as nx


def _local_name(tag: str) -> str:
    if "}" in tag:
        return tag.split("}", 1)[1]
    return tag


def _extract_generic_attrs(el: etree._Element) -> dict[str, Any]:
    attrs: dict[str, Any] = {}
    for child in el:
        if _local_name(child.tag) == "GenericAttributes":
            for ga in child:
                if _local_name(ga.tag) == "GenericAttribute":
                    name = ga.attrib.get("Name")
                    val = ga.attrib.get("Value", "")
                    fmt = ga.attrib.get("Format", "string")
                    if not name:
                        continue
                    if fmt == "double":
                        try:
                            attrs[name] = float(val)
                        except ValueError:
                            attrs[name] = val
                    else:
                        attrs[name] = val
    return attrs


@dataclass
class DexpiPlantGraph:
    """In-memory structured representation of a parsed DEXPI PlantModel."""

    metadata: dict[str, Any] = field(default_factory=dict)
    equipment: dict[str, dict[str, Any]] = field(default_factory=dict)
    piping: dict[str, dict[str, Any]] = field(default_factory=dict)
    components: dict[str, dict[str, Any]] = field(default_factory=dict)
    instrumentation: dict[str, dict[str, Any]] = field(default_factory=dict)
    graph: nx.MultiDiGraph = field(default_factory=nx.MultiDiGraph)
    raw_xml: str = ""

    def list_nodes(self) -> list[dict[str, Any]]:
        """Group equipment and piping by ProcessNode for systematic HAZOP study."""
        nodes_map: dict[str, dict[str, Any]] = {}
        for eq_id, eq in self.equipment.items():
            node_name = eq.get("ProcessNode") or "Node-General"
            if node_name == "Safety Relief & Flare":
                continue
            entry = nodes_map.setdefault(
                node_name,
                {"name": node_name, "equipment": [], "lines": [], "safeguards": [], "instruments": []},
            )
            entry["equipment"].append(eq)

        for pipe_id, pipe in self.piping.items():
            node_name = pipe.get("ProcessNode") or "Node-General"
            if node_name not in nodes_map:
                continue
            nodes_map[node_name]["lines"].append(pipe)
            for comp in pipe.get("components", []):
                if _is_safeguard_component(comp):
                    nodes_map[node_name]["safeguards"].append(comp)

        for inst_id, inst in self.instrumentation.items():
            targets = set(inst.get("measures", []) + inst.get("controls", []) + inst.get("trips", []))
            for node_name, entry in nodes_map.items():
                node_eq_ids = {e["id"] for e in entry["equipment"]}
                node_pipe_ids = {p["id"] for p in entry["lines"]}
                node_comp_ids = {c["id"] for p in entry["lines"] for c in p.get("components", [])}
                if targets & (node_eq_ids | node_pipe_ids | node_comp_ids):
                    entry["instruments"].append(inst)

        return list(nodes_map.values())

    def get_upstream_downstream(self, target_id: str, max_depth: int = 4) -> dict[str, Any]:
        """Trace upstream sources and downstream destinations across physical process lines."""
        if target_id not in self.graph:
            return {"target": target_id, "upstream": [], "downstream": [], "connected_lines": []}

        # Build process-only subgraph
        proc_g = nx.DiGraph()
        for u, v, data in self.graph.edges(data=True):
            if data.get("edge_type") in ("PROCESS_FLOW", "RELIEF_TO_FLARE", "DRAIN", "UTILITY"):
                proc_g.add_edge(u, v, **data)

        upstream_ids: list[str] = []
        downstream_ids: list[str] = []
        if target_id in proc_g:
            for node, dist in nx.single_source_shortest_path_length(proc_g.reverse(), target_id, cutoff=max_depth).items():
                if node != target_id:
                    upstream_ids.append(node)
            for node, dist in nx.single_source_shortest_path_length(proc_g, target_id, cutoff=max_depth).items():
                if node != target_id:
                    downstream_ids.append(node)

        connected_lines = []
        for pid, p in self.piping.items():
            if p["from_id"] == target_id or p["to_id"] == target_id:
                connected_lines.append(p)

        return {
            "target": self.equipment.get(target_id, {"id": target_id}),
            "upstream": [self.equipment[i] for i in upstream_ids if i in self.equipment],
            "downstream": [self.equipment[i] for i in downstream_ids if i in self.equipment],
            "connected_lines": connected_lines,
        }

    def get_equipment_safeguards(self, eq_id: str) -> dict[str, list[dict[str, Any]]]:
        """Collect all PSVs, ESDVs/SDVs, BDVs, Check Valves, and Instrumentation linked to an equipment item."""
        valves: list[dict[str, Any]] = []
        instruments: list[dict[str, Any]] = []
        related_ids = {eq_id}

        for pid, p in self.piping.items():
            if p["from_id"] == eq_id or p["to_id"] == eq_id:
                related_ids.add(pid)
                for c in p.get("components", []):
                    related_ids.add(c["id"])
                    valves.append({**c, "line_number": p["line_number"], "direction": "OUTLET" if p["from_id"] == eq_id else "INLET", "service_type": p.get("service_type", "PROCESS_FLOW")})

        for iid, inst in self.instrumentation.items():
            targets = set(inst.get("measures", []) + inst.get("controls", []) + inst.get("trips", []))
            if targets & related_ids:
                instruments.append(inst)

        return {"valves": valves, "instruments": instruments}

    def build_llm_context_for_node(self, node_name: str) -> dict[str, Any]:
        """Serialize a DEXPI HAZOP node into a compact, rich JSON context for LLM prompting."""
        nodes = {n["name"]: n for n in self.list_nodes()}
        node = nodes.get(node_name)
        if not node:
            raise ValueError(f"Process node not found: {node_name}")

        return {
            "plant_metadata": self.metadata,
            "node_name": node["name"],
            "equipment": [
                {
                    "tag": e["tag"],
                    "class": e["class"],
                    "service": e.get("Service", ""),
                    "design_pressure_barg": e.get("DesignPressureBarg"),
                    "operating_pressure_bara": e.get("OperatingPressureBara"),
                    "design_temp_c": e.get("DesignTempC"),
                    "operating_temp_c": e.get("OperatingTempC"),
                    "fluid": e.get("Fluid", ""),
                    "sour_or_toxic": e.get("ToxicOrSour", "false"),
                    "cryogenic": e.get("Cryogenic", "false"),
                    "notes": e.get("Notes", ""),
                }
                for e in node["equipment"]
            ],
            "piping_segments": [
                {
                    "line_number": p["line_number"],
                    "from": self.equipment.get(p["from_id"], {}).get("tag", p["from_id"]),
                    "to": self.equipment.get(p["to_id"], {}).get("tag", p["to_id"]),
                    "service_type": p.get("service_type"),
                    "fluid_code": p.get("FluidCode"),
                    "piping_class": p.get("PipingClassCode"),
                    "operating_p_bara": p.get("OperatingPressureBara"),
                    "operating_t_c": p.get("OperatingTempC"),
                    "inline_components": [
                        {
                            "tag": c["tag"],
                            "class": c["class"],
                            "subtype": c.get("SubType", ""),
                            "fail_pos": c.get("FailPosition", ""),
                            "set_p_barg": c.get("SetPressureBarg"),
                            "interlock": c.get("InterlockLevel", ""),
                            "car_seal": c.get("CarSeal", ""),
                            "tso": c.get("TightShutOff", "false"),
                        }
                        for c in p.get("components", [])
                    ],
                }
                for p in node["lines"]
            ],
            "instrumentation_and_interlocks": [
                {
                    "tag": i["tag"],
                    "variable": i.get("Variable"),
                    "function": i.get("Function"),
                    "alarms": i.get("Alarms"),
                    "safety_level": i.get("SafetyLevel"),
                    "voting": i.get("Voting"),
                    "setpoint": i.get("Setpoint"),
                    "description": i.get("Description"),
                }
                for i in node["instruments"]
            ],
        }

    def to_visualization_json(self) -> dict[str, Any]:
        """Export graph nodes and edges formatted for the interactive frontend canvas."""
        vis_nodes = []
        for eq_id, eq in self.equipment.items():
            vis_nodes.append(
                {
                    "id": eq_id,
                    "tag": eq["tag"],
                    "kind": "equipment",
                    "class": eq["class"],
                    "service": eq.get("Service", ""),
                    "node_group": eq.get("ProcessNode", "General"),
                    "op_p": eq.get("OperatingPressureBara"),
                    "op_t": eq.get("OperatingTempC"),
                    "design_p": eq.get("DesignPressureBarg"),
                    "fluid": eq.get("Fluid", ""),
                    "sour": str(eq.get("ToxicOrSour", "false")).lower() == "true",
                    "cryogenic": str(eq.get("Cryogenic", "false")).lower() == "true",
                    "notes": eq.get("Notes", ""),
                }
            )

        vis_edges = []
        for pid, p in self.piping.items():
            vis_edges.append(
                {
                    "id": pid,
                    "source": p["from_id"],
                    "target": p["to_id"],
                    "line_number": p["line_number"],
                    "service_type": p.get("service_type", "PROCESS_FLOW"),
                    "fluid_code": p.get("FluidCode", ""),
                    "piping_class": p.get("PipingClassCode", ""),
                    "op_p": p.get("OperatingPressureBara"),
                    "op_t": p.get("OperatingTempC"),
                    "sour": str(p.get("SourService", "false")).lower() == "true",
                    "description": p.get("Description", ""),
                    "components": p.get("components", []),
                }
            )

        return {
            "metadata": self.metadata,
            "nodes": vis_nodes,
            "edges": vis_edges,
            "instrumentation": list(self.instrumentation.values()),
            "hazop_nodes": [
                {
                    "name": n["name"],
                    "equipment_count": len(n["equipment"]),
                    "line_count": len(n["lines"]),
                    "instrument_count": len(n["instruments"]),
                    "equipment_tags": [e["tag"] for e in n["equipment"]],
                }
                for n in self.list_nodes()
            ],
            "stats": {
                "equipment": len(self.equipment),
                "piping_systems": len(self.piping),
                "inline_components": len(self.components),
                "instrumentation_loops": len(self.instrumentation),
            },
        }


def _is_safeguard_component(comp: dict[str, Any]) -> bool:
    cls = comp.get("class", "")
    tag = comp.get("tag", "").upper()
    if cls in ("SafetyValve", "CheckValve"):
        return True
    if any(k in tag for k in ("PSV", "PRV", "TSV", "ESDV", "SDV", "BDV", "CHK")):
        return True
    if comp.get("InterlockLevel"):
        return True
    return False


def parse_dexpi_xml(source: str | Path | bytes) -> DexpiPlantGraph:
    """Parse a DEXPI Proteus XML file path or XML bytes/string into a DexpiPlantGraph."""
    if isinstance(source, Path) or (isinstance(source, str) and not source.lstrip().startswith("<")):
        raw_bytes = Path(source).read_bytes()
    elif isinstance(source, str):
        raw_bytes = source.encode("utf-8")
    else:
        raw_bytes = source

    root = etree.fromstring(raw_bytes)
    pg = DexpiPlantGraph(raw_xml=raw_bytes.decode("utf-8", errors="replace"))

    for child in root:
        lname = _local_name(child.tag)

        if lname == "PlantInformation":
            meta = dict(child.attrib)
            meta.update(_extract_generic_attrs(child))
            meta.setdefault("UnitNumber", meta.get("ProjectCode", ""))
            meta.setdefault("UnitName", meta.get("ModelName", ""))
            meta.setdefault("UnitDescription", meta.get("ProjectDescription", ""))
            pg.metadata = meta

        elif lname == "Equipment":
            eq_id = child.attrib.get("ID") or child.attrib.get("TagName") or f"eq_{len(pg.equipment)}"
            ga = _extract_generic_attrs(child)
            tag = child.attrib.get("TagName") or ga.get("TagNameAssignmentClass") or eq_id
            eq_data = {
                "id": eq_id,
                "tag": tag,
                "class": child.attrib.get("ComponentClass", "Equipment"),
                "uri": child.attrib.get("ComponentClassURI", ""),
                **ga,
            }
            pg.equipment[eq_id] = eq_data
            pg.graph.add_node(eq_id, kind="equipment", **eq_data)

        elif lname == "PipingNetworkSystem":
            p_id = child.attrib.get("ID") or f"pipe_{len(pg.piping)}"
            ga = _extract_generic_attrs(child)
            line_num = ga.get("LineNumber") or child.attrib.get("TagName") or p_id
            from_id, to_id = "", ""
            inline_comps: list[dict[str, Any]] = []

            for sub in child:
                if _local_name(sub.tag) == "PipingNetworkSegment":
                    seg_ga = _extract_generic_attrs(sub)
                    ga.update({k: v for k, v in seg_ga.items() if k not in ga})
                    for seg_child in sub:
                        sc_name = _local_name(seg_child.tag)
                        if sc_name == "Connection":
                            from_id = seg_child.attrib.get("FromID", from_id)
                            to_id = seg_child.attrib.get("ToID", to_id)
                        elif sc_name == "PipingComponent":
                            c_id = seg_child.attrib.get("ID") or f"comp_{len(pg.components)}"
                            c_ga = _extract_generic_attrs(seg_child)
                            c_tag = seg_child.attrib.get("TagName") or c_ga.get("TagNameAssignmentClass") or c_id
                            comp_data = {
                                "id": c_id,
                                "tag": c_tag,
                                "class": seg_child.attrib.get("ComponentClass", "Valve"),
                                "uri": seg_child.attrib.get("ComponentClassURI", ""),
                                "pipe_id": p_id,
                                **c_ga,
                            }
                            inline_comps.append(comp_data)
                            pg.components[c_id] = comp_data

            pipe_data = {
                "id": p_id,
                "line_number": line_num,
                "from_id": from_id,
                "to_id": to_id,
                "service_type": ga.get("ServiceType", "PROCESS_FLOW"),
                "components": inline_comps,
                **ga,
            }
            pg.piping[p_id] = pipe_data
            if from_id and to_id:
                pg.graph.add_edge(
                    from_id,
                    to_id,
                    key=p_id,
                    edge_type=pipe_data["service_type"],
                    line_number=line_num,
                    pipe_id=p_id,
                )

        elif lname == "ProcessInstrumentationFunction":
            i_id = child.attrib.get("ID") or f"inst_{len(pg.instrumentation)}"
            ga = _extract_generic_attrs(child)
            i_tag = child.attrib.get("TagName") or ga.get("TagNameAssignmentClass") or i_id
            measures, controls, trips = [], [], []
            for sub in child:
                if _local_name(sub.tag) == "Association":
                    atype = sub.attrib.get("Type", "")
                    item_id = sub.attrib.get("ItemID", "")
                    if not item_id:
                        continue
                    if atype in ("measures", "refers to"):
                        measures.append(item_id)
                    elif atype in ("actuates", "is connected to"):
                        controls.append(item_id)
                    elif atype in ("triggers_safety_trip", "is logically connected to"):
                        trips.append(item_id)

            inst_data = {
                "id": i_id,
                "tag": i_tag,
                "class": child.attrib.get("ComponentClass", "ProcessInstrumentationFunction"),
                "measures": measures,
                "controls": controls,
                "trips": trips,
                **ga,
            }
            pg.instrumentation[i_id] = inst_data
            pg.graph.add_node(i_id, kind="instrument", **inst_data)
            for m in measures:
                pg.graph.add_edge(i_id, m, edge_type="MEASURES")
            for c in controls:
                pg.graph.add_edge(i_id, c, edge_type="CONTROLS")
            for t in trips:
                pg.graph.add_edge(i_id, t, edge_type="TRIPS_ESD")

    return pg
