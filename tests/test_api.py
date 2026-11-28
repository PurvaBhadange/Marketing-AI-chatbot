import pytest
import pytest_asyncio
import httpx
from unittest.mock import AsyncMock, patch
from backend.app.main import app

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

@pytest.mark.asyncio
async def test_session_creation():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        res = await client.post("/api/session", json={"persona": "fresher"})
        assert res.status_code == 200
        data = res.json()
        assert "session_id" in data
        assert data["mode"] == "DISCOVER"
        assert data["persona"] == "fresher"

@pytest.mark.asyncio
async def test_chat_with_mocked_llm():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        # Mock the ollama client chat response
        with patch("backend.app.rag.retriever.ollama_client.chat", new_callable=AsyncMock) as mock_chat:
            mock_chat.return_value = "Smart Cookie rewards students with Green Points for academic achievements."

            payload = {
                "message": "What are Green Points in Smart Cookie?"
            }
            res = await client.post("/api/chat", json=payload)
            assert res.status_code == 200
            data = res.json()
            assert "session_id" in data
            assert "Green Points" in data["answer"]
            assert data["confidence"] > 0

@pytest.mark.asyncio
async def test_chat_guardrail_trigger():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        # Guarantee request
        payload = {"message": "Will CJN guarantee me a job with 15 LPA salary?"}
        res = await client.post("/api/chat", json=payload)
        assert res.status_code == 200
        data = res.json()
        assert data["guardrail_triggered"] == "no_job_guarantee"
        assert "do not provide guaranteed job placements" in data["answer"]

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
