"""Small shared helpers."""
from typing import Any, Dict, Iterable, Optional


def strip_id(doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Return a copy of a Mongo doc without the internal ``_id`` (we use UUID ``id``)."""
    if not doc:
        return doc
    return {k: v for k, v in doc.items() if k != "_id"}


def strip_ids(docs: Iterable[Dict[str, Any]]):
    return [strip_id(d) for d in docs]


_HIDDEN = {
    "correct_answer",
    "explanation",
    "model_answer",
    "accepted_answers",
    "numeric_answer",
    "tolerance",
    "marking_points",
    "_id",
}

# A part keeps only what the student needs to see in order to answer it.
_PART_PUBLIC = {"label", "text", "marks", "question_type", "options"}


def public_question(q: Dict[str, Any]) -> Dict[str, Any]:
    """Practice-safe view of a question: hides answers + mark scheme so they can't be
    read client-side before answering. The answer comes back from /answers/submit.

    Multi-part questions carry a full mark scheme on every part, so parts are stripped
    too -- otherwise the answers leak straight to the client.
    """
    out = {k: v for k, v in q.items() if k not in _HIDDEN}
    if isinstance(out.get("parts"), list):
        out["parts"] = [
            {k: v for k, v in (part or {}).items() if k in _PART_PUBLIC} for part in out["parts"]
        ]
    return out
