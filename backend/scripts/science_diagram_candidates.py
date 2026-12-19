"""Build a manifest of science questions that plausibly warrant a figure.

Writes one JSON manifest per subject to scripts/_candidates/. Each entry is
{file, index, subcategory, question_text, hint} so an annotation pass can work
from a focused list instead of re-reading all 780 science questions.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(__file__)
POOLS = os.path.join(HERE, "..", "data", "pools")
OUT = os.path.join(HERE, "_candidates")

# hint -> regex. Order matters: first match wins.
RULES = [
    ("punnett", r"punnett|genetic cross|crossed with|are crossed|genotypes? of the offspring|monohybrid"),
    ("reaction_profile", r"activation energy|exothermic|endothermic|energy (?:level )?profile|enthalpy (?:change|profile)|catalyst (?:lowers|provides)"),
    ("line_graph:decay", r"half.life|decay curve|activity (?:of|falls)|undecayed nuclei|count rate"),
    ("line_graph:rise", r"volume of (?:gas|hydrogen|carbon dioxide) (?:produced|collected)|mass (?:loss|of gas)|rate of reaction.*time|product formed"),
    ("line_graph:peak", r"optimum (?:temperature|pH)|enzyme activity|rate of (?:an )?enzyme|denatur"),
    ("line_graph:s_curve", r"population growth|titration curve|sigmoid|growth curve"),
    ("line_graph:linear", r"hooke.s law|extension.*force|current.*potential difference|directly proportional|ohmic"),
    ("circuit", r"circuit|resistor|ammeter|voltmeter|in series|in parallel|internal resistance|e\.?m\.?f\.?"),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    totals = {}
    for subj in ("physics", "chemistry", "biology"):
        rows = []
        for f in sorted(glob.glob(os.path.join(POOLS, f"{subj}_*.json"))):
            d = json.load(open(f, encoding="utf-8"))
            for i, q in enumerate(d.get("questions", [])):
                if q.get("diagram_spec"):
                    continue  # already has a figure
                t = q.get("question_text", "")
                for hint, pat in RULES:
                    if re.search(pat, t, re.I):
                        rows.append(
                            {
                                "file": os.path.basename(f),
                                "index": i,
                                "subcategory": q.get("subcategory", ""),
                                "marks": q.get("marks"),
                                "question_text": t,
                                "hint": hint,
                            }
                        )
                        break
        path = os.path.join(OUT, f"{subj}_candidates.json")
        json.dump(rows, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        totals[subj] = len(rows)
        by_hint = {}
        for r in rows:
            by_hint[r["hint"]] = by_hint.get(r["hint"], 0) + 1
        print(f"{subj}: {len(rows)} candidates -> {path}")
        for k, v in sorted(by_hint.items(), key=lambda kv: -kv[1]):
            print(f"    {v:4d}  {k}")
    print("TOTAL candidates:", sum(totals.values()))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
