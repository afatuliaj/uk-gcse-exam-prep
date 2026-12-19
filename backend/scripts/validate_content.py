"""Validate authored question pools for correctness and app compatibility.

Checks the things that silently break the app or teach the wrong thing:
  - MCQ correct_answer actually appears in options
  - calculation questions carry numeric_answer / tolerance, and obey the units-marks rule
  - structured marking_points sum to the stated marks
  - no em/en dashes (house style), no double-encoded mojibake
  - every subcategory has enough questions to be masterable (3 correct = mastered)
  - no duplicate question_text within a file
  - difficulty labels match the level (GCSE vs A-Level)

Usage:
  python scripts/validate_content.py                 # all pools
  python scripts/validate_content.py mathematics     # only files starting "mathematics"
Exit code 1 if any ERROR-level issue is found (warnings do not fail the run).
"""
import glob
import json
import os
import sys
from collections import Counter

POOLS = os.path.join(os.path.dirname(__file__), "..", "data", "pools")

VALID_TYPES = {"mcq", "calculation", "structured", "short_answer", "extended", "multi_part"}
DIFF_BY_LEVEL = {"GCSE": {"foundation", "higher"}, "A-Level": {"AS", "A2"}}
REQUIRED = ("question_text", "question_type", "correct_answer", "explanation", "marks", "difficulty", "subcategory")
MIN_PER_SUBCATEGORY = 2


def check_file(path, errors, warnings):
    base = os.path.basename(path)
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        errors.append(f"{base}: unreadable JSON ({e})")
        return 0
    level = d.get("year_group", "")
    qs = d.get("questions", [])
    if not qs:
        errors.append(f"{base}: no questions")
        return 0

    seen_text = {}
    subcounts = Counter()

    for i, q in enumerate(qs):
        where = f"{base}[{i}]"
        for f in REQUIRED:
            if q.get(f) in (None, ""):
                errors.append(f"{where}: missing required field '{f}'")
        qt = q.get("question_type")
        if qt not in VALID_TYPES:
            errors.append(f"{where}: bad question_type '{qt}'")
        marks = q.get("marks")
        if not isinstance(marks, int) or marks < 1:
            errors.append(f"{where}: marks must be a positive int (got {marks!r})")

        text = (q.get("question_text") or "").strip()
        if text:
            if text in seen_text:
                errors.append(f"{where}: duplicate question_text (same as index {seen_text[text]})")
            else:
                seen_text[text] = i
        sub = q.get("subcategory")
        if sub:
            subcounts[sub] += 1

        # house style / encoding
        blob = json.dumps(q, ensure_ascii=False)
        for bad, name in (("—", "em dash"), ("–", "en dash")):
            if bad in blob:
                errors.append(f"{where}: contains {name}")
        for moji in ("Â", "Ã", "â€"):
            if moji in blob:
                errors.append(f"{where}: mojibake '{moji}' (double-encoded UTF-8)")

        diffs = DIFF_BY_LEVEL.get(level)
        if diffs and q.get("difficulty") not in diffs:
            errors.append(f"{where}: difficulty '{q.get('difficulty')}' invalid for {level} (expect {sorted(diffs)})")

        parts = q.get("parts") or []
        if parts:
            labels = [p.get("label") for p in parts]
            if len(set(labels)) != len(labels):
                errors.append(f"{where}: duplicate part labels {labels}")
            tot = 0
            for pi, part in enumerate(parts):
                pw = f"{where}.parts[{pi}]"
                for f in ("label", "text"):
                    if not part.get(f):
                        errors.append(f"{pw}: missing '{f}'")
                pm = part.get("marks")
                if not isinstance(pm, int) or pm < 1:
                    errors.append(f"{pw}: marks must be a positive int (got {pm!r})")
                else:
                    tot += pm
                ptype = part.get("question_type")
                if ptype not in VALID_TYPES:
                    errors.append(f"{pw}: bad question_type '{ptype}'")
                if ptype == "mcq":
                    popts = part.get("options") or []
                    if len(popts) != 4:
                        errors.append(f"{pw}: mcq part needs exactly 4 options")
                    elif part.get("correct_answer") not in popts:
                        errors.append(f"{pw}: mcq part correct_answer not among options")
                elif ptype == "calculation":
                    if not isinstance(part.get("numeric_answer"), (int, float)):
                        errors.append(f"{pw}: calculation part needs a numeric numeric_answer")
                    if part.get("unit") and (pm or 0) < 2:
                        errors.append(f"{pw}: has unit '{part.get('unit')}' so its marks must be >= 2")
                if not part.get("correct_answer"):
                    errors.append(f"{pw}: missing correct_answer")
            if tot != marks:
                errors.append(f"{where}: parts sum to {tot} marks but question marks = {marks}")
            if len(parts) < 2:
                errors.append(f"{where}: a multi-part question needs at least 2 parts")

        if parts:
            pass  # answers live on the parts, checked above

        elif qt == "mcq":
            opts = q.get("options") or []
            if len(opts) != 4:
                errors.append(f"{where}: mcq needs exactly 4 options (got {len(opts)})")
            ca = q.get("correct_answer")
            if opts and ca not in opts:
                errors.append(f"{where}: mcq correct_answer not among options -> {ca!r}")
            if len(set(opts)) != len(opts):
                errors.append(f"{where}: mcq has duplicate options")

        elif qt == "calculation":
            if not isinstance(q.get("numeric_answer"), (int, float)):
                errors.append(f"{where}: calculation needs a numeric numeric_answer")
            if "tolerance" not in q:
                warnings.append(f"{where}: calculation has no tolerance (defaults to exact)")
            unit = q.get("unit")
            if unit and (marks or 0) < 2:
                errors.append(f"{where}: has unit '{unit}' so marks must be >= 2 (units rule)")
            ca = str(q.get("correct_answer", ""))
            if unit and unit not in ca:
                warnings.append(f"{where}: correct_answer {ca!r} does not show its unit '{unit}'")

        elif qt == "structured":
            mps = q.get("marking_points") or []
            if not mps:
                errors.append(f"{where}: structured needs marking_points")
            else:
                tot = sum(mp.get("marks", 0) for mp in mps)
                if tot != marks:
                    errors.append(f"{where}: marking_points sum to {tot}, but marks = {marks}")

        elif qt == "short_answer":
            if not (q.get("accepted_answers") or []):
                warnings.append(f"{where}: short_answer has no accepted_answers")

        elif qt == "extended":
            if not q.get("self_mark"):
                warnings.append(f"{where}: extended should set self_mark true")

    for sub, n in sorted(subcounts.items()):
        if n < MIN_PER_SUBCATEGORY:
            warnings.append(f"{base}: subcategory '{sub}' has only {n} question(s); needs >= {MIN_PER_SUBCATEGORY} to be masterable")
    return len(qs)


def main():
    prefix = sys.argv[1] if len(sys.argv) > 1 else ""
    files = sorted(glob.glob(os.path.join(POOLS, f"{prefix}*.json")))
    errors, warnings = [], []
    total = 0
    for f in files:
        total += check_file(f, errors, warnings)
    print(f"files: {len(files)}   questions: {total}")
    if warnings:
        print(f"\nWARNINGS ({len(warnings)}):")
        for w in warnings[:60]:
            print("  -", w)
        if len(warnings) > 60:
            print(f"  ... and {len(warnings)-60} more")
    if errors:
        print(f"\nERRORS ({len(errors)}):")
        for e in errors[:80]:
            print("  -", e)
        if len(errors) > 80:
            print(f"  ... and {len(errors)-80} more")
        return 1
    print("\nNo content errors.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
