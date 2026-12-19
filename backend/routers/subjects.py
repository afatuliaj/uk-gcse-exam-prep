"""Subject + topic endpoints."""
from typing import Any, Dict

from fastapi import APIRouter, HTTPException

import db
from data.exam_boards import AVAILABLE_SUBJECTS, REAL_SUBJECTS_DATA
from models import SubjectCreateRequest
from services import catalog
from utils import strip_id

router = APIRouter()


@router.get("/subjects/available")
async def subjects_available():
    return {"subjects": AVAILABLE_SUBJECTS}


@router.get("/subjects/{subject_name}/details")
async def subject_details(subject_name: str):
    data = REAL_SUBJECTS_DATA.get(subject_name)
    if data is None:
        raise HTTPException(status_code=404, detail=f"Subject '{subject_name}' not found")
    year_groups: Dict[str, Any] = {}
    for yg, boards in data.items():
        year_groups[yg] = {b: catalog.board_entry(subject_name, yg, b) for b in boards}
    return {"name": subject_name, "year_groups": year_groups}


@router.post("/subjects")
async def create_subject(req: SubjectCreateRequest):
    database = db.get_db()
    sid = await catalog.ensure_subject_scaffold(
        database, req.name, req.year_group, req.exam_board
    )
    if sid is None:
        raise HTTPException(
            status_code=400,
            detail="Unknown subject / year group / exam board combination",
        )
    return strip_id(await database.subjects.find_one({"id": sid}))


@router.get("/subjects/{subject_id}/topics")
async def subject_topics(subject_id: str):
    database = db.get_db()
    subject = await database.subjects.find_one({"id": subject_id})
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")

    result = []
    async for t in database.topics.find({"subject_id": subject_id}):
        progress = await database.user_progress.find_one({"topic_id": t["id"]})
        topic = strip_id(t)
        topic["progress"] = strip_id(progress) if progress else None
        topic["questions_generated"] = (t.get("total_questions", 0) or 0) > 0
        subs = t.get("subcategories") or []
        mastered = await database.subtopic_progress.count_documents(
            {"topic_id": t["id"], "mastered": True}
        )
        topic["subtopics_total"] = len(subs)
        topic["subtopics_mastered"] = mastered
        topic["mastery_percentage"] = round(mastered / len(subs) * 100) if subs else 0
        result.append(topic)

    order = {name: i for i, name in enumerate(subject.get("topics", []))}
    result.sort(key=lambda t: order.get(t["name"], 10_000))
    return {"topics": result}
