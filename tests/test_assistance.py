import httpx
from backend.app.main import app
from backend.app.rag.retriever import retrieve_topics
from backend.app.api.admin import get_admin_metrics
from backend.app.core.database import AsyncSessionLocal


async def test_support_and_context():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        session = None
        for question, term in [
            ("Nothng is working", "stuck"),
            ("OTP not received", "spam"),
            ("Still no code", "CJN Contact"),
            ("Tell me about your pyhton course", "expense tracker"),
            ("What about its fees?", "no CJN Python course"),
            ("Is it available online?", "TV Guide"),
            ("Can I pay in instalments?", "instalment"),
            ("I want to become a data scientist but don't know where to start", "repeat purchases"),
            ("I know Excel", "SQL joins"),
            ("I am from commerce. Can I learn AI and will your course guarantee a job?", "doesn’t offer"),
            ("Where is my certifcate?", "Certificates"),
        ]:
            response = await client.post("/api/chat",json={"message":question,"session_id":session})
            assert response.status_code == 200
            data = response.json()
            session = data["session_id"]
            assert term in data["answer"], (question, data["answer"])
            if question == "Still no code":
                assert data["cta"]["destination"] == "https://cjnnow.com/contact"
        fresh = await client.post("/api/chat",json={"message":"How much does it cost?"})
        assert fresh.json()["answer_id"] == "price"
        assert not fresh.json()["cta"]


async def test_aggregate_metrics():
    async with AsyncSessionLocal() as db:
        result = await get_admin_metrics("test", db)
        assert "clarify" in result["assistance"]
        assert "session_id" not in str(result)


def test_retrieval_is_bounded_and_deduplicated(monkeypatch):
    calls = []
    def search(query, **kwargs):
        calls.append(query)
        return [dict(id="other",text=query, metadata={"audience":"employer"}, similarity=.7),
                dict(id=query,text=query,metadata={"audience":"candidate"},similarity=.7)]
    monkeypatch.setattr("backend.app.rag.retriever.rag_retriever.retrieve",search)
    result = retrieve_topics("How can I upload certificates? Where are saved applications? How can I contact alumni? What are the fees?", "candidate")
    assert len(calls) == 4
    assert [hit["id"] for hit in result[:3]] == calls[1:]
