"""Progress endpoints.

Single source of truth: per-question counters (attempted/correct/total_score) are owned by
/answers/submit. /practice/complete only records that a session finished — it does NOT re-add
the session tallies (that was the original double-counting bug).
"""
from datetime import datetime, timezone
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

import db
from models import SessionResult, UserProgress
from utils import strip_id

router = APIRouter()


def _with_derived(p: Dict[str, Any]) -> Dict[str, Any]:
    attempted = p.get("questions_attempted", 0) or 0
    correct = p.get("questions_correct", 0) or 0
    total_score = p.get("total_score", 0) or 0
    p["accuracy_percentage"] = round(correct / attempted * 100, 1) if attempted else 0.0
    # average_score = mean marks earned per attempted question (documented meaning).
    p["average_score"] = round(total_score / attempted, 2) if attempted else 0.0
    return p


@router.get("/progress/{topic_id}")
async def get_progress(topic_id: str):
    database = db.get_db()
    p = await database.user_progress.find_one({"topic_id": topic_id})
    if p is None:
        raise HTTPException(status_code=404, detail="No progress for this topic")
    return _with_derived(strip_id(p))


@router.get("/mocks/{subject_id}")
async def mock_summary(subject_id: str):
    """How many full mock papers have been sat for this subject, and the latest score."""
    database = db.get_db()
    attempts = (
        await database.mock_attempts.find({"subject_id": subject_id})
        .sort("completed_at", -1)
        .to_list(length=None)
    )
    if not attempts:
        return {"count": 0, "latest_score": None, "latest_total": None, "latest_percentage": None,
                "best_percentage": None}
    latest = attempts[0]
    pcts = [
        round((a.get("score", 0) / a["total_marks"]) * 100)
        for a in attempts
        if a.get("total_marks")
    ]
    total = latest.get("total_marks") or 0
    return {
        "count": len(attempts),
        "latest_score": latest.get("score", 0),
        "latest_total": total,
        "latest_percentage": round((latest.get("score", 0) / total) * 100) if total else None,
        "best_percentage": max(pcts) if pcts else None,
    }


@router.post("/mocks/complete")
async def mock_complete(payload: Dict[str, Any]):
    """Record a completed mock paper. Body: {subject_id, score, total_marks}."""
    database = db.get_db()
    subject_id = payload.get("subject_id")
    if not subject_id:
        raise HTTPException(status_code=422, detail="subject_id is required")
    doc = {
        "subject_id": subject_id,
        "score": int(payload.get("score", 0)),
        "total_marks": int(payload.get("total_marks", 0)),
        "completed_at": datetime.now(timezone.utc),
    }
    await database.mock_attempts.insert_one(dict(doc))
    return {"status": "success"}


@router.post("/practice/complete")
async def practice_complete(result: SessionResult):
    database = db.get_db()
    now = datetime.now(timezone.utc)
    p = await database.user_progress.find_one({"topic_id": result.topic_id})
    if p is None:
        prog = UserProgress(topic_id=result.topic_id, sessions_completed=1, last_session=now)
        await database.user_progress.insert_one(prog.model_dump())
    else:
        await database.user_progress.update_one(
            {"topic_id": result.topic_id},
            {"$inc": {"sessions_completed": 1}, "$set": {"last_session": now, "updated_at": now}},
        )
    return {"status": "success", "message": "Session recorded"}
