import pytest
import asyncio
from backend.app.rag.grounding_verifier import verify_grounding
from backend.app.rag.answer_engine import answer_engine

def test_verify_grounding_valid():
    facts = "CJN provides Resume Lab for candidates and broadcasts live 24x7."
    output = "CJN provides Resume Lab for candidates and broadcasts live 24x7 on cjnnow.com."
    valid, reason = verify_grounding(output, facts)
    assert valid, f"Expected valid, got: {reason}"

def test_verify_grounding_rejects_markdown():
    facts = "Smart Cookie gives Green Points for academic achievements."
    output = "Smart Cookie gives **Green Points** for achievements."
    valid, reason = verify_grounding(output, facts)
    assert not valid
    assert "markdown" in reason

def test_verify_grounding_rejects_forbidden_claims():
    facts = "CJN connects candidates with corporate employers."
    output = "CJN provides a guaranteed job for every candidate."
    valid, reason = verify_grounding(output, facts)
    assert not valid
    assert "forbidden_claim" in reason

def test_verify_grounding_rejects_ungrounded_numbers():
    facts = "Students can earn points by participating in sports."
    output = "Students can earn 50000 points by participating in sports."
    valid, reason = verify_grounding(output, facts)
    assert not valid
    assert "ungrounded_number" in reason

def test_verify_grounding_rejects_unauthorized_urls():
    facts = "Visit the portal for more details."
    output = "Visit our partner site at https://randomjobs.com for more details."
    valid, reason = verify_grounding(output, facts)
    assert not valid
    assert "unauthorized_domain" in reason

@pytest.mark.asyncio
async def test_ungrounded_question_returns_honest_unknown():
    ungrounded_query = "does CJN offer video production jobs?"
    res = await answer_engine.answer(ungrounded_query)

    ans = res.get("answer", "").lower()
    tier = res.get("tier")

    # Must either be honest unknown or contain "don't have confirmed"
    assert tier == "tier_4_unknown" or "don't have confirmed" in ans or "no confirmed" in ans
    # Never hallucinate video production features
    assert "video production company" not in ans
    assert "film production" not in ans
