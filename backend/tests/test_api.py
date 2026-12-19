"""End-to-end API tests against the in-memory (mock) Mongo."""
import httpx
from httpx import ASGITransport

import db
import main
from models import Question

BASE = "http://test"


def _client():
    return httpx.AsyncClient(transport=ASGITransport(app=main.app), base_url=BASE)


async def test_health_and_subject_data():
    db.connect("mock", "test_health")
    async with _client() as c:
        assert (await c.get("/api/")).json()["message"].startswith("UK GCSE")
        subs = (await c.get("/api/subjects/available")).json()["subjects"]
        assert {"Mathematics", "Biology", "Chemistry", "Physics"} == set(subs)
        details = (await c.get("/api/subjects/Mathematics/details")).json()
        assert "AQA" in details["year_groups"]["GCSE"]
        assert details["year_groups"]["GCSE"]["AQA"]["topics"]
        assert (await c.get("/api/subjects/Nope/details")).status_code == 404


async def test_full_flow_and_no_double_count():
    db.connect("mock", "test_flow")
    database = db.get_db()
    async with _client() as c:
        r = await c.post(
            "/api/subjects",
            json={"name": "Mathematics", "exam_board": "AQA", "year_group": "GCSE"},
        )
        assert r.status_code == 200
        sid = r.json()["id"]

        topics = (await c.get(f"/api/subjects/{sid}/topics")).json()["topics"]
        assert len(topics) >= 1
        assert topics[0]["questions_generated"] is False
        tid = topics[0]["id"]

        q1 = Question(
            topic_id=tid, question_text="2 + 2?", question_type="mcq",
            options=["A) 3", "B) 4", "C) 5", "D) 6"], correct_answer="B) 4", marks=1,
        ).model_dump()
        q2 = Question(
            topic_id=tid, question_text="Perimeter of a 14 by 8 rectangle?",
            question_type="calculation", numeric_answer=44, tolerance=0.5,
            correct_answer="44 cm", marks=2,
        ).model_dump()
        await database.questions.insert_many([q1, q2])

        qs = (await c.get(f"/api/topics/{tid}/questions?limit=10")).json()["questions"]
        assert len(qs) == 2
        assert "correct_answer" not in qs[0]  # answers hidden from the practice payload

        b1 = (await c.post("/api/answers/submit",
                           json={"question_id": q1["id"], "topic_id": tid, "user_answer": "B"})).json()
        assert b1["is_correct"] is True and b1["score"] == 1 and b1["correct_answer"] == "B) 4"
        b2 = (await c.post("/api/answers/submit",
                           json={"question_id": q2["id"], "topic_id": tid, "user_answer": "44"})).json()
        assert b2["score"] == 2

        prog = (await c.get(f"/api/progress/{tid}")).json()
        assert prog["questions_attempted"] == 2
        assert prog["questions_correct"] == 2
        assert prog["total_score"] == 3
        assert prog["accuracy_percentage"] == 100.0

        # Completing the session must NOT re-add the per-question tallies.
        await c.post("/api/practice/complete", json={
            "topic_id": tid, "total_questions": 2, "correct_answers": 2,
            "total_marks": 3, "marks_earned": 3,
        })
        prog2 = (await c.get(f"/api/progress/{tid}")).json()
        assert prog2["questions_attempted"] == 2  # unchanged — no double count
        assert prog2["sessions_completed"] == 1
        assert prog2["last_session"] is not None
