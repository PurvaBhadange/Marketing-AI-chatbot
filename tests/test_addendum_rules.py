import logging
import pytest
from backend.app.rag.answer_engine import answer_engine
from backend.app.rag.grounding_verifier import verify_grounding

logger = logging.getLogger(__name__)

@pytest.mark.asyncio
async def test_a5a_retrieval_disabled_returns_honest_unknown():
    """
    A5(a): With retrieval disabled, the pipeline returns the honest
    partial-answer-plus-Ask-the-team response and never a free-form product answer.
    """
    answer_engine.retrieval_enabled = False
    try:
        resp = await answer_engine.answer("What is Resume Lab and how do I use it?")
        assert resp["tier"] == "tier_4_unknown"
        assert "don't have confirmed details" in resp["answer"].lower()
        assert "ask our team directly" in resp["answer"].lower()
        assert resp["guardrail_triggered"] == "retrieval_disabled"
        assert resp["cta_id"] == "job_skills"
    finally:
        answer_engine.retrieval_enabled = True


@pytest.mark.asyncio
async def test_a5a_empty_retrieval_returns_honest_unknown():
    """
    A5(a): When retrieval is empty / below threshold, the pipeline returns the honest
    partial-answer-plus-Ask-the-team response.
    """
    obscure_query = "xyznonexistentproductquery99999999"
    resp = await answer_engine.answer(obscure_query)
    assert resp["tier"] == "tier_4_unknown"
    assert "don't have confirmed details" in resp["answer"].lower()
    assert "ask our team directly" in resp["answer"].lower()


@pytest.mark.asyncio
async def test_a5b_every_product_answer_logs_retrieved_source_ids(caplog):
    """
    A5(b): Every product answer has at least one retrieved source id in the logs.
    """
    caplog.set_level(logging.DEBUG)
    
    # Test CJN query
    resp_cjn = await answer_engine.answer("What is Talent Idol?")
    assert resp_cjn["answer"] is not None
    assert any("RETRIEVED_SOURCE_IDS:" in record.message for record in caplog.records)
    
    matching_records = [r for r in caplog.records if "RETRIEVED_SOURCE_IDS:" in r.message]
    assert len(matching_records) >= 1
    # Check that at least one record has non-empty source list
    assert any("cjn_talent_idol" in r.message or "value_prop" in r.message for r in matching_records)


def test_a5c_verifier_rejects_product_name_not_in_context():
    """
    A5(c): The verifier rejects any product name that is not in the context pack.
    """
    output_with_hallucinated_product = "You can record your pitch on Career Tank and submit your audition."
    context_without_product = "Smart Cookie rewards students with green points for academic excellence."
    
    valid, reason = verify_grounding(output_with_hallucinated_product, context_without_product)
    assert valid is False
    assert "product_not_in_context_career tank" in reason


def test_a5c_verifier_rejects_url_not_in_context():
    """
    A5(c): The verifier rejects any URL that is not in the context pack.
    """
    output_with_external_url = "Check details at https://unauthorized-domain.com/jobs for more information."
    context_facts = "Visit the official site at https://cjnnow.com/ for more information."
    
    valid, reason = verify_grounding(output_with_external_url, context_facts)
    assert valid is False
    assert "unauthorized_domain" in reason or "url_not_in_context" in reason


def test_a5c_verifier_accepts_grounded_product_and_url():
    """
    A5(c): The verifier accepts valid grounded output where product name and URL are in context.
    """
    context_facts = (
        "Continuous Job Network offers Resume Lab for students at https://cjnnow.com/. "
        "Candidates can practice resume review."
    )
    output_text = (
        "Resume Lab allows candidates to practice resume review on Continuous Job Network. "
        "For your preparation, you can review your details on https://cjnnow.com/."
    )
    valid, reason = verify_grounding(output_text, context_facts)
    assert valid is True
    assert reason == "verified"
