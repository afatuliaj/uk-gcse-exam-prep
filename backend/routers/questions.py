"""Question read endpoint. Generation is done offline by the authoring pipeline
(scripts/load_pool.py), not here — so there is no runtime LLM call."""
import random

from fastapi import APIRouter

import db
from utils import public_question

router = APIRouter()


@router.get("/topics/{topic_id}/questions")
async def topic_questions(topic_id: str, limit: int = 10):
    database = db.get_db()
    docs = [q async for q in database.questions.find({"topic_id": topic_id})]
    if len(docs) > limit:
        docs = random.sample(docs, limit)
    return {"questions": [public_question(q) for q in docs]}
