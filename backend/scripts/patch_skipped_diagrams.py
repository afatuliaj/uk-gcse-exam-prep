"""One-off: attach diagrams to questions the first pass skipped, now that the grid
auto-fits (negatives/large coords) and right_triangle/triangle are generalised.
Genuinely un-plottable questions (3D vectors, unknown-component, abstract gradient
with no located line) are intentionally left without a figure.
"""
import json
import os

POOLS = os.path.join(os.path.dirname(__file__), "..", "data", "pools")


def cg(points=None, lines=None):
    p = {}
    if points:
        p["points"] = points
    if lines:
        p["lines"] = lines
    return ("coordinate_grid", p)


def pt(x, y, label=None):
    d = {"x": x, "y": y}
    if label:
        d["label"] = label
    return d


PATCHES = {
    "mathematics_alevel_aqa_coordinate_geometry.json": {
        0: cg(lines=[{"from": [0, 6], "to": [4, 0]}]),  # line 3x+2y=12
        1: cg(points=[pt(-2, 1, "A"), pt(3, 13, "B")], lines=[{"from": [-2, 1], "to": [3, 13]}]),
    },
    "mathematics_alevel_edexcel_coordinate_geometry.json": {
        3: cg(points=[pt(-1, 5, "A"), pt(3, -3, "B")], lines=[{"from": [-1, 5], "to": [3, -3]}]),
        4: cg(points=[pt(2, -1, "A"), pt(6, 7, "B")], lines=[{"from": [2, -1], "to": [6, 7]}]),
    },
    "mathematics_alevel_ocr_coordinate_geometry.json": {
        0: cg(points=[pt(2, 5, "A"), pt(6, 13, "B")], lines=[{"from": [2, 5], "to": [6, 13]}]),
        4: cg(points=[pt(2, 7, "A"), pt(5, 16, "B")], lines=[{"from": [2, 7], "to": [5, 16]}]),
    },
    "mathematics_alevel_aqa_vectors.json": {
        2: cg(points=[pt(2, 3, "A"), pt(7, 15, "B")], lines=[{"from": [2, 3], "to": [7, 15]}]),
        3: cg(points=[pt(4, 3, "a"), pt(2, -5, "b")], lines=[{"from": [0, 0], "to": [4, 3]}, {"from": [0, 0], "to": [2, -5]}]),
        4: cg(points=[pt(6, -8, "p")], lines=[{"from": [0, 0], "to": [6, -8]}]),
        5: cg(points=[pt(3, 2, "A"), pt(9, 10, "B")], lines=[{"from": [3, 2], "to": [9, 10]}]),
    },
    "mathematics_alevel_edexcel_vectors.json": {
        1: cg(points=[pt(5, -12, "v")], lines=[{"from": [0, 0], "to": [5, -12]}]),
        5: cg(points=[pt(2, 5, "A"), pt(7, -3, "B")], lines=[{"from": [2, 5], "to": [7, -3]}]),
    },
    "mathematics_alevel_ocr_vectors.json": {
        4: cg(points=[pt(5, 2, "a"), pt(1, -3, "b")], lines=[{"from": [0, 0], "to": [5, 2]}, {"from": [0, 0], "to": [1, -3]}]),
    },
    "mathematics_gcse_edexcel_geometry_and_measures.json": {
        3: ("right_triangle", {"height": 8, "hyp": 17, "angle": "?", "unit": "cm"}),  # opp 8, hyp 17, find angle
    },
    "mathematics_gcse_ocr_geometry_and_measures.json": {
        0: ("triangle", {"angles": {"a": 40, "b": 65, "c": "?"}}),  # angle-sum
        5: ("right_triangle", {"hyp": 12, "angle": 30, "height": "?", "unit": "cm"}),  # hyp 12, angle 30, find opp
    },
}


def main():
    for fname, patches in PATCHES.items():
        path = os.path.join(POOLS, fname)
        d = json.load(open(path, encoding="utf-8"))
        Q = d["questions"]
        for i, (kind, params) in patches.items():
            if Q[i].get("diagram_spec"):
                print(f"  SKIP (already has diagram): {fname}[{i}]")
                continue
            Q[i]["diagram_kind"] = kind
            Q[i]["diagram_spec"] = {"type": kind, "params": params}
        json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(f"patched {fname}: {sorted(patches)}")


if __name__ == "__main__":
    main()
