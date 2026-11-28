import logging
from typing import Any
from backend.app.core.config import settings
from backend.app.core.guardrails import check_input_guardrails
from backend.app.core.normalizer import normalize_text
from backend.app.core.intent_router import intent_router
from backend.app.rag.card_matcher import card_matcher
from backend.app.rag.retriever import rag_retriever, detect_product
from backend.app.rag.career_advisor import career_advisor
from backend.app.marketing.playbook import playbook

logger = logging.getLogger(__name__)

class AnswerEngineV2:
    """
    Answer Engine v2 Orchestrator implementing 4 distinct tiers:
    - Tier 1: Answer Cards (>=60 structured YAML cards with 5+ phrasing variants, instant response)
    - Tier 2: RAG (Dense + BM25 hybrid retrieval, query rewriter, top chunks, grounded plain-text <80 words)
    - Tier 3: Career Advice (General career tips from knowledge/career_tips/ without unvalidated product claims)
    - Tier 4: Honest Unknown ("I don't have confirmed details on that yet" + Ask the Team action + official link)
    """

    async def answer(self, query: str, session_id: str | None = None) -> dict[str, Any]:
        raw_query = query.strip()
        clean_query = normalize_text(raw_query)

        # 1. Guardrail validation
        guard = check_input_guardrails(clean_query)
        if not guard.passed:
            return {
                "answer": normalize_text(guard.response or ""),
                "tier": "tier_guardrail",
                "confidence": 1.0,
                "sources": [],
                "guardrail_triggered": guard.reason,
                "cta_id": "job_skills",
                "bridge": None,
                "follow_up_chips": ["Explore CJN", "Explore Smart Cookie"]
            }

        # 2. Intent classification & memory tracking
        intent = intent_router.classify_intent(clean_query)
        user_profile = intent_router.get_profile(session_id) if session_id else {}
        if session_id:
            intent_router.add_turn(session_id, "user", clean_query)

        # Handle explicit out_of_scope
        if intent == "out_of_scope":
            return {
                "answer": "I am designed specifically to help you with Continuous Job Network (CJN) career preparation and Smart Cookie student-teacher recognition. For general queries outside our career and rewards ecosystem, please consult appropriate online resources.",
                "tier": "tier_4_unknown",
                "confidence": 0.0,
                "sources": ["https://cjnnow.com/", "https://smartcookie.in/"],
                "guardrail_triggered": "out_of_scope",
                "cta_id": "job_skills",
                "bridge": "For career preparation and student rewards, explore our official portals.",
                "follow_up_chips": ["What is CJN?", "What is Smart Cookie?", "Take Placement Quiz"]
            }

        # Handle greetings
        if intent == "greeting" and len(clean_query.split()) <= 2:
            return {
                "answer": "Hello! I am your AI assistant for Continuous Job Network (CJN) and Smart Cookie. How can I help with your placements, resume, or student rewards today?",
                "tier": "tier_1_card",
                "confidence": 1.0,
                "sources": ["https://cjnnow.com/", "https://smartcookie.in/"],
                "guardrail_triggered": None,
                "cta_id": "job_skills",
                "bridge": "Explore one of our core paths below or ask any question.",
                "follow_up_chips": ["What is CJN?", "What is Smart Cookie?", "Take Placement Quiz"]
            }

        # Query rewrite using session memory
        rewritten_query = intent_router.rewrite_query(clean_query, session_id) if session_id else clean_query

        # 3. TIER 1: Answer Cards (>=60 structured YAML cards)
        card_res = card_matcher.match(rewritten_query, user_profile)
        if card_res and card_res.get("matched"):
            ans = card_res["answer"]
            return {
                "answer": ans,
                "tier": "tier_1_card",
                "card_id": card_res.get("card_id"),
                "confidence": card_res["confidence"],
                "sources": card_res["sources"],
                "guardrail_triggered": None,
                "cta_id": card_res["cta_id"],
                "bridge": card_res["bridge"],
                "follow_up_chips": card_res.get("follow_up_chips", []),
                "status": card_res.get("status", "LIVE_SITE")
            }

        # 4. TIER 2: RAG Vector Retrieval (Hybrid Title/Keyword Boost)
        rag_res = await rag_retriever.answer_question(rewritten_query)
        if rag_res.get("confidence", 0.0) >= 0.42 and rag_res.get("guardrail_triggered") not in ["low_confidence", "low_confidence_fallback"]:
            # Valid Tier 2 RAG response
            detected = detect_product(rewritten_query)
            cta_id = "smart_cookie_rewards" if detected == "Smart Cookie" else "job_skills"
            return {
                "answer": normalize_text(rag_res["answer"]),
                "tier": "tier_2_rag",
                "confidence": rag_res["confidence"],
                "sources": rag_res["sources"],
                "guardrail_triggered": None,
                "cta_id": cta_id,
                "bridge": "For further details and active features, you can explore the official portal below.",
                "follow_up_chips": ["What is Resume Lab?", "What are Green Points?", "Take Placement Quiz"]
            }

        # 5. TIER 3: Career Advice Library
        advice_res = career_advisor.advise(rewritten_query)
        if advice_res and advice_res.get("matched"):
            return {
                "answer": advice_res["answer"],
                "tier": "tier_3_career_advice",
                "confidence": advice_res["confidence"],
                "sources": advice_res["sources"],
                "guardrail_triggered": None,
                "cta_id": advice_res["cta_id"],
                "bridge": advice_res["bridge"],
                "follow_up_chips": advice_res.get("follow_up_chips", [])
            }

        # 6. TIER 4: Honest Unknown with Ask the Team action
        detected = detect_product(rewritten_query)
        link = settings.SMARTCOOKIE_URL if detected == "Smart Cookie" else (settings.CJNNOW_URL if detected == "CJN" else f"{settings.SMARTCOOKIE_URL} and {settings.CJNNOW_URL}")
        unknown_answer = f"I don't have confirmed details on that yet. For accurate and up-to-date information, please visit our official platforms at {link}."

        return {
            "answer": normalize_text(unknown_answer),
            "tier": "tier_4_unknown",
            "confidence": rag_res.get("confidence", 0.0),
            "sources": [settings.SMARTCOOKIE_URL, settings.CJNNOW_URL],
            "guardrail_triggered": "low_confidence",
            "cta_id": "job_skills",
            "bridge": "Would you like to ask our team directly or explore verified features below?",
            "follow_up_chips": ["Ask the team a question", "What is CJN?", "What is Smart Cookie?"]
        }

# Global singleton
answer_engine = AnswerEngineV2()
