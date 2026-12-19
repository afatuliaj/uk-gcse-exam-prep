import httpx
import pytest

import auth
import config
import db
import main
from models import Question, Topic


@pytest.fixture
def hosted(monkeypatch):
    db.connect("mock", "test_hosted")
    monkeypatch.setattr(config, "AUTH_REQUIRED", True)
    monkeypatch.setattr(config, "PASSWORD_HASH", auth.hash_password("test-password"))
    monkeypatch.setattr(config, "SESSION_SECRET", "test-session-" * 4)
    monkeypatch.setattr(config, "ADMIN_TOKEN", "test-owner-" * 4)
    monkeypatch.setattr(config, "COOKIE_SECURE", False)
    # Exercise the persistent collection path using an isolated in-memory transport.
    monkeypatch.setattr(config, "MONGO_URL", "mongodb://test")
    auth._attempts.clear()


async def test_password_gate_and_cookie_protection(hosted):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app), base_url="http://test") as client:
        assert (await client.get("/api/health")).status_code == 200
        assert (await client.get("/api/subjects/available")).status_code == 401
        assert (await client.get("/api/marking/requests")).status_code == 401
        assert (await client.get("/api/auth/session")).json() == {"required": True, "authenticated": False}
        assert (await client.post("/api/auth/login", json={"password": "wrong"})).status_code == 401
        signed = await client.post("/api/auth/login", json={"password": "test-password"})
        assert signed.status_code == 200
        assert "HttpOnly" in signed.headers["set-cookie"] and "SameSite=strict" in signed.headers["set-cookie"]
        assert (await client.get("/api/subjects/available")).status_code == 200
        assert (await client.get("/api/admin/marking/pending")).status_code == 401
        await client.post("/api/auth/logout")
        assert (await client.get("/api/marking/requests")).status_code == 401
        client.cookies.set(auth.COOKIE, "9999999999.fake.forged")
        assert (await client.get("/api/subjects/available")).status_code == 401


async def test_hosted_inbox_owner_reply_and_persistent_marks(hosted):
    database = db.get_db()
    await database.topics.insert_one(Topic(id="topic", name="Cell Biology", subject_id="subject", subject_name="Biology", year_group="GCSE", exam_board="AQA").model_dump())
    await database.questions.insert_one(Question(id="q", topic_id="topic", question_text="Explain a concept", question_type="extended", marks=10, self_mark=True, model_answer="Plan and rubric").model_dump())
    transport = httpx.ASGITransport(app=main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as student, httpx.AsyncClient(transport=transport, base_url="http://test") as owner:
        await student.post("/api/auth/login", json={"password": "test-password"})
        saved = (await student.post("/api/answers/submit", json={"question_id": "q", "topic_id": "topic", "user_answer": "An explanation"})).json()
        rid = saved["request_id"]
        assert "score" not in saved
        reply = {"score": 6, "rationale": "A relevant explanation with limited application.", "strengths": ["Explains the idea."], "improvements": ["Apply a concrete example."]}
        assert (await student.post(f"/api/admin/marking/{rid}/reply", json=reply)).status_code == 401
        owner.headers["Authorization"] = f"Bearer {config.ADMIN_TOKEN}"
        pending = (await owner.get("/api/admin/marking/pending")).json()["requests"]
        assert len(pending) == 1 and pending[0]["question"]["model_answer"] == "Plan and rubric"
        assert (await owner.post(f"/api/admin/marking/{rid}/reply", json={**reply, "score": 11})).status_code == 400
        assert (await owner.post(f"/api/admin/marking/{rid}/reply", json=reply)).json()["score"] == 6
        assert (await owner.post(f"/api/admin/marking/{rid}/reply", json=reply)).status_code == 200
        assert (await owner.post(f"/api/admin/marking/{rid}/reply", json={**reply, "score": 7})).status_code == 400
        assert (await owner.get("/api/admin/marking/pending")).json()["requests"] == []
        assert (await student.get(f"/api/marking/requests/{rid}")).json()["score"] == 6
        assert await database.marking_requests.count_documents({}) == 1
        stored = await database.marking_requests.find_one({"request_id": rid})
        assert stored["reply"]["score"] == 6
        progress = await database.user_progress.find_one({"topic_id": "topic"})
        assert progress["questions_attempted"] == 1 and progress["total_score"] == 6


async def test_login_rate_limit(hosted):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=main.app), base_url="http://test") as client:
        for _ in range(10):
            assert (await client.post("/api/auth/login", json={"password": "wrong"})).status_code == 401
        assert (await client.post("/api/auth/login", json={"password": "test-password"})).status_code == 429
