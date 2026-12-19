"""Make AQA question stems read like real AQA papers.

Measured across six full AQA 8300 (GCSE) papers, AQA never uses "Calculate" or "Find"
as a command word at GCSE; it uses "Work out" for essentially every calculation
instruction. Edexcel and OCR do use both.

IMPORTANT: this is a GCSE-only rule. AQA's A-Level papers (7357) use "Find" freely
("Find u", "Find the tension in the rod"), so A-Level files are deliberately excluded.

Only rewrites the command word at the START of a sentence, so phrases like
"find the value of x" mid-sentence, or "Find" inside a quoted student's method,
are left alone. Prints every change for review.

Usage:  python scripts/normalise_aqa_command_words.py [--apply]
Without --apply it is a dry run.
"""
import glob
import json
import os
import re
import sys

POOLS = os.path.join(os.path.dirname(__file__), "..", "data", "pools")

# Sentence-initial command word -> AQA replacement.
RULES = [
    (re.compile(r"(^|(?<=[.!?]\s))Calculate\b"), "Work out"),
    (re.compile(r"(^|(?<=[.!?]\s))Find\b"), "Work out"),
    (re.compile(r"(^|(?<=[.!?]\n))Calculate\b"), "Work out"),
    (re.compile(r"(^|(?<=[.!?]\n))Find\b"), "Work out"),
]


def fix(text: str):
    out = text
    for pat, rep in RULES:
        out = pat.sub(lambda m: (m.group(1) or "") + rep, out)
    return out


def main():
    apply = "--apply" in sys.argv
    changed = 0
    files_touched = 0
    for path in sorted(glob.glob(os.path.join(POOLS, "mathematics_gcse_aqa_*.json"))):
        d = json.load(open(path, encoding="utf-8"))
        n = 0
        for q in d.get("questions", []):
            before = q.get("question_text", "")
            after = fix(before)
            if after != before:
                n += 1
                changed += 1
                print(f"  {os.path.basename(path)}: {before[:70]!r}\n    -> {after[:70]!r}")
                q["question_text"] = after
        if n and apply:
            json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            files_touched += 1
    print(f"\n{changed} stem(s) would change" + (f"; wrote {files_touched} file(s)" if apply else " (dry run, pass --apply to write)"))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
