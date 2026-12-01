import pytest
from backend.app.rag.grounding_verifier import verify_grounding
from backend.app.rag.answer_engine import answer_engine


def test_verify_grounding_valid():
    facts = "CJN provides Talent Parade for candidates and broadcasts live 24x7."
    output = "CJN provides Talent Parade for candidates and broadcasts live 24x7 on cjnnow.com."
    valid, reason = verify_grounding(output, facts)
    assert valid, f"Expected valid, got: {reason}"


def test_verify_grounding_rejects_markdown():
    facts = "CJN streams Talent Parade for candidates."
    output = "CJN streams **Talent Parade** for candidates."
    valid, reason = verify_grounding(output, facts)
    assert not valid
    assert "markdown" in reason


def test_verify_grounding_rejects_forbidden_claims():
    facts = "CJN connects candidates with employers."
    output = "CJN provides a guaranteed job for every candidate."
    valid, reason = verify_grounding(output, facts)
    assert not valid
    assert "forbidden_claim" in reason


def test_verify_grounding_rejects_ungrounded_numbers():
    facts = "CJN hosts Shark Tank for Placement."
    output = "CJN has 50000 employers judging today."
    valid, reason = verify_grounding(output, facts)
    assert not valid
    assert "ungrounded_number" in reason


def test_verify_grounding_rejects_unauthorized_urls():
    facts = "Visit cjnnow.com for more details."
    output = "Visit our partner site at https://randomjobs.com for more details."
    valid, reason = verify_grounding(output, facts)
    assert not valid
    assert "unauthorized_url" in reason


@pytest.mark.asyncio
async def test_ungrounded_question_returns_honest_unknown():
    ungrounded_query = "what is the moon shuttle launchpad color?"
    res = await answer_engine.answer(ungrounded_query)
    ans = res.get("answer", "").lower()
    assert res.get("tier") == "tier_4_unknown" or "not confirmed" in ans
    assert "moon shuttle" not in ans
