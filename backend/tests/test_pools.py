"""Seed the real authored pools and play through them end-to-end."""
import httpx
from httpx import ASGITransport

import db
import main
from services.pools import seed_all

BASE = "http://test"


async def test_seed_and_play_real_pools():
    database = db.connect("mock", "test_pools")
    await seed_all(database)

    async with httpx.AsyncClient(transport=ASGITransport(app=main.app), base_url=BASE) as c:
        r = await c.post(
            "/api/subjects",
            json={"name": "Mathematics", "exam_board": "AQA", "year_group": "GCSE"},
        )
        sid = r.json()["id"]
        topics = (await c.get(f"/api/subjects/{sid}/topics")).json()["topics"]
        by_name = {t["name"]: t for t in topics}

        # Seeded topics are playable with real mark totals (fixes the ×5 bug).
        # Counts are deliberately not hard-coded: the pools grow as content is authored.
        assert by_name["Number"]["questions_generated"] is True
        assert by_name["Number"]["total_questions"] > 0
        assert by_name["Number"]["total_marks"] > by_name["Number"]["total_questions"]

        gtid = by_name["Geometry and Measures"]["id"]
        qs = (await c.get(f"/api/topics/{gtid}/questions?limit=200")).json()["questions"]
        assert len(qs) > 0
        # total_marks is the real sum of question marks, not questions x 5
        assert by_name["Geometry and Measures"]["total_marks"] == sum(q["marks"] for q in qs)
        assert any(q.get("diagram_spec") for q in qs)          # specs reach the client
        assert all("correct_answer" not in q for q in qs)      # answers do not

        rect = next(q for q in qs if "perimeter" in q["question_text"].lower())
        res = (await c.post(
            "/api/answers/submit",
            json={"question_id": rect["id"], "topic_id": gtid, "user_answer": "44 cm"},
        )).json()
        assert res["is_correct"] is True and res["score"] == 2
        assert res["correct_answer"] == "44 cm"


async def test_coming_soon_when_unseeded():
    # A fresh DB with no pools loaded: every topic shows as "coming soon".
    db.connect("mock", "test_unseeded")
    async with httpx.AsyncClient(transport=ASGITransport(app=main.app), base_url=BASE) as c:
        r = await c.post(
            "/api/subjects",
            json={"name": "Mathematics", "exam_board": "AQA", "year_group": "GCSE"},
        )
        topics = (await c.get(f"/api/subjects/{r.json()['id']}/topics")).json()["topics"]
        assert topics and all(t["questions_generated"] is False for t in topics)


async def test_mastery_after_three_correct():
    database = db.connect("mock", "test_mastery")
    await seed_all(database)
    async with httpx.AsyncClient(transport=ASGITransport(app=main.app), base_url=BASE) as c:
        sid = (await c.post(
            "/api/subjects", json={"name": "Mathematics", "exam_board": "AQA", "year_group": "GCSE"}
        )).json()["id"]
        topics = (await c.get(f"/api/subjects/{sid}/topics")).json()["topics"]
        geo = next(t for t in topics if t["name"] == "Geometry and Measures")
        gtid = geo["id"]
        assert geo["subtopics_total"] >= 2
        assert geo["mastery_percentage"] == 0

        qs = (await c.get(f"/api/topics/{gtid}/questions?limit=200")).json()["questions"]
        rect = next(q for q in qs if "perimeter" in q["question_text"].lower())
        for _ in range(3):
            await c.post(
                "/api/answers/submit",
                json={"question_id": rect["id"], "topic_id": gtid, "user_answer": "44 cm"},
            )

        geo2 = next(
            t for t in (await c.get(f"/api/subjects/{sid}/topics")).json()["topics"]
            if t["name"] == "Geometry and Measures"
        )
        assert geo2["subtopics_mastered"] >= 1
        assert geo2["mastery_percentage"] > 0
