"""Load authored question-pool JSON into MongoDB.

A pool file describes one (subject, year_group, exam_board, topic) and its questions.
Loading is idempotent: existing questions for the topic are replaced, and the topic's
total_questions / total_marks are recomputed from the real marks (fixing the ×5 bug at
the source).
"""
import glob
import json
import os
import random
from typing import Any, Dict

import ids
from models import Question

from . import catalog, generators

POOLS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "pools")


async def load_pool(database, pool: Dict[str, Any], *, replace: bool = True) -> Dict[str, Any]:
    sid = await catalog.ensure_subject_scaffold(
        database, pool["subject"], pool["year_group"], pool["exam_board"]
    )
    if sid is None:
        raise ValueError(
            f"Unknown combo: {pool['subject']} / {pool['year_group']} / {pool['exam_board']}"
        )
    tid = ids.topic_id_for(sid, pool["topic"])

    if replace:
        await database.questions.delete_many({"topic_id": tid})

    docs, total_marks = [], 0
    subcats: list = []
    for raw in pool.get("questions", []):
        question = Question(topic_id=tid, **raw)  # validates + fills defaults/ids
        docs.append(question.model_dump())
        total_marks += question.marks
        if question.subcategory and question.subcategory not in subcats:
            subcats.append(question.subcategory)
    if docs:
        await database.questions.insert_many(docs)

    await database.topics.update_one(
        {"id": tid},
        {"$set": {
            "total_questions": len(docs),
            "total_marks": total_marks,
            "subcategories": subcats,
            "questions_generated": len(docs) > 0,
        }},
    )
    return {"topic": pool["topic"], "topic_id": tid, "count": len(docs), "total_marks": total_marks}


async def seed_all(database, pools_dir: str = POOLS_DIR) -> list:
    results = []
    for path in sorted(glob.glob(os.path.join(pools_dir, "*.json"))):
        with open(path, encoding="utf-8") as f:
            pool = json.load(f)
        results.append(await load_pool(database, pool))
    return results


async def setup_generator_topics(database, per: int = 8) -> list:
    """Expand each generator into `per` fresh variations and add them ALONGSIDE the authored
    questions for those topics, so a topic offers both hand-written exam-style questions and
    endlessly re-numbered drill variations.

    `seed_all` clears each topic immediately before this runs in the startup sequence, so
    re-running reshuffles the generated numbers without duplicating anything.
    """
    rng = random.Random()
    results = []
    for key in generators.TOPIC_GENERATORS:
        subject, year_group, exam_board, topic = key
        sid = await catalog.ensure_subject_scaffold(database, subject, year_group, exam_board)
        if sid is None:
            continue
        tid = ids.topic_id_for(sid, topic)
        # Carry over whatever the authored pool just contributed for this topic.
        existing = await database.questions.find(
            {"topic_id": tid}, {"marks": 1, "subcategory": 1}
        ).to_list(length=None)
        subcats: list = []
        total_marks = 0
        for doc in existing:
            total_marks += doc.get("marks") or 0
            sc = doc.get("subcategory")
            if sc and sc not in subcats:
                subcats.append(sc)
        docs = []
        for raw in generators.generate_for_topic(key, per, rng):
            q = Question(topic_id=tid, **raw)
            docs.append(q.model_dump())
            total_marks += q.marks
            if q.subcategory and q.subcategory not in subcats:
                subcats.append(q.subcategory)
        if docs:
            await database.questions.insert_many(docs)
        await database.topics.update_one(
            {"id": tid},
            {"$set": {
                "total_questions": len(existing) + len(docs),
                "total_marks": total_marks,
                "subcategories": subcats,
                "questions_generated": True,
            }},
        )
        results.append(
            {"topic": topic, "authored": len(existing), "generated": len(docs), "subtopics": len(subcats)}
        )
    return results
