"""Validate every diagram_spec in the pool files against the DiagramSvg vocabulary.

Run: python scripts/validate_diagrams.py   (from the backend/ dir)
Exits 0 if all specs are renderable, 1 if any issues are found.
"""
import glob
import json
import os
import sys

POOLS = os.path.join(os.path.dirname(__file__), "..", "data", "pools")

SUPPORTED = {
    # maths / shapes
    "rectangle", "right_triangle", "triangle", "circle", "coordinate_grid", "angle", "cuboid", "sector", "polygon",
    # science
    "punnett", "reaction_profile", "line_graph", "circuit", "maxwell_boltzmann",
    # statistics and probability
    "bar_chart", "pie_chart", "histogram", "cumulative_frequency", "box_plot", "scatter",
    "stem_leaf", "two_way_table", "tree_diagram", "frequency_tree", "venn",
}

CURVES = {"decay", "rise", "linear", "peak", "s_curve"}
COMPONENTS = {"resistor", "lamp", "ammeter", "voltmeter", "cell", "switch"}


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _num_or_q(v):
    return _num(v) or v == "?"


def check_spec(kind, spec, issues, where):
    if spec.get("type") != kind:
        issues.append(f"{where}: diagram_kind '{kind}' != diagram_spec.type '{spec.get('type')}'")
    if kind not in SUPPORTED:
        issues.append(f"{where}: unsupported type '{kind}'")
        return
    p = spec.get("params")
    if not isinstance(p, dict):
        issues.append(f"{where}: params missing/not an object")
        return

    if kind == "rectangle":
        for k in ("width", "height"):
            if not _num(p.get(k)):
                issues.append(f"{where}: rectangle.{k} must be a number")
    elif kind == "right_triangle":
        for k in ("base", "height", "hyp"):
            if k in p and not _num_or_q(p[k]):
                issues.append(f"{where}: right_triangle.{k} must be a number or '?'")
        if "angle" in p and not _num_or_q(p["angle"]):
            issues.append(f"{where}: right_triangle.angle must be a number or '?'")
        if "unknown" in p and p["unknown"] not in ("hypotenuse", None):
            issues.append(f"{where}: right_triangle.unknown should be 'hypotenuse'")
        if not any(k in p for k in ("base", "height", "hyp")):
            issues.append(f"{where}: right_triangle needs at least one of base/height/hyp")
    elif kind == "triangle":
        labels = p.get("labels", {})
        angles = p.get("angles", {})
        has_labels = isinstance(labels, dict) and labels
        has_angles = isinstance(angles, dict) and angles
        if not has_labels and not has_angles and "angle" not in p:
            issues.append(f"{where}: triangle needs labels or angles")
        if isinstance(labels, dict):
            for k, v in labels.items():
                if k not in ("ab", "ac", "bc"):
                    issues.append(f"{where}: triangle.labels key '{k}' invalid (ab/ac/bc)")
                if not _num_or_q(v):
                    issues.append(f"{where}: triangle.labels.{k} must be number or '?'")
        if isinstance(angles, dict):
            for k, v in angles.items():
                if k not in ("a", "b", "c"):
                    issues.append(f"{where}: triangle.angles key '{k}' invalid (a/b/c)")
                if not _num_or_q(v):
                    issues.append(f"{where}: triangle.angles.{k} must be number or '?'")
        if "angle" in p and not _num_or_q(p["angle"]):
            issues.append(f"{where}: triangle.angle must be a number or '?'")
    elif kind == "circle":
        if not _num(p.get("radius")):
            issues.append(f"{where}: circle.radius must be a number")
    elif kind == "sector":
        if not _num(p.get("radius")):
            issues.append(f"{where}: sector.radius must be a number")
        if not _num(p.get("angle")):
            issues.append(f"{where}: sector.angle must be a number")
    elif kind == "cuboid":
        for k in ("width", "height", "depth"):
            if not _num(p.get(k)):
                issues.append(f"{where}: cuboid.{k} must be a number")
    elif kind == "polygon":
        s = p.get("sides")
        if not _num(s) or not (3 <= s <= 12):
            issues.append(f"{where}: polygon.sides must be a number 3..12")
        if "side" in p and not _num(p["side"]):
            issues.append(f"{where}: polygon.side must be a number")
    elif kind == "angle":
        if not _num(p.get("degrees")):
            issues.append(f"{where}: angle.degrees must be a number")
    elif kind in ("bar_chart", "pie_chart"):
        cats = p.get("categories")
        vals = p.get("values")
        if not isinstance(cats, list) or not cats:
            issues.append(f"{where}: {kind}.categories must be a non-empty list")
        if not isinstance(vals, list) or not vals or not all(_num(v) for v in vals):
            issues.append(f"{where}: {kind}.values must be a non-empty list of numbers")
        elif isinstance(cats, list) and len(cats) != len(vals):
            issues.append(f"{where}: {kind} has {len(cats)} categories but {len(vals)} values")
    elif kind == "histogram":
        bars = p.get("bars")
        if not isinstance(bars, list) or not bars:
            issues.append(f"{where}: histogram.bars must be a non-empty list")
        else:
            for i, b in enumerate(bars):
                if not isinstance(b, dict) or not all(_num(b.get(k)) for k in ("from", "to", "frequency")):
                    issues.append(f"{where}: histogram.bars[{i}] needs numeric from/to/frequency")
                elif b["to"] <= b["from"]:
                    issues.append(f"{where}: histogram.bars[{i}] has to <= from")
    elif kind in ("cumulative_frequency", "scatter"):
        pts = p.get("points")
        if not isinstance(pts, list) or len(pts) < 2:
            issues.append(f"{where}: {kind}.points needs at least 2 [x,y] pairs")
        else:
            for i, q in enumerate(pts):
                if not (isinstance(q, list) and len(q) == 2 and all(_num(v) for v in q)):
                    issues.append(f"{where}: {kind}.points[{i}] must be [x, y] numbers")
    elif kind == "box_plot":
        plots = p.get("plots") or [p]
        if not isinstance(plots, list) or not plots:
            issues.append(f"{where}: box_plot needs plots or a flat five-figure summary")
        for i, b in enumerate(plots):
            vals = [b.get(k) for k in ("min", "lq", "median", "uq", "max")]
            if not all(_num(v) for v in vals):
                issues.append(f"{where}: box_plot[{i}] needs numeric min/lq/median/uq/max")
            elif not (vals[0] <= vals[1] <= vals[2] <= vals[3] <= vals[4]):
                issues.append(f"{where}: box_plot[{i}] values not in order min<=lq<=median<=uq<=max ({vals})")
    elif kind == "stem_leaf":
        rows = p.get("rows")
        if not isinstance(rows, list) or not rows:
            issues.append(f"{where}: stem_leaf.rows must be a non-empty list")
        else:
            for i, r in enumerate(rows):
                if not isinstance(r, dict) or "stem" not in r or not isinstance(r.get("leaves"), list):
                    issues.append(f"{where}: stem_leaf.rows[{i}] needs stem and a leaves list")
    elif kind == "two_way_table":
        cols = p.get("col_headers")
        rows = p.get("row_headers")
        cells = p.get("cells")
        if not isinstance(cols, list) or not cols:
            issues.append(f"{where}: two_way_table.col_headers must be a non-empty list")
        if not isinstance(rows, list) or not rows:
            issues.append(f"{where}: two_way_table.row_headers must be a non-empty list")
        if not isinstance(cells, list) or (isinstance(rows, list) and len(cells) != len(rows)):
            issues.append(f"{where}: two_way_table.cells must have one row per row_header")
        elif isinstance(cols, list):
            for j, row in enumerate(cells):
                if not isinstance(row, list) or len(row) != len(cols):
                    issues.append(f"{where}: two_way_table.cells[{j}] must have {len(cols)} entries")
    elif kind in ("tree_diagram", "frequency_tree"):
        first = p.get("first")
        if not isinstance(first, list) or len(first) < 2:
            issues.append(f"{where}: {kind}.first needs at least 2 branches")
        second = p.get("second")
        if second is not None:
            if not isinstance(second, list) or (isinstance(first, list) and len(second) != len(first)):
                issues.append(f"{where}: {kind}.second must have one list per first-stage branch")
    elif kind == "venn":
        sets = p.get("sets")
        if not isinstance(sets, list) or len(sets) not in (2, 3):
            issues.append(f"{where}: venn.sets must be a list of 2 or 3 set names")
        if not isinstance(p.get("regions"), dict) or not p.get("regions"):
            issues.append(f"{where}: venn.regions must be a non-empty object")
    elif kind == "punnett":
        for k in ("parent1", "parent2"):
            v = p.get(k)
            # 2 letters = monohybrid (Tt), 4 = dihybrid (RrYy)
            if not isinstance(v, str) or len(v.strip()) not in (2, 4) or not v.strip().isalpha():
                issues.append(f"{where}: punnett.{k}={v!r} must be a 2- or 4-letter genotype e.g. 'Tt' or 'RrYy'")
    elif kind == "reaction_profile":
        t = str(p.get("type", "")).lower()
        if t not in ("exothermic", "endothermic"):
            issues.append(f"{where}: reaction_profile.type must be 'exothermic' or 'endothermic'")
    elif kind == "line_graph":
        c = p.get("curve", "decay")
        if c not in CURVES:
            issues.append(f"{where}: line_graph.curve '{c}' invalid (one of {sorted(CURVES)})")
        for k in ("x_label", "y_label"):
            if k in p and not isinstance(p[k], str):
                issues.append(f"{where}: line_graph.{k} must be a string")
    elif kind == "circuit":
        arr = str(p.get("arrangement", "series"))
        if arr not in ("series", "parallel"):
            issues.append(f"{where}: circuit.arrangement must be 'series' or 'parallel'")
        comps = p.get("components", [])
        if not isinstance(comps, list) or not comps:
            issues.append(f"{where}: circuit.components must be a non-empty list")
        else:
            for i, c in enumerate(comps):
                if not isinstance(c, dict) or c.get("type") not in COMPONENTS:
                    issues.append(f"{where}: circuit.components[{i}].type invalid (one of {sorted(COMPONENTS)})")
    elif kind == "coordinate_grid":
        # Grid auto-fits its range to the plotted coordinates (any sign, 4 quadrants).
        pts = p.get("points", []) or []
        lns = p.get("lines", []) or []
        if not pts and not lns:
            issues.append(f"{where}: coordinate_grid has no points or lines to plot")
        for i, pt in enumerate(pts):
            for k in ("x", "y"):
                v = pt.get(k)
                if not _num(v) or abs(v) > 100:
                    issues.append(f"{where}: point[{i}].{k}={v} must be a number within +/-100")
        for i, ln in enumerate(lns):
            for end in ("from", "to"):
                c = ln.get(end)
                if not (isinstance(c, list) and len(c) == 2 and all(_num(x) and abs(x) <= 100 for x in c)):
                    issues.append(f"{where}: line[{i}].{end}={c} invalid (need [x,y] numbers within +/-100)")


def main():
    issues = []
    total = 0
    withdia = 0
    per_topic = {}
    for f in sorted(glob.glob(os.path.join(POOLS, "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        qs = d.get("questions", [])
        base = os.path.basename(f)
        for i, q in enumerate(qs):
            total += 1
            spec = q.get("diagram_spec")
            kind = q.get("diagram_kind")
            if spec or kind:
                withdia += 1
                per_topic[base] = per_topic.get(base, 0) + 1
                if not spec or not kind:
                    issues.append(f"{base}[{i}]: has one of diagram_kind/diagram_spec but not both")
                    continue
                check_spec(kind, spec, issues, f"{base}[{i}]")
    print(f"questions: {total}   with diagram: {withdia}   files with diagrams: {len(per_topic)}")
    if issues:
        print(f"\nISSUES ({len(issues)}):")
        for x in issues:
            print("  -", x)
        return 1
    print("All diagram specs valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
