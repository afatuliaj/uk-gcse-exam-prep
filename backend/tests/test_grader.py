"""Unit tests for the deterministic grader."""
from services import grader


def q(**kw):
    base = dict(question_text="", question_type="", marks=1, correct_answer="")
    base.update(kw)
    return base


def test_mcq_letter_or_text():
    question = q(
        question_type="mcq",
        options=["A) 10", "B) 24", "C) 30", "D) 40"],
        correct_answer="B) 24",
        marks=2,
    )
    assert grader.grade(question, "B")["is_correct"] is True
    assert grader.grade(question, "B) 24")["score"] == 2
    assert grader.grade(question, "24")["is_correct"] is True
    assert grader.grade(question, "C")["is_correct"] is False
    assert grader.grade(question, "B")["correct_answer"] == "B) 24"


def test_numeric_tolerance():
    question = q(
        question_type="calculation",
        numeric_answer=44, tolerance=1, marks=3, correct_answer="44 cm",
    )
    assert grader.grade(question, "44")["score"] == 3
    assert grader.grade(question, "the perimeter is 44 cm")["is_correct"] is True
    assert grader.grade(question, "45")["is_correct"] is True  # within tolerance 1
    assert grader.grade(question, "50")["is_correct"] is False
    assert grader.grade(question, "no number here")["score"] == 0


def test_numeric_fraction():
    question = q(question_type="calculation", numeric_answer=0.5, tolerance=0.001, marks=1)
    assert grader.grade(question, "1/2")["is_correct"] is True


def test_accepted_short_answer():
    question = q(
        question_type="short_answer",
        accepted_answers=["photosynthesis"], marks=1, correct_answer="photosynthesis",
    )
    assert grader.grade(question, "Photosynthesis")["is_correct"] is True
    assert grader.grade(question, "respiration")["is_correct"] is False


def test_marking_points_partial_credit():
    question = q(
        question_type="structured", marks=3, correct_answer="",
        marking_points=[
            {"text": "surface area", "marks": 1, "accepted_variants": ["surface area"]},
            {"text": "temperature", "marks": 1, "accepted_variants": ["temperature", "heat"]},
            {"text": "concentration", "marks": 1, "accepted_variants": ["concentration"]},
        ],
    )
    r = grader.grade(question, "Increasing the surface area and temperature speeds it up")
    assert r["score"] == 2
    assert r["is_correct"] is True  # threshold for 3 marks is 1.5


def test_essay_self_mark():
    question = q(question_type="extended", marks=6, self_mark=True, model_answer="Model essay")
    first = grader.grade(question, "my essay")
    assert first["self_assess"] is True and first["model_answer"] == "Model essay"
    scored = grader.grade(question, "my essay", self_score=4)
    assert scored["score"] == 4 and scored["is_correct"] is True
    assert grader.grade(question, "my essay", self_score=10)["score"] == 6  # clamped to marks


def test_numeric_requires_unit():
    question = q(question_type="calculation", numeric_answer=44, tolerance=0, unit="cm", marks=2, correct_answer="44 cm")
    assert grader.grade(question, "44 cm")["score"] == 2
    assert grader.grade(question, "44")["score"] == 1  # right value, missing unit
    assert grader.grade(question, "44")["max_marks"] == 2
    assert grader.grade(question, "40 cm")["score"] == 0  # wrong value


def test_numeric_unit_variants_and_pound():
    area = q(question_type="calculation", numeric_answer=112, tolerance=0, unit="cm²", marks=2, correct_answer="112 cm²")
    assert grader.grade(area, "112 cm2")["score"] == 2
    assert grader.grade(area, "112cm^2")["score"] == 2
    assert grader.grade(area, "112")["score"] == 1
    money = q(question_type="calculation", numeric_answer=68, tolerance=0, unit="£", marks=2, correct_answer="£68")
    assert grader.grade(money, "£68")["score"] == 2
    assert grader.grade(money, "68 pounds")["score"] == 2
    assert grader.grade(money, "68")["score"] == 1


def test_numeric_no_unit_required():
    question = q(question_type="calculation", numeric_answer=32, tolerance=0, marks=1, correct_answer="32")
    assert grader.grade(question, "32")["score"] == 1  # no unit set → value alone is full marks


def test_numeric_scientific_notation():
    q1 = q(question_type="calculation", numeric_answer=3.74e-18, tolerance=0, unit="J", marks=2,
           correct_answer="3.74 x 10⁻¹⁸ J")
    assert grader.grade(q1, "3.74 x 10⁻¹⁸ J")["score"] == 2  # unicode superscripts
    assert grader.grade(q1, "3.74e-18 J")["score"] == 2       # e-notation
    assert grader.grade(q1, "3.74 × 10^-18 J")["score"] == 2  # caret form
    assert grader.grade(q1, "3.74 x 10⁻¹⁸")["score"] == 1     # right value, missing unit
    q2 = q(question_type="calculation", numeric_answer=2.5e9, tolerance=0, unit="Hz", marks=2,
           correct_answer="2.5 × 10⁹ Hz")
    assert grader.grade(q2, "2.5 × 10⁹ Hz")["score"] == 2
