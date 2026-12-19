"""Pydantic v2 models + the MongoDB collection shapes.

IDs are UUID strings; ``_id`` is always excluded when returning docs. ``Question`` extends
the original with an authored mark scheme (``marking_points`` etc.) and an SVG ``diagram_spec``,
replacing the old base64 ``diagram_url``.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Subject(BaseModel):
    id: str = Field(default_factory=_uuid)
    name: str
    exam_board: str  # AQA | Edexcel | OCR
    year_group: str  # GCSE | A-Level
    topics: List[str] = []
    created_at: datetime = Field(default_factory=_now)


class Topic(BaseModel):
    id: str = Field(default_factory=_uuid)
    name: str
    subject_id: str
    # Denormalised natural key (from the parent Subject) for pool matching.
    subject_name: str = ""
    year_group: str = ""
    exam_board: str = ""
    description: str = ""
    total_questions: int = 0
    total_marks: int = 0  # real sum of marks across the seeded pool (fixes the ×5 bug)
    subcategories: List[str] = []  # the question-types in this topic; denominator for mastery
    questions_generated: bool = False
    created_at: datetime = Field(default_factory=_now)


class MarkingPoint(BaseModel):
    text: str  # the mark-scheme point that earns the mark(s)
    marks: int = 1
    accepted_variants: List[str] = []  # phrasings/synonyms/keywords that count as a hit
    feedback: Optional[str] = None


class QuestionPart(BaseModel):
    """One lettered part of a multi-part exam question, e.g. "(a) ... [2 marks]".

    A part carries its own answer and mark scheme, so the grader can score it with
    exactly the same logic it uses for a whole question.
    """

    label: str  # "(a)", "(b)(i)" etc.
    text: str
    marks: int = 1
    question_type: str = "calculation"  # mcq | calculation | short_answer | structured
    options: Optional[List[str]] = None
    correct_answer: str = ""
    explanation: str = ""
    model_answer: Optional[str] = None
    accepted_answers: List[str] = []
    numeric_answer: Optional[float] = None
    tolerance: Optional[float] = None
    unit: Optional[str] = None
    unit_marks: int = 1
    marking_points: List["MarkingPoint"] = []


class Question(BaseModel):
    id: str = Field(default_factory=_uuid)
    topic_id: str
    question_text: str
    question_type: str  # mcq | calculation | structured | extended | short_answer
    options: Optional[List[str]] = None
    correct_answer: str = ""
    explanation: str = ""  # mark-scheme style rationale, revealed after answering
    marks: int = 1
    difficulty: str = "foundation"  # foundation/higher (GCSE) or AS/A2 (A-Level)
    topic_focus: Optional[str] = None
    calculator_required: bool = False
    subcategory: Optional[str] = None
    variation_number: Optional[int] = None
    # --- authored mark scheme (used by the deterministic grader) ---
    model_answer: Optional[str] = None
    accepted_answers: List[str] = []  # any-of exact/short answers
    numeric_answer: Optional[float] = None
    tolerance: Optional[float] = None  # absolute tolerance for numeric answers
    unit: Optional[str] = None  # required unit (e.g. "cm", "cm²", "£"); missing it costs unit_marks
    unit_marks: int = 1  # marks lost when a required unit is missing
    marking_points: List[MarkingPoint] = []
    # Multi-part exam questions: a shared stem (and figure) with lettered parts, each
    # answered in its own box. When `parts` is set, `marks` is the sum of the parts.
    parts: List[QuestionPart] = []
    self_mark: bool = False  # extended essays: student self-assesses vs the model answer
    # --- authored diagram (drawn client-side as SVG) ---
    diagram_kind: Optional[str] = None  # rectangle | triangle | circle | ... ; None = no diagram
    diagram_spec: Optional[Dict[str, Any]] = None  # {type, params, labels}
    diagram_description: Optional[str] = None
    created_at: datetime = Field(default_factory=_now)


class UserProgress(BaseModel):
    id: str = Field(default_factory=_uuid)
    topic_id: str
    questions_attempted: int = 0
    questions_correct: int = 0
    total_score: int = 0  # total marks earned (dashboard "marks earned")
    sessions_completed: int = 0
    last_session: Optional[datetime] = None
    updated_at: datetime = Field(default_factory=_now)


class UserAnswer(BaseModel):
    id: str = Field(default_factory=_uuid)
    question_id: str
    topic_id: str
    user_answer: str
    is_correct: bool
    score: int
    feedback: str
    marking_method: str = "automatic"
    marking_model: Optional[str] = None
    strengths: List[str] = []
    improvements: List[str] = []
    answered_at: datetime = Field(default_factory=_now)


# --- request / response models ---
class SubjectCreateRequest(BaseModel):
    name: str
    exam_board: str
    year_group: str


class AnswerSubmissionRequest(BaseModel):
    question_id: str
    topic_id: str
    user_answer: str = Field(default="", max_length=30000)
    self_score: Optional[int] = None  # only for self_mark (essay) questions
    # Multi-part questions answer each lettered part separately: {"(a)": "12", "(b)": "5 cm"}
    part_answers: Optional[Dict[str, str]] = None


class SessionResult(BaseModel):
    topic_id: str
    total_questions: int
    correct_answers: int
    total_marks: int
    marks_earned: int
