"""Diagram Generator: Graphviz se connection diagram banata hai"""
import graphviz
import re
from .config import DIAGRAM_DIR

def make_pin_diagram(project_name: str, connections: list[dict]) -> str:
    dot = graphviz.Digraph(format="png", engine="neato")
    dot.attr(rankdir="LR", bgcolor="white")
    dot.node("BOARD", project_name, shape="box", style="filled",
             fillcolor="#00A3A3", fontcolor="white")

    comps = {}
    for c in connections:
        comps.setdefault(c["component"], set()).add(c["comp_pin"])

    for comp, pins in comps.items():
        pin_str = "|".join(f"<{p}>{p}" for p in pins)
        dot.node(comp, f"{{ {comp} | {{ {pin_str} }} }}",
                 shape="record", style="filled", fillcolor="#FFA500")

    for c in connections:
        dot.edge(f"BOARD:{c['board_pin']}", f"{c['component']}:{c['comp_pin']}",
                 color=c.get("color", "blue"), penwidth="2")

    out = DIAGRAM_DIR / project_name.replace(" ", "_")
    dot.render(str(out), cleanup=True)
    return str(out) + ".png"

def parse_connections_from_ai(ai_text: str) -> list[dict]:
    pattern = r"\|\s*([A-Z0-9_]+)\s*\|\s*([A-Za-z0-9_ ]+)\s*\|\s*([a-z]+)\s*\|"
    matches = re.findall(pattern, ai_text)
    comp_map = {
        "ENA": "L298N", "ENB": "L298N", "IN1": "L298N", "IN2": "L298N",
        "IN3": "L298N", "IN4": "L298N", "TRIG": "HC-SR04", "ECHO": "HC-SR04",
    }
    out = []
    for bp, cp, color in matches[:15]:
        comp = next((v for k, v in comp_map.items() if k.lower() in cp.lower()), "Module")
        out.append({"board_pin": bp, "component": comp, "comp_pin": cp, "color": color})
    return out