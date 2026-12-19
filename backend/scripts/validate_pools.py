"""Validate authored question-pool JSON files before loading.

Checks: valid JSON; subject/level/board/topic match REAL_SUBJECTS_DATA exactly (so the pool
attaches to a real topic); per-question structure by type; the units convention; and that no
em/en dashes slipped in. Prints a summary + any issues. Read-only.

Usage (from backend/):  python scripts/validate_pools.py
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.exam_boards import REAL_SUBJECTS_DATA as D  # noqa: E402

POOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "pools")

UNIT_HINT = re.compile(r"£|\b(cm|mm|km|kg|mol|N|J|W|V|Ω|Pa|Hz|kJ|ml|dm)\b|cm²|cm³|m/s|km/h|g/mol|°C")


def board_topics(subject, yg, board):
    node = D.get(subject, {}).get(yg, {}).get(board)
    if node is None:
        return None
    return node if isinstance(node, list) else node.get("topics", [])


def find_dashes(obj, path=""):
    out = []
    if isinstance(obj, str):
        if "—" in obj or "–" in obj:
            out.append(path or "root")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            out += find_dashes(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += find_dashes(v, f"{path}[{i}]")
    return out


def validate():
    files = sorted(glob.glob(os.path.join(POOLS, "*.json")))
    total_q = 0
    issues = []
    per_subject = {}

    for f in files:
        name = os.path.basename(f)
        try:
            pool = json.load(open(f, encoding="utf-8"))
        except Exception as e:
            issues.append(f"{name}: INVALID JSON — {e}")
            continue

        subj, yg, board, topic = (pool.get(k) for k in ("subject", "year_group", "exam_board", "topic"))
        qs = pool.get("questions", [])
        total_q += len(qs)
        per_subject[f"{subj} {yg}"] = per_subject.get(f"{subj} {yg}", 0) + 1

        topics = board_topics(subj, yg, board)
        if topics is None:
            issues.append(f"{name}: unknown combo {subj}/{yg}/{board}")
        elif topic not in topics:
            issues.append(f"{name}: topic '{topic}' NOT in {subj}/{yg}/{board} list (won't attach)")

        if len(qs) < 4:
            issues.append(f"{name}: only {len(qs)} questions")

        for i, q in enumerate(qs):
            loc = f"{name} q{i + 1}"
            qt = q.get("question_type")
            if not q.get("question_text"):
                issues.append(f"{loc}: missing question_text")
            if "marks" not in q:
                issues.append(f"{loc}: missing marks")
            if qt == "mcq":
                if len(q.get("options") or []) < 2:
                    issues.append(f"{loc}: mcq needs options")
                if not q.get("correct_answer"):
                    issues.append(f"{loc}: mcq needs correct_answer")
            elif qt == "calculation":
                if q.get("numeric_answer") is None:
                    issues.append(f"{loc}: calculation needs numeric_answer")
                ca = str(q.get("correct_answer", ""))
                if UNIT_HINT.search(ca) and not q.get("unit"):
                    issues.append(f"{loc}: '{ca}' looks unit-bearing but no 'unit' field")
                if q.get("unit") and int(q.get("marks", 0)) < 2:
                    issues.append(f"{loc}: has unit but < 2 marks")
            elif qt == "structured":
                mps = q.get("marking_points") or []
                if not mps:
                    issues.append(f"{loc}: structured needs marking_points")
                else:
                    s = sum(int(m.get("marks", 0)) for m in mps)
                    if s != int(q.get("marks", 0)):
                        issues.append(f"{loc}: marking_points sum {s} != marks {q.get('marks')}")
            elif qt == "extended":
                if not q.get("self_mark"):
                    issues.append(f"{loc}: extended should have self_mark=true")
                if not q.get("model_answer"):
                    issues.append(f"{loc}: extended needs model_answer")
                if not 4 <= int(q.get("marks", 0)) <= 30:
                    issues.append(f"{loc}: extended marks {q.get('marks')} outside 4-30")
            elif qt == "short_answer":
                if not q.get("accepted_answers"):
                    issues.append(f"{loc}: short_answer needs accepted_answers")

        for d in find_dashes(pool):
            issues.append(f"{name}: em/en dash at {d}")

    print(f"Pool files: {len(files)}   Total questions: {total_q}")
    print("By subject/level: " + ", ".join(f"{k}={v}" for k, v in sorted(per_subject.items())))
    print(f"\nIssues: {len(issues)}")
    for x in issues:
        print("  -", x)


if __name__ == "__main__":
    validate()
