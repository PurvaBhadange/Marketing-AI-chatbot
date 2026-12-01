import logging
import pytest
from backend.app.rag.answer_engine import answer_engine
from backend.app.rag.grounding_verifier import verify_grounding


@pytest.mark.asyncio
async def test_a5a_retrieval_disabled_returns_honest_unknown():
    answer_engine.retrieval_enabled = False
    try:
        resp = await answer_engine.answer("What is Talent Parade?")
        assert resp["tier"] == "tier_4_unknown"
        assert "not confirmed" in resp["answer"].lower()
        assert "ask the cjn team" in resp["answer"].lower()
        assert resp["guardrail_triggered"] == "retrieval_disabled"
    finally:
        answer_engine.retrieval_enabled = True


@pytest.mark.asyncio
async def test_a5a_empty_retrieval_returns_honest_unknown():
    obscure_query = "xyznonexistentproductquery99999999"
    resp = await answer_engine.answer(obscure_query)
    assert resp["tier"] == "tier_4_unknown"
    assert "not confirmed" in resp["answer"].lower()
    assert "ask the cjn team" in resp["answer"].lower()


@pytest.mark.asyncio
async def test_a5b_every_product_answer_logs_retrieved_source_ids(caplog):
    caplog.set_level(logging.DEBUG)
    resp_cjn = await answer_engine.answer("What is Talent Parade?")
    assert resp_cjn["answer"] is not None
    assert any("RETRIEVED_SOURCE_IDS:" in record.message for record in caplog.records)


def test_a5c_verifier_rejects_url_not_in_context():
    output_with_external_url = "Check details at https://unauthorized-domain.com/jobs for more information."
    context_facts = "Visit the official site at https://cjnnow.com/ for more information."
    valid, reason = verify_grounding(output_with_external_url, context_facts)
    assert valid is False
    assert "unauthorized_url" in reason


def test_a5c_verifier_accepts_grounded_product_and_url():
    context_facts = "Continuous Job Network offers Talent Parade for candidates at https://cjnnow.com/."
    output_text = "Talent Parade allows candidates to present themselves on Continuous Job Network at https://cjnnow.com/."
    valid, reason = verify_grounding(output_text, context_facts)
    assert valid is True
    assert reason == "ok"
