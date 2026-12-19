"""Deterministic grading against an authored mark scheme — no runtime LLM.

The marking intelligence is authored ahead of time (accepted answers, numeric tolerance,
marking points with accepted variants). At runtime we match the student's answer to that
scheme. Extended essays are self-marked against the model answer.

grade() returns a dict: {is_correct, score, feedback, correct_answer, max_marks} and, for
self-mark questions awaiting a score, {self_assess: True, model_answer, marking_points}.
"""
import math
import re
from typing import Any, Dict, List, Optional


# Students type on a keyboard; our content uses proper typography. Fold the two
# together before any text comparison, or "x² + 3x − 40" never matches the
# "x^2 + 3x - 40" a student actually types.
_TEXT_FOLD = str.maketrans({
    "−": "-", "–": "-", "—": "-",       # minus sign and dashes -> hyphen
    "×": "x", "·": "x",                  # multiplication signs
    "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4",
    "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9",
    "’": "'", "‘": "'", "“": '"', "”": '"',
    "^": "",                             # so cm^2, cm² and cm2 all agree
})


def _norm(s: Optional[str]) -> str:
    return re.sub(r"\s+", " ", (s or "").translate(_TEXT_FOLD).strip().lower())


_SUPERSCRIPT = str.maketrans({
    "⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5",
    "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁻": "-", "⁺": "+",
})


_SAFE_EXPR = re.compile(r"^[0-9+\-*/(). ]+$")


def _extract_exact(t: str) -> Optional[float]:
    """Evaluate an exact-form answer containing pi and/or a square root.

    Handles the shapes A-Level papers actually ask for: pi, 2pi, pi/2, 3pi/4,
    root3, 2root3, root3/2. Returns None if the text has neither symbol, or if
    the rewritten expression is not a plain arithmetic string.
    """
    if "π" not in t and "√" not in t:
        return None
    s = t
    # implicit multiplication: 2π -> 2*π, 2√3 -> 2*√3
    s = re.sub(r"(\d)\s*(?=[π√])", r"\1*", s)
    # √n -> (n**0.5)   (also handles √(n))
    s = re.sub(r"√\s*\(\s*(\d+(?:\.\d+)?)\s*\)", r"(\1**0.5)", s)
    s = re.sub(r"√\s*(\d+(?:\.\d+)?)", r"(\1**0.5)", s)
    s = s.replace("π", f"({math.pi})")
    # the rewritten form only ever contains digits and arithmetic, so check it directly
    if not _SAFE_EXPR.match(s.strip()):
        return None
    try:
        val = eval(s, {"__builtins__": {}}, {})  # noqa: S307 - input restricted to arithmetic above
        return float(val)
    except Exception:  # noqa: BLE001
        return None


def _extract_number(s: Optional[str]) -> Optional[float]:
    """First numeric value in a string. Handles commas, £/$/%, fractions a/b, and
    scientific notation (3.74e-18, 2.5 × 10⁹, 4.0 x 10^-7)."""
    if not s:
        return None
    t = s.translate(_SUPERSCRIPT)
    t = (t.replace(",", "").replace("£", "").replace("$", "").replace("%", "")
         .replace("−", "-").replace("×", "x").replace("·", "x").replace("*", "x").lower())
    # Exam papers write thousands with a space ("60 000"). Without this, that reads as 60.
    t = re.sub(r"(?<=\d)[  ](?=\d{3}(?!\d))", "", t)
    # a x 10^b (also matches "a x 10b" once superscripts are flattened)
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*x\s*10\s*\^?\s*([+-]?\d+)", t)
    if m:
        try:
            return float(m.group(1)) * (10.0 ** int(m.group(2)))
        except ValueError:
            pass
    # python-style e-notation
    m = re.search(r"-?\d+(?:\.\d+)?e[+-]?\d+", t)
    if m:
        try:
            return float(m.group())
        except ValueError:
            pass
    # exact forms: A-Level questions demand answers like 2√3, π/2 or 3π/4, and a student
    # typing the exact value must not be marked wrong.
    exact = _extract_exact(t)
    if exact is not None:
        return exact
    frac = re.search(r"(-?\d+(?:\.\d+)?)\s*/\s*(-?\d+(?:\.\d+)?)", t)
    if frac:
        try:
            den = float(frac.group(2))
            if den != 0:
                return float(frac.group(1)) / den
        except ValueError:
            pass
    m = re.search(r"-?\d+(?:\.\d+)?", t)
    return float(m.group()) if m else None


def _option_letter(s: Optional[str]) -> Optional[str]:
    m = re.match(r"\s*([A-Da-d])\b[\).:\-]?", s or "")
    return m.group(1).upper() if m else None


def _option_text(s: Optional[str]) -> str:
    return re.sub(r"^\s*[A-Da-d]\s*[\).:\-]\s*", "", s or "").strip()


def _threshold(marks: int) -> float:
    """A question counts as "correct" for accuracy when at least half the marks are earned."""
    return max(1.0, marks / 2.0)


def _grade_mcq(q: Dict[str, Any], user: str, marks: int) -> Dict[str, Any]:
    correct = q.get("correct_answer", "")
    un, cn = _norm(user), _norm(correct)
    cl, ul = _option_letter(correct), _option_letter(user)
    ct = _norm(_option_text(correct))
    hit = bool(un) and (
        un == cn
        or (cl and ul and cl == ul)
        or (ct and un == ct)
    )
    score = marks if hit else 0
    fb = "Correct." if hit else f"Not quite. The correct answer is {correct}."
    return {"is_correct": hit, "score": score, "feedback": fb}


def _canon_units(s: str) -> str:
    s = _norm(s).replace(" ", "")
    return s.replace("²", "2").replace("^2", "2").replace("³", "3").replace("^3", "3")


def _has_unit(answer: str, unit: str) -> bool:
    """Does the answer include the required unit? £ is matched as a symbol/word."""
    if not unit:
        return True
    u = _canon_units(unit)
    if u in ("£", "gbp", "pound", "pounds"):
        a = _norm(answer)
        return "£" in a or "pound" in a
    return u in _canon_units(answer)


def _grade_numeric(q: Dict[str, Any], user: str, marks: int) -> Dict[str, Any]:
    target = q.get("numeric_answer")
    tol = q.get("tolerance")
    tol = float(tol) if tol is not None else 1e-9
    got = _extract_number(user)
    target_val = float(target) if target is not None else None
    value_ok = (
        got is not None
        and target_val is not None
        and abs(got - target_val) <= max(tol, 1e-6 * abs(target_val))
    )
    if not value_ok:
        expected = q.get("correct_answer") or target
        if got is None:
            fb = f"Couldn't read a number in your answer. Expected {expected}."
        else:
            fb = f"Not quite. Expected {expected}, you gave {got:g}."
        return {"is_correct": False, "score": 0, "feedback": fb}
    # Value is right — check for a required unit (GCSE drops a mark for a missing unit).
    unit = q.get("unit")
    unit_marks = int(q.get("unit_marks", 1) or 0)
    if unit and unit_marks > 0 and not _has_unit(user, unit):
        score = max(0, marks - unit_marks)
        return {
            "is_correct": score >= _threshold(marks) and score > 0,
            "score": score,
            "feedback": f"Right value, but you didn't give the unit ({unit}).",
        }
    return {"is_correct": True, "score": marks, "feedback": "Correct."}


def _grade_accepted(q: Dict[str, Any], user: str, marks: int) -> Optional[Dict[str, Any]]:
    accepted = q.get("accepted_answers") or []
    if not accepted:
        return None
    un = _norm(user)
    hit = bool(un) and any(_norm(a) == un or _norm(a) in un for a in accepted)
    score = marks if hit else 0
    fb = "Correct." if hit else f"Model answer: {q.get('correct_answer') or accepted[0]}."
    return {"is_correct": hit, "score": score, "feedback": fb}


def _grade_marking_points(q: Dict[str, Any], user: str, marks: int) -> Dict[str, Any]:
    un = _norm(user)
    points: List[Dict[str, Any]] = q.get("marking_points") or []
    earned, hit_lines, miss_lines = 0, [], []
    for p in points:
        variants = [p.get("text", "")] + list(p.get("accepted_variants") or [])
        matched = any(_norm(v) and _norm(v) in un for v in variants)
        pm = int(p.get("marks", 1))
        if matched:
            earned += pm
            hit_lines.append(f"✓ {p.get('text','')} (+{pm})")
        else:
            miss_lines.append(f"✗ {p.get('text','')}")
    score = min(earned, marks)
    fb_parts = hit_lines + miss_lines
    if q.get("model_answer"):
        fb_parts.append(f"Model answer: {q['model_answer']}")
    return {
        "is_correct": score >= _threshold(marks),
        "score": score,
        "feedback": "\n".join(fb_parts) if fb_parts else (q.get("explanation") or ""),
    }


def grade_parts(q: Dict[str, Any], part_answers: Dict[str, str]) -> Dict[str, Any]:
    """Grade a multi-part question, one lettered part at a time.

    Each part is question-shaped, so it is scored by the same `grade` logic and the
    part scores are summed. Returns a per-part breakdown so the UI can mark each box.
    """
    parts = q.get("parts") or []
    answers = part_answers or {}
    breakdown = []
    score = 0
    max_marks = 0
    for part in parts:
        pmarks = int(part.get("marks", 1) or 1)
        max_marks += pmarks
        given = answers.get(part.get("label", ""), "") or ""
        if given.strip():
            r = grade(dict(part), given)
        else:
            r = {
                "is_correct": False,
                "score": 0,
                "feedback": "Not answered.",
                "correct_answer": part.get("correct_answer") or "",
                "max_marks": pmarks,
            }
        score += int(r.get("score", 0))
        breakdown.append(
            {
                "label": part.get("label", ""),
                "score": int(r.get("score", 0)),
                "max_marks": pmarks,
                "is_correct": bool(r.get("is_correct")),
                "feedback": r.get("feedback", ""),
                "correct_answer": r.get("correct_answer", ""),
            }
        )
    got_all = score >= max_marks and max_marks > 0
    return {
        "is_correct": got_all,
        "score": score,
        "max_marks": max_marks,
        "feedback": f"You scored {score} out of {max_marks} marks.",
        "correct_answer": q.get("correct_answer") or "",
        "parts": breakdown,
    }


def grade(q: Dict[str, Any], user_answer: str, self_score: Optional[int] = None) -> Dict[str, Any]:
    marks = int(q.get("marks", 1) or 1)
    qtype = (q.get("question_type") or "").lower()
    correct_answer = q.get("correct_answer") or q.get("model_answer") or ""

    # Extended essays: self-assessed against the model answer + mark scheme.
    if q.get("self_mark") or qtype == "extended":
        if self_score is None:
            return {
                "is_correct": False,
                "score": 0,
                "feedback": "Mark your answer against the model answer and mark scheme below.",
                "correct_answer": correct_answer,
                "max_marks": marks,
                "self_assess": True,
                "model_answer": q.get("model_answer") or q.get("explanation") or "",
                "marking_points": q.get("marking_points") or [],
            }
        score = max(0, min(int(self_score), marks))
        return {
            "is_correct": score >= _threshold(marks),
            "score": score,
            "feedback": "Self-marked.",
            "correct_answer": correct_answer,
            "max_marks": marks,
        }

    if qtype == "mcq" or q.get("options"):
        result = _grade_mcq(q, user_answer, marks)
    elif q.get("numeric_answer") is not None:
        result = _grade_numeric(q, user_answer, marks)
    elif q.get("marking_points"):
        result = _grade_marking_points(q, user_answer, marks)
    else:
        result = _grade_accepted(q, user_answer, marks)
        if result is None:  # last resort: compare to the correct answer text
            un, cn = _norm(user_answer), _norm(correct_answer)
            hit = bool(un) and bool(cn) and (un == cn or cn in un)
            result = {
                "is_correct": hit,
                "score": marks if hit else 0,
                "feedback": "Correct." if hit else f"Model answer: {correct_answer}",
            }

    result["correct_answer"] = correct_answer
    result["max_marks"] = marks
    return result
