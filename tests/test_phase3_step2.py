from backend.app.core.intent_router import intent_router
from backend.app.rag.bm25 import normalize_query_text


def test_intent_router_classification():
    assert intent_router.classify_intent("hi") == "greeting"
    assert intent_router.classify_intent("is cjn free for candidates?") == "pricing_or_free"
    assert intent_router.classify_intent("how do i join cjn?") == "how_to_join"
    assert intent_router.classify_intent("can i talk to the team?") == "contact_team"
    assert intent_router.classify_intent("start placement readiness quiz") == "start_assessment"
    assert intent_router.classify_intent("check my resume ats") == "resume_check"


def test_intent_router_memory_and_rewriting():
    sess = "test-sess-rewrite-cjn"
    intent_router.add_turn(sess, "user", "I am a final year BTech student")
    intent_router.add_turn(sess, "assistant", "CJN helps final year students with training shows and Talent Parade.")
    rewritten = intent_router.rewrite_query("how do I join it?", sess)
    assert "CJN" in rewritten
    # Standalone definition query must not be rewritten
    standalone = intent_router.rewrite_query("What is Python?", sess)
    assert standalone == "What is Python?"


def test_synonym_normalization():
    assert "cjn" in normalize_query_text("What is CGN?")
    assert "tpo showcase" in normalize_query_text("Tell me about PPU showcase")
