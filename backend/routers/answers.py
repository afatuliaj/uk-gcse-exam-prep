"""Answer submission, review inbox handoff and automatic STEM marking."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException

from auth import require_owner
import db
from models import AnswerSubmissionRequest, UserAnswer, UserProgress
from services import chat_marking, grader
from utils import strip_id

router = APIRouter()


async def record_answer(question, answer_text, result, request_id=None):
    database = db.get_db()
    topic_id = question["topic_id"]
    if request_id and await database.user_answers.find_one({"id": request_id}):
        return
    values = {"id": request_id} if request_id else {}
    answer = UserAnswer(
        **values, question_id=question["id"], topic_id=topic_id, user_answer=answer_text,
        is_correct=bool(result["is_correct"]), score=int(result["score"]),
        feedback=result["feedback"], marking_method=result.get("marking_method", "automatic"),
        strengths=result.get("strengths", []), improvements=result.get("improvements", []),
    )
    await database.user_answers.insert_one(answer.model_dump())
    now = datetime.now(timezone.utc)
    if await database.user_progress.find_one({"topic_id": topic_id}) is None:
        await database.user_progress.insert_one(UserProgress(topic_id=topic_id).model_dump())
    await database.user_progress.update_one(
        {"topic_id": topic_id},
        {"$inc": {"questions_attempted": 1, "questions_correct": int(result["is_correct"]),
                  "total_score": int(result["score"])}, "$set": {"updated_at": now}},
    )
    sub = question.get("subcategory")
    if sub and result["score"] == result.get("max_marks"):
        key = {"topic_id": topic_id, "subcategory": sub}
        existing = await database.subtopic_progress.find_one(key)
        correct_now = (existing.get("correct", 0) if existing else 0) + 1
        await database.subtopic_progress.update_one(
            key, {"$set": {"correct": correct_now, "mastered": correct_now >= 3, "updated_at": now}}, upsert=True,
        )


async def resolve_request(job):
    try:
        result = await chat_marking.get_result(job)
    except (ValueError, OSError):
        raise HTTPException(status_code=503, detail="The saved marking reply failed validation. No mark has been recorded.") from None
    if result is None:
        return chat_marking.pending(job["request_id"])
    await record_answer(job["question"], job["student_answer"], result, job["request_id"])
    return result


@router.get("/marking/requests")
async def marking_requests():
    async with chat_marking.LOCK:
        jobs = await chat_marking.list_jobs()
        jobs.sort(key=lambda job: job["created_at"], reverse=True)
        output = []
        for job in jobs[:100]:
            try:
                response = await resolve_request(job)
            except HTTPException as error:
                response = {**chat_marking.pending(job["request_id"]), "marking_error": error.detail}
            output.append({
                **{key: job[key] for key in ("request_id", "created_at", "subject", "level", "board", "topic", "student_answer")},
                "question_text": job["question"]["question_text"], "max_marks": job["question"]["marks"],
                "response": response,
            })
        return {"requests": output}


@router.get("/marking/requests/{request_id}")
async def marking_request(request_id: str):
    async with chat_marking.LOCK:
        try:
            job = await chat_marking.get_job(request_id)
        except (ValueError, OSError):
            raise HTTPException(status_code=404, detail="Marking request not found") from None
        return await resolve_request(job)


@router.post("/answers/submit")
async def submit_answer(req: AnswerSubmissionRequest):
    database = db.get_db()
    q = await database.questions.find_one({"id": req.question_id})
    if q is None:
        raise HTTPException(status_code=404, detail="Question not found")
    doc = strip_id(q)
    if doc.get("topic_id") != req.topic_id:
        raise HTTPException(status_code=400, detail="This question does not belong to that topic.")
    if req.self_score is not None:
        raise HTTPException(status_code=400, detail="Extended written answers are marked via the review inbox. Do not send a self-assessed score.")
    if doc.get("parts"):
        result = grader.grade_parts(doc, req.part_answers or {})
        recorded_answer = "; ".join(f"{k} {v}" for k, v in (req.part_answers or {}).items() if str(v).strip())
    elif doc.get("self_mark") or doc.get("question_type") == "extended":
        if not req.user_answer.strip():
            raise HTTPException(status_code=400, detail="Write an answer before requesting a mark.")
        topic = await database.topics.find_one({"id": req.topic_id})
        if topic is None:
            raise HTTPException(status_code=404, detail="Topic not found")
        async with chat_marking.LOCK:
            try:
                job = await chat_marking.queue_job(doc, topic, req.user_answer)
            except OSError:
                raise HTTPException(status_code=503, detail="Your answer could not be saved locally. Please retry before leaving this page.") from None
            return await resolve_request(job)
    else:
        result = grader.grade(doc, req.user_answer)
        recorded_answer = req.user_answer
    await record_answer(doc, recorded_answer, result)
    return result


@router.get("/admin/marking/pending", dependencies=[Depends(require_owner)])
async def owner_pending():
    async with chat_marking.LOCK:
        jobs = await chat_marking.list_jobs()
        pending_jobs = [job for job in jobs if await chat_marking.get_result(job) is None]
        return {"requests": sorted(pending_jobs, key=lambda job: job["created_at"])}


@router.post("/admin/marking/{request_id}/reply", dependencies=[Depends(require_owner)])
async def owner_reply(request_id: str, mark: chat_marking.Mark):
    async with chat_marking.LOCK:
        try:
            job = await chat_marking.get_job(request_id)
        except (ValueError, OSError):
            raise HTTPException(status_code=404, detail="Marking request not found") from None
        try:
            await chat_marking.save_reply(job, mark.model_dump())
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from None
        return await resolve_request(job)
