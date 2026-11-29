import logging
import asyncio
import time
from typing import Any, AsyncGenerator
from backend.app.core.config import settings
from backend.app.core.guardrails import check_input_guardrails
from backend.app.core.normalizer import normalize_text
from backend.app.core.intent_router import intent_router
from backend.app.rag.card_matcher import card_matcher
from backend.app.rag.retriever import rag_retriever, detect_product
from backend.app.rag.career_advisor import career_advisor
from backend.app.rag.grounding_verifier import verify_grounding
from backend.app.llm.ollama import ollama_client

logger = logging.getLogger(__name__)

STATIC_GROUNDED_SYSTEM_PROMPT = """You are a helpful assistant for Continuous Job Network (CJN) and Smart Cookie. Answer the user question using ONLY the provided facts. Rules:
1. If the facts do not contain the answer, say exactly: I don't have confirmed details on that yet.
2. Never invent features, numbers, partner names, prices, or policies.
3. Plain text only. No markdown, no bold, no bullet symbols.
4. Max 80 words (120 words if comparing two things).
5. Put the direct answer in the first sentence."""

# In-memory query cache for 10-minute instant repeat responses
_query_cache: dict[str, tuple[float, dict[str, Any]]] = {}

def is_compound_query(query: str) -> bool:
    """Detect if query asks to compare, contrast, or address both platforms."""
    q = query.lower()
    triggers = [
        "both", "compare", "difference between", "versus", "vs",
        "which one should i use", "which platform", "which app should i use",
        "cjn and smart cookie", "smart cookie and cjn"
    ]
    return any(t in q for t in triggers)

class AnswerEngineV2:
    """
    Answer Engine v2 Orchestrator implementing 4 distinct tiers:
    - Tier 1: Strong single-card match (>=0.85), instant response, no LLM call.
    - Tier 1.5: Medium card match (0.65-0.84) or compound query: Ollama grounded synthesis with top cards.
    - Tier 2: RAG Vector Retrieval (>=0.42): Ollama grounded synthesis with top chunks.
    - Tier 3: Career Advice: Ollama grounded synthesis from career tips.
    - Tier 4: Honest Unknown (<0.42): Instant verified response with Ask the Team action.
    """

    async def _synthesize_grounded(
        self,
        query: str,
        facts_text: str,
        fallback_text: str
    ) -> tuple[str, bool]:
        """
        Synthesize answer using Ollama with strict 12s timeout and post-generation grounding verifier.
        Returns (final_answer, passed_verification).
        """
        user_prompt = f"Provided Facts:\n{facts_text}\n\nQuestion: {query}\nDirect Answer:"
        try:
            raw_gen = await asyncio.wait_for(
                ollama_client.generate(
                    prompt=user_prompt,
                    system_prompt=STATIC_GROUNDED_SYSTEM_PROMPT,
                    timeout=12.0
                ),
                timeout=12.0
            )
            clean_gen = normalize_text(raw_gen)
            # Remove any residual bullet dashes at start of lines
            clean_gen = clean_gen.replace("\n- ", "\n").replace("\n* ", "\n")

            valid, reason = verify_grounding(clean_gen, facts_text)
            if valid:
                return clean_gen, True
            else:
                logger.warning("Grounding verification failed (%s). Discarding LLM output and using fallback.", reason)
                return fallback_text, False
        except Exception as e:
            logger.warning("Ollama grounded synthesis timed out or failed (%s). Falling back to verified text.", e)
            return fallback_text, False

    async def answer(self, query: str, session_id: str | None = None) -> dict[str, Any]:
        raw_query = query.strip()
        clean_query = normalize_text(raw_query)
        cache_key = clean_query.lower().strip()
        now_ts = time.time()

        if cache_key in _query_cache:
            cached_ts, cached_val = _query_cache[cache_key]
            if now_ts - cached_ts < 600:
                return dict(cached_val)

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

        rewritten_query = intent_router.rewrite_query(clean_query, session_id) if session_id else clean_query

        # 3. CARD MATCHING & TIER 1 / TIER 1.5 ROUTING
        top_cards = card_matcher.match_top_k(rewritten_query, k=3)
        compound = is_compound_query(rewritten_query)

        if top_cards:
            best_card, best_conf = top_cards[0]
            # Tier 1: Strong single-card match, not compound
            if best_conf >= 0.85 and not compound:
                card_res = card_matcher._build_card_response(best_card, best_conf, user_profile)
                return {
                    "answer": card_res["answer"],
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

            # Tier 1.5: Medium match (0.65-0.84) or compound query
            if (best_conf >= 0.65) or (compound and best_conf >= 0.55):
                facts_list = []
                sources = []
                for card, _ in top_cards:
                    facts_list.append(f"{card.get('title')}: {card.get('answer')}")
                    src = card.get("source_url")
                    if src and src not in sources:
                        sources.append(src)

                facts_text = "\n\n".join(facts_list)

                detected = detect_product(rewritten_query)
                link = settings.SMARTCOOKIE_URL if detected == "Smart Cookie" else (settings.CJNNOW_URL if detected == "CJN" else f"{settings.SMARTCOOKIE_URL} and {settings.CJNNOW_URL}")
                unknown_fallback = f"I don't have confirmed details on that yet. You can check the official website at {link} or ask our team directly."

                gen_ans, verified = await self._synthesize_grounded(rewritten_query, facts_text, unknown_fallback)

                if "don't have confirmed" in gen_ans.lower() or "no confirmed" in gen_ans.lower():
                    return {
                        "answer": gen_ans,
                        "tier": "tier_4_unknown",
                        "confidence": round(best_conf, 3),
                        "sources": sources or [link],
                        "guardrail_triggered": "ungrounded_query",
                        "cta_id": "job_skills",
                        "bridge": "Would you like to ask our team directly or explore verified features below?",
                        "follow_up_chips": ["Ask the team a question", "What is CJN?", "What is Smart Cookie?"]
                    }

                cta_id = best_card.get("cta_id", "job_skills")
                bridge = best_card.get("bridge", "Explore verified features on our official portals.")
                chips = best_card.get("follow_up_chips", ["What is CJN?", "What is Smart Cookie?"])

                return {
                    "answer": gen_ans,
                    "tier": "tier_1_5_grounded" if verified else "tier_1_card",
                    "card_id": best_card.get("id"),
                    "confidence": round(best_conf, 3),
                    "sources": sources or ["https://cjnnow.com/", "https://smartcookie.in/"],
                    "guardrail_triggered": None,
                    "cta_id": cta_id,
                    "bridge": bridge,
                    "follow_up_chips": chips,
                    "status": best_card.get("status", "LIVE_SITE")
                }

        # 4. TIER 3: Career Advice Library
        advice_res = career_advisor.advise(rewritten_query)
        if advice_res and advice_res.get("matched"):
            raw_advice = advice_res["answer"]
            gen_advice, verified = await self._synthesize_grounded(
                rewritten_query,
                f"Career Advice Facts:\n{raw_advice}",
                raw_advice
            )
            return {
                "answer": gen_advice if verified else raw_advice,
                "tier": "tier_3_career_advice",
                "confidence": advice_res["confidence"],
                "sources": advice_res["sources"],
                "guardrail_triggered": None,
                "cta_id": advice_res["cta_id"],
                "bridge": advice_res["bridge"],
                "follow_up_chips": advice_res.get("follow_up_chips", [])
            }

        # 5. TIER 2: RAG Vector Retrieval (>=0.42 threshold)
        chunks = rag_retriever.retrieve(rewritten_query)
        if chunks:
            best_sim = max(c["similarity"] for c in chunks)
            if best_sim >= 0.42:
                top_chunks = [c for c in chunks if c["similarity"] >= 0.35][:3]
                context_facts = "\n\n".join([f"[{c['metadata'].get('section_title', 'Fact')}]: {c['text']}" for c in top_chunks])
                fallback_rag = top_chunks[0]["text"]
                gen_rag, verified = await self._synthesize_grounded(rewritten_query, context_facts, fallback_rag)

                detected = detect_product(rewritten_query)
                cta_id = "smartcookie_student_app" if detected == "Smart Cookie" else "candidate_signup"
                sources = []
                for c in top_chunks:
                    s = c["metadata"].get("source_url")
                    if s and s not in sources:
                        sources.append(s)

                return {
                    "answer": gen_rag if verified else fallback_rag,
                    "tier": "tier_2_rag",
                    "confidence": round(best_sim, 3),
                    "sources": sources or [settings.SMARTCOOKIE_URL, settings.CJNNOW_URL],
                    "guardrail_triggered": None,
                    "cta_id": cta_id,
                    "bridge": "For further details and active features, explore the official portal below.",
                    "follow_up_chips": ["What is Resume Lab?", "What are Green Points?", "Take Placement Quiz"]
                }

        # 6. TIER 4: Honest Unknown with Ask the Team action (<0.42)
        detected = detect_product(rewritten_query)
        link = settings.SMARTCOOKIE_URL if detected == "Smart Cookie" else (settings.CJNNOW_URL if detected == "CJN" else f"{settings.SMARTCOOKIE_URL} and {settings.CJNNOW_URL}")
        unknown_answer = f"I don't have confirmed details on that yet. You can check the official website at {link} or ask our team directly."

        return {
            "answer": normalize_text(unknown_answer),
            "tier": "tier_4_unknown",
            "confidence": round(chunks[0]["similarity"], 3) if chunks else 0.0,
            "sources": [settings.SMARTCOOKIE_URL, settings.CJNNOW_URL],
            "guardrail_triggered": "low_confidence",
            "cta_id": "job_skills",
            "bridge": "Would you like to ask our team directly or explore verified features below?",
            "follow_up_chips": ["Ask the team a question", "What is CJN?", "What is Smart Cookie?"]
        }

    async def answer_stream(
        self,
        query: str,
        session_id: str | None = None
    ) -> AsyncGenerator[dict[str, Any], None]:
        """
        Streaming generator for SSE endpoints.
        Yields an initial 'meta' event with tier/confidence/sources/cta,
        followed by 'token' events for streaming response text,
        and finally a 'done' event.
        """
        full_res = await self.answer(query, session_id)
        ans = full_res.get("answer", "")

        # Emit initial metadata
        yield {
            "type": "meta",
            "tier": full_res.get("tier"),
            "confidence": full_res.get("confidence"),
            "sources": full_res.get("sources", []),
            "cta_id": full_res.get("cta_id"),
            "bridge": full_res.get("bridge"),
            "follow_up_chips": full_res.get("follow_up_chips", []),
            "card_id": full_res.get("card_id")
        }

        # Stream tokens
        words = ans.split(" ")
        for i, word in enumerate(words):
            chunk = word if i == 0 else " " + word
            yield {
                "type": "token",
                "token": chunk
            }
            # Short yield pause for smooth typing effect if desired
            await asyncio.sleep(0.01)

        yield {
            "type": "done",
            "full_answer": ans
        }

# Global singleton
answer_engine = AnswerEngineV2()
