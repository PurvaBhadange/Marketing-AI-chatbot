import pytest
from pathlib import Path
from backend.app.rag.card_matcher import card_matcher
from backend.app.core.intent_router import intent_router
from backend.app.rag.career_advisor import career_advisor
from backend.app.rag.answer_engine import answer_engine

REPO_ROOT = Path(__file__).resolve().parent.parent

def test_answer_cards_count_and_schema():
    cards_dir = REPO_ROOT / "knowledge" / "answer_cards"
    yaml_files = list(cards_dir.glob("*.yaml")) + list(cards_dir.glob("*.yml"))
    assert len(yaml_files) >= 60, f"Expected at least 60 answer cards, found {len(yaml_files)}"
    assert len(card_matcher.cards) >= 60

    for card in card_matcher.cards:
        assert "id" in card
        assert "title" in card
        assert "questions" in card
        assert len(card["questions"]) >= 5, f"Card {card['id']} has fewer than 5 question variants"
        assert "answer" in card
        assert "**" not in card["answer"], f"Card {card['id']} answer has raw markdown bold"
        assert "###" not in card["answer"], f"Card {card['id']} answer has raw markdown header"
        assert card.get("type") in ["PDF_STATED", "PDF_VISION", "LIVE_SITE", "NO_CONFIRMED_INFO", "ADVICE", "BOT_POLICY"]

def test_card_matcher_exact_and_hinglish():
    # Exact match
    res1 = card_matcher.match("What is Continuous Job Network (CJN)?")
    assert res1 is not None
    assert res1["matched"]
    assert res1["tier"] == "tier_1_card"
    assert res1["card_id"] == "cjn_overview"

    # Hinglish query
    res2 = card_matcher.match("smart cookie kya hai")
    assert res2 is not None
    assert res2["matched"]
    assert res2["tier"] == "tier_1_card"
    assert res2["card_id"] == "smartcookie_overview"

    # Short query
    res3 = card_matcher.match("green points kya hai")
    assert res3 is not None
    assert res3["card_id"] == "smartcookie_green_points"

def test_intent_router_classification():
    assert intent_router.classify_intent("hello there") == "greeting"
    assert intent_router.classify_intent("what is the weather in Delhi?") == "out_of_scope"
    assert intent_router.classify_intent("how do I sign up for CJN?") == "how_to_join"
    assert intent_router.classify_intent("is smart cookie free for college students?") == "pricing_or_free"
    assert intent_router.classify_intent("why should I use this when I already have LinkedIn?") == "objection"
    assert intent_router.classify_intent("can I talk to a human from support?") == "contact_team"
    assert intent_router.classify_intent("start the placement readiness quiz") == "start_assessment"
    assert intent_router.classify_intent("check my resume ats score") == "resume_check"
    assert intent_router.classify_intent("which platform is right for me?") == "recommendation"
    assert intent_router.classify_intent("how to use STAR method in interviews?") == "career_advice"

def test_intent_router_memory_and_profile():
    test_session = "test_sess_001"
    intent_router.add_turn(test_session, "user", "I am a final year computer science student looking for placements")
    prof = intent_router.get_profile(test_session)
    assert prof.get("role") in ["student", "fresher"]
    assert prof.get("year") == "final year"
    assert prof.get("branch") == "Computer Science / IT"
    assert prof.get("goal") == "placement"

    # Check 6-turn sliding limit
    for i in range(10):
        intent_router.add_turn(test_session, "assistant" if i % 2 == 0 else "user", f"Turn message {i}")
    history = intent_router.get_session_memory(test_session)
    assert len(history) <= 6

def test_intent_router_query_rewriter():
    test_session = "test_sess_rewrite"
    intent_router.add_turn(test_session, "assistant", "Smart Cookie offers Green Points to recognize student achievements.")
    rewritten = intent_router.rewrite_query("how to redeem points?", test_session)
    assert "Smart Cookie" in rewritten

def test_career_advisor_tier3():
    res = career_advisor.advise("how do i answer behavioral questions with star method?")
    assert res is not None
    assert res["matched"]
    assert res["tier"] == "tier_3_career_advice"
    assert "STAR" in res["answer"]
    assert "**" not in res["answer"]

@pytest.mark.asyncio
async def test_answer_engine_tiers():
    # Tier 1 (Card Match)
    ans1 = await answer_engine.answer("What is Resume Lab?")
    assert ans1["tier"] == "tier_1_card"
    assert ans1["confidence"] >= 0.70
    assert "**" not in ans1["answer"]

    # Tier 4 (Honest Unknown / Low Confidence)
    ans4 = await answer_engine.answer("What are the cafeteria timings on Tuesday morning?")
    assert ans4["tier"] == "tier_4_unknown"
    assert ans4["guardrail_triggered"] == "low_confidence"
    assert "I don't have confirmed details on that yet" in ans4["answer"]
