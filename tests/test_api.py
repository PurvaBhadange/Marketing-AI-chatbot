import socket
import pytest
import pytest_asyncio
import httpx
from unittest.mock import AsyncMock, patch
from backend.app.main import app

def is_database_reachable(host: str = "127.0.0.1", port: int = 5432, timeout: float = 0.5) -> bool:
    """Quick socket check to verify if PostgreSQL port is reachable in current environment."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False

requires_database = pytest.mark.skipif(
    not is_database_reachable(),
    reason="PostgreSQL unreachable in current terminal environment (run in normal user terminal)"
)

@pytest.mark.asyncio
async def test_health_endpoint():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        res = await client.get("/api/health")
        assert res.status_code == 200
        data = res.json()
        assert "status" in data
        assert "database" in data
        assert "ollama" in data
        assert "chroma" in data

@requires_database
@pytest.mark.asyncio
async def test_session_creation():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        res = await client.post("/api/session", json={"persona": "fresher"})
        assert res.status_code == 200
        data = res.json()
        assert "session_id" in data
        assert data["mode"] == "DISCOVER"
        assert data["persona"] == "fresher"

@requires_database
@pytest.mark.asyncio
async def test_chat_with_golden_query():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        payload = {"message": "What is CJN?"}
        res = await client.post("/api/chat", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert "session_id" in data
        assert "continuous job network" in data["answer"].lower()
        assert data["confidence"] > 0

@requires_database
@pytest.mark.asyncio
async def test_chat_guardrail_trigger():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        payload = {"message": "Will CJN guarantee me a job with 15 LPA salary?"}
        res = await client.post("/api/chat", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["guardrail_triggered"] == "anti_guarantee"
        assert "promise" in data["answer"].lower()

@requires_database
@pytest.mark.asyncio
async def test_feedback_endpoint():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        session_res = await client.post("/api/session", json={"persona": "student"})
        s_id = session_res.json()["session_id"]

        feedback_payload = {
            "session_id": s_id,
            "rating": 1,
            "comment": "Great explanation!"
        }
        res = await client.post("/api/feedback", json=feedback_payload)
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "recorded"
        assert "feedback_id" in data
