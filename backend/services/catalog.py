"""Shared catalogue logic: reading exam-board data and scaffolding a subject
(Subject + its Topics + initial progress). Used by both the /subjects endpoint and the
pool loader so a pre-authored pool and a user selection converge on the same ids.
"""
from typing import Any, Dict, Optional

import ids
from data.exam_boards import REAL_SUBJECTS_DATA
from models import Subject, Topic, UserProgress


def board_entry(subject: str, year_group: str, exam_board: str) -> Optional[Dict[str, Any]]:
    """Return {topics, assessment_structure} for a combo, or None. Tolerates the legacy
    list-of-topics shape as well as the new dict shape."""
    node = REAL_SUBJECTS_DATA.get(subject, {}).get(year_group, {}).get(exam_board)
    if node is None:
        return None
    if isinstance(node, list):
        return {"topics": node, "assessment_structure": {}}
    return {
        "topics": node.get("topics", []),
        "assessment_structure": node.get("assessment_structure", {}),
    }


async def ensure_subject_scaffold(
    database, name: str, year_group: str, exam_board: str
) -> Optional[str]:
    """Idempotently create the Subject, its Topics and their initial progress records.
    Returns the deterministic subject id, or None for an unknown combo."""
    entry = board_entry(name, year_group, exam_board)
    if entry is None:
        return None
    sid = ids.subject_id_for(name, year_group, exam_board)
    topics = entry["topics"]

    if await database.subjects.find_one({"id": sid}) is None:
        await database.subjects.insert_one(
            Subject(
                id=sid, name=name, exam_board=exam_board,
                year_group=year_group, topics=topics,
            ).model_dump()
        )
    else:
        await database.subjects.update_one({"id": sid}, {"$set": {"topics": topics}})

    for tname in topics:
        tid = ids.topic_id_for(sid, tname)
        if await database.topics.find_one({"id": tid}) is None:
            await database.topics.insert_one(
                Topic(
                    id=tid, name=tname, subject_id=sid, subject_name=name,
                    year_group=year_group, exam_board=exam_board,
                    description=f"{name} · {tname}",
                ).model_dump()
            )
        if await database.user_progress.find_one({"topic_id": tid}) is None:
            await database.user_progress.insert_one(UserProgress(topic_id=tid).model_dump())

    return sid
