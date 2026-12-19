"""Audit every maths pool for content that its exam board does not actually set.

Each rule below is evidenced from the published specification or from real papers,
and is recorded in GCSE_MATHS_SPEC.md / ALEVEL_MATHS_SPEC.md. Several rules are
LEVEL-SPECIFIC: OCR's Venn-operator ban and AQA's "no Calculate/Find" are GCSE-only
and must NOT be applied to A-Level.

Usage:  python scripts/audit_board_alignment.py
Exit 1 if any violation is found.
"""
import glob
import json
import os
import re
import sys

POOLS = os.path.join(os.path.dirname(__file__), "..", "data", "pools")

# (level, board, label, regex over question_text, applies_to_field)
RULES = [
    # --- OCR GCSE exclusions (OCR J560 published content differences) ---
    ("gcse", "ocr", "stem and leaf (OCR excludes)", r"stem[- ]and[- ]leaf|stem and leaf"),
    ("gcse", "ocr", "frequency polygon (OCR excludes)", r"frequency polygon"),
    ("gcse", "ocr", "f(x) function notation (OCR uses function machines)", r"\bf\s*\(\s*x\s*\)|\bg\s*\(\s*x\s*\)|f⁻¹"),
    ("gcse", "ocr", "iteration formula (OCR uses sign-change)", r"iteration formula|xₙ₊₁|iterative formula"),
    ("gcse", "ocr", "Venn set operators (OCR asks in words)", r"[∩∪]|\bA′|\bB′"),
    # --- Stratified sampling: GCSE-only exclusion. ---
    # Removed from GCSE 9-1 entirely, but it IS A-Level content: Edexcel 9MA0 names it in
    # the spec, and AQA examines the calculation in real papers (7357/3 Jun 2020 Q15).
    # OCR H240 2.01d is the exception -- learners must be able to critique it "but will not
    # be required to carry them out", so only a CALCULATION is off-spec there (checked below).
    ("gcse", None, "stratified sampling (removed from GCSE 9-1)", r"stratified"),
    # --- Capture-recapture is Edexcel Higher only ---
    ("gcse", "aqa", "capture-recapture (Edexcel only)", r"capture[- ]recapture|recapture"),
    ("gcse", "ocr", "capture-recapture (Edexcel only)", r"capture[- ]recapture|recapture"),
    # --- AQA A-Level mechanics: moments are always a horizontal rod, never a ladder ---
    ("alevel", "aqa", "ladder against a wall (AQA uses horizontal rods)", r"\bladder\b"),
]

# AQA GCSE never uses these as a sentence-opening command word.
AQA_GCSE_CMD = re.compile(r"(^|(?<=[.!?]\s))(Calculate|Find)\b")


def board_of(name: str):
    for b in ("aqa", "edexcel", "ocr"):
        if f"_{b}_" in name:
            return b
    return None


def level_of(name: str):
    return "alevel" if "_alevel_" in name else "gcse"


def main():
    issues = []
    for path in sorted(glob.glob(os.path.join(POOLS, "mathematics_*.json"))):
        base = os.path.basename(path)
        board = board_of(base)
        level = level_of(base)
        d = json.load(open(path, encoding="utf-8"))
        for i, q in enumerate(d.get("questions", [])):
            text = q.get("question_text", "") or ""
            blob = text + " " + (q.get("explanation", "") or "")
            for lv, bd, label, pat in RULES:
                if lv and lv != level:
                    continue
                if bd and bd != board:
                    continue
                if re.search(pat, blob, re.I):
                    issues.append(f"{base}[{i}] {label}: {text[:80]}")
            # AQA command words, GCSE only (AQA A-Level uses Find freely)
            if level == "gcse" and board == "aqa" and AQA_GCSE_CMD.search(text):
                issues.append(f"{base}[{i}] AQA GCSE command word (use 'Work out'): {text[:80]}")
            # Multiple choice: only AQA sets it at A-Level
            if level == "alevel" and board != "aqa" and q.get("question_type") == "mcq":
                issues.append(f"{base}[{i}] mcq on {board} A-Level (only AQA uses MCQ)")
            # OCR A-Level may critique stratified sampling but not compute it
            if level == "alevel" and board == "ocr" and re.search(r"stratified", blob, re.I):
                asks_calc = q.get("question_type") == "calculation" or re.search(
                    r"find how many|work out how many|calculate how many|how many .* should be in the sample", text, re.I
                )
                if asks_calc:
                    issues.append(
                        f"{base}[{i}] stratified CALCULATION on OCR A-Level (spec: critique only): {text[:70]}"
                    )
    print(f"violations: {len(issues)}")
    for x in issues:
        print("  -", x)
    return 1 if issues else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
