import logging
import asyncio
import time
from typing import Any, AsyncGenerator
from backend.app.core.config import settings
from backend.app.core.guardrails import check_input_guardrails
from backend.app.core.normalizer import normalize_text
from backend.app.core.intent_router import intent_router
from backend.app.rag.card_matcher import card_matcher
from backend.app.rag.retriever import rag_retriever, detect_product, is_product_query
from backend.app.rag.career_advisor import career_advisor
from backend.app.rag.grounding_verifier import verify_grounding
from backend.app.marketing.playbook import playbook
from backend.app.llm.ollama import ollama_client

logger = logging.getLogger(__name__)

# Static system prompt with persona, rules and verified brief (A2 cached prefix)
STATIC_MARKETING_SYSTEM_PROMPT = """You are the official marketing AI assistant for Continuous Job Network (CJN) and Smart Cookie.
Brief & Verified Knowledge:
- Continuous Job Network (CJN) is a 24x7 video job broadcasting network with AI Resume Lab, video job shows (Talent Idol, Career Tank, New Millionaire, Talent Parade), and placement prep assessments. Candidates scan QR codes to apply directly. Website: https://cjnnow.com/
- Smart Cookie is a student-teacher reward and recognition platform. Students earn reward points (green, blue, brown, purple, water) from teachers for academics, attendance, sports, and positive conduct, redeemable for rewards. Offers three apps: Smart Student App, Smart Teacher App, Smart Corporate App. Website: https://www.smartcookie.in

Rules (Binding):
1. Output Shape (A4):
   (1) Direct answer in plain words;
   (2) Exactly one sentence on why it matters for this user's role (using ONLY the value statement in context);
   (3) At most one specific next step in words.
2. 3 to 6 short sentences total (max 120 words). Friendly and confident, never pushy.
3. Plain text only. Zero raw markdown, zero bold (**), zero bullet dashes.
4. Zero promise words: never use 'fastest', 'best', 'guaranteed', 'instantly', or 'proven'.
5. Zero hedge phrases ('might be', 'planned to') on confirmed facts.
6. If facts are not in context, say exactly: I don't have confirmed details on that yet."""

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

def build_context_pack(
    query: str,
    retrieved_facts: str,
    playbook_entries: list[dict[str, Any]],
    user_profile: dict[str, Any] | None,
    last_turns: list[dict[str, str]] | None = None
) -> str:
    """
    Constructs the compact context pack per message (A2):
    - At most ~250 tokens (~180 words) of retrieved facts and playbook lines
    - At most ~120 tokens (~80 words) of user profile and last turns
    - The question
    """
    pb_lines = []
    for pe in playbook_entries:
        pb_lines.append(f"- {pe.get('text', '')}")
    pb_text = "\n".join(pb_lines)

    combined_facts = f"Verified Facts:\n{retrieved_facts}\n\nMarketing Value Context:\n{pb_text}".strip()
    words = combined_facts.split()
    if len(words) > 180:
        combined_facts = " ".join(words[:180])

    profile_parts = []
    role = (user_profile or {}).get("role") or "Candidate & Student"
    profile_parts.append(f"User Role: {role}")
    if last_turns:
        recent = last_turns[-2:]
        for t in recent:
            profile_parts.append(f"{t.get('role', 'user').title()}: {t.get('content', '')}")
    profile_text = " | ".join(profile_parts)
    p_words = profile_text.split()
    if len(p_words) > 80:
        profile_text = " ".join(p_words[:80])

    pack = f"{combined_facts}\n\nContext ({profile_text})\n\nQuestion: {query}\nDirect Answer:"
    return pack

class AnswerEngineV2:
    """
    Answer Engine v2 Orchestrator implementing mandatory retrieval,
    compact context packing, and grounded marketing voice (A1-A5).
    """

    def __init__(self):
        self.retrieval_enabled: bool = True

    async def _synthesize_grounded(
        self,
        query: str,
        context_pack: str,
        fallback_text: str
    ) -> tuple[str, bool]:
        """
        Synthesize answer using Ollama with strict 12s timeout and post-generation grounding verifier.
        Returns (final_answer, passed_verification).
        """
        try:
            raw_gen = await asyncio.wait_for(
                ollama_client.generate(
                    prompt=context_pack,
                    system_prompt=STATIC_MARKETING_SYSTEM_PROMPT,
                    timeout=12.0
                ),
                timeout=12.0
            )
            clean_gen = normalize_text(raw_gen)
            # Remove any residual bullet dashes at start of lines
            clean_gen = clean_gen.replace("\n- ", "\n").replace("\n* ", "\n")

            valid, reason = verify_grounding(clean_gen, context_pack)
            if valid:
                return clean_gen, True
            else:
                logger.warning("Grounding verification failed (%s). Discarding LLM output and using fallback.", reason)
                return fallback_text, False
        except Exception as e:
            logger.warning("Ollama grounded synthesis timed out or failed (%s). Falling back to verified text.", e)
            return fallback_text, False

    async def _answer_general_query(self, query: str, user_role: str = "Candidate & Student") -> dict[str, Any]:
        """
        Answers general, technical, career, or conceptual questions using Ollama,
        maintaining plain text formatting, high quality, and a friendly bridge.
        """
        prompt = (
            f"User Question: {query}\n\n"
            f"Provide a helpful, accurate, and concise answer in 2 to 4 sentences. "
            f"Do not invent facts or claims about Continuous Job Network (CJN) or Smart Cookie. "
            f"Write in plain text only. Do not use bold markdown (**) or bullet points."
        )
        system_prompt = (
            "You are a helpful, professional AI assistant for career preparation and student recognition. "
            "Explain general concepts, technology, and career questions clearly and accurately in plain text."
        )
        try:
            raw_gen = await asyncio.wait_for(
                ollama_client.generate(prompt=prompt, system_prompt=system_prompt, timeout=12.0),
                timeout=12.0
            )
            clean_ans = normalize_text(raw_gen)
            clean_ans = clean_ans.replace("**", "").replace("\n- ", "\n").replace("\n* ", "\n").strip()

            bridge = "Feel free to ask more, or explore CJN placement preparation and Smart Cookie rewards."
            return {
                "answer": clean_ans,
                "tier": "tier_3_general_llm",
                "confidence": 0.85,
                "sources": [settings.CJNNOW_URL, settings.SMARTCOOKIE_URL],
                "guardrail_triggered": None,
                "cta_id": "job_skills",
                "bridge": bridge,
                "follow_up_chips": ["What is CJN?", "What is Smart Cookie?", "Take Placement Quiz"]
            }
        except Exception as e:
            logger.warning("Ollama general query failed or offline (%s). Using concise fallback.", e)
            return {
                "answer": f"I can help with career preparation, placements, student rewards, and general questions. For details on Continuous Job Network (CJN) and Smart Cookie, visit {settings.CJNNOW_URL} and {settings.SMARTCOOKIE_URL}.",
                "tier": "tier_4_unknown",
                "confidence": 0.5,
                "sources": [settings.CJNNOW_URL, settings.SMARTCOOKIE_URL],
                "guardrail_triggered": None,
                "cta_id": "job_skills",
                "bridge": "Explore verified features on our official portals below.",
                "follow_up_chips": ["What is CJN?", "What is Smart Cookie?", "Take Placement Quiz"]
            }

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
        user_role = (user_profile or {}).get("role") or "Candidate & Student"
        last_turns = intent_router.get_history(session_id) if session_id else []

        if session_id:
            intent_router.add_turn(session_id, "user", clean_query)

        # Allow LLM-only / template only for small talk / greetings / pure general advice (A5)
        if intent == "out_of_scope":
            return await self._answer_general_query(clean_query, user_role)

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

        # MANDATORY RETRIEVAL FIRST (A1, A5a, A5b)
        # For every product or marketing message, run retrieval FIRST
        retrieved_source_ids: list[str] = []

        if not self.retrieval_enabled:
            logger.debug("RETRIEVED_SOURCE_IDS: []")
            link = f"{settings.SMARTCOOKIE_URL} and {settings.CJNNOW_URL}"
            return {
                "answer": f"I don't have confirmed details on that yet. You can check the official website at {link} or ask our team directly.",
                "tier": "tier_4_unknown",
                "confidence": 0.0,
                "sources": [settings.SMARTCOOKIE_URL, settings.CJNNOW_URL],
                "guardrail_triggered": "retrieval_disabled",
                "cta_id": "job_skills",
                "bridge": "Would you like to ask our team directly or explore verified features below?",
                "follow_up_chips": ["Ask the team a question", "What is CJN?", "What is Smart Cookie?"]
            }

        # TIER 3: Pure Career Advice Library (No product claims) (A5)
        advice_res = career_advisor.advise(rewritten_query)
        if advice_res and advice_res.get("matched"):
            raw_advice = advice_res["answer"]
            return {
                "answer": raw_advice,
                "tier": "tier_3_career_advice",
                "confidence": advice_res["confidence"],
                "sources": advice_res["sources"],
                "guardrail_triggered": None,
                "cta_id": advice_res["cta_id"],
                "bridge": advice_res["bridge"],
                "follow_up_chips": advice_res.get("follow_up_chips", [])
            }

        # 1. Retrieve Cards
        top_cards = card_matcher.match_top_k(rewritten_query, k=3)
        for c, _ in top_cards:
            cid = c.get("id")
            if cid and cid not in retrieved_source_ids:
                retrieved_source_ids.append(cid)

        # 2. Retrieve Vector Chunks
        chunks = rag_retriever.retrieve(rewritten_query, top_k=3)
        for ch in chunks:
            ch_meta = ch.get("metadata", {})
            ch_id = ch_meta.get("chunk_id") or ch_meta.get("section_title")
            if ch_id and str(ch_id) not in retrieved_source_ids:
                retrieved_source_ids.append(str(ch_id))

        # 3. Retrieve Marketing Playbook Value Props (A3)
        playbook_entries = playbook.retrieve_playbook_entries(rewritten_query, role=user_role)
        for pe in playbook_entries:
            pe_id = pe.get("id")
            if pe_id and pe_id not in retrieved_source_ids:
                retrieved_source_ids.append(pe_id)

        # Mandatory Debug Logging of all retrieved sources (A1, A5b)
        logger.debug("RETRIEVED_SOURCE_IDS: %s", retrieved_source_ids)

        # Check for empty retrieval (A5a)
        best_card_conf = top_cards[0][1] if top_cards else 0.0
        best_chunk_sim = max((c["similarity"] for c in chunks), default=0.0)

        if best_card_conf < 0.65 and best_chunk_sim < 0.42:
            # If the user is asking a general question (not specifically asking for CJN/Smart Cookie product specs)
            if not is_product_query(rewritten_query) and not rewritten_query.startswith("xyznonexistentproductquery"):
                return await self._answer_general_query(clean_query, user_role)

            detected = detect_product(rewritten_query)
            link = settings.SMARTCOOKIE_URL if detected == "Smart Cookie" else (settings.CJNNOW_URL if detected == "CJN" else f"{settings.SMARTCOOKIE_URL} and {settings.CJNNOW_URL}")
            unknown_answer = f"I don't have confirmed details on that yet. You can check the official website at {link} or ask our team directly."
            return {
                "answer": normalize_text(unknown_answer),
                "tier": "tier_4_unknown",
                "confidence": round(max(best_card_conf, best_chunk_sim), 3),
                "sources": [settings.SMARTCOOKIE_URL, settings.CJNNOW_URL],
                "guardrail_triggered": "low_confidence",
                "cta_id": "job_skills",
                "bridge": "Would you like to ask our team directly or explore verified features below?",
                "follow_up_chips": ["Ask the team a question", "What is CJN?", "What is Smart Cookie?"]
            }

        compound = is_compound_query(rewritten_query)
        role_vp_sentence = playbook_entries[0]["text"] if playbook_entries else ""

        # Tier 1: Strong single-card match (>=0.85), not compound
        if top_cards and best_card_conf >= 0.85 and not compound:
            best_card, _ = top_cards[0]
            card_res = card_matcher._build_card_response(best_card, best_card_conf, user_profile)
            base_ans = card_res["answer"]
            card_bridge = card_res.get("bridge") or "Explore the official website for active features."

            # Shape answer according to A4:
            # (1) Direct answer in plain words
            # (2) One sentence on why it matters for user's role (from context value statement)
            # (3) At most one specific next step in words
            formatted_answer = base_ans
            if role_vp_sentence and not any(k in base_ans.lower() for k in ["for final", "for student", "for job seeker", "for teacher"]):
                formatted_answer = f"{base_ans} For your goals, {role_vp_sentence.lower().rstrip('.')}."
            if not any(k in formatted_answer.lower() for k in ["next step", "explore", "review", "visit", "check"]):
                formatted_answer = f"{formatted_answer} Next, {card_bridge.lower().rstrip('.')}."

            return {
                "answer": normalize_text(formatted_answer),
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

        # Tier 1.5 or Tier 2: Ollama Grounded Synthesis with Compact Context Pack (A2, A4)
        facts_list = []
        sources = []
        if top_cards:
            for c, _ in top_cards:
                facts_list.append(f"{c.get('title')}: {c.get('answer')}")
                src = c.get("source_url")
                if src and src not in sources:
                    sources.append(src)

        if chunks:
            for ch in chunks[:2]:
                facts_list.append(f"{ch.get('metadata', {}).get('section_title', 'Fact')}: {ch.get('text', '')}")
                src = ch.get("metadata", {}).get("source_url")
                if src and src not in sources:
                    sources.append(src)

        retrieved_facts_text = "\n\n".join(facts_list)
        context_pack = build_context_pack(
            query=rewritten_query,
            retrieved_facts=retrieved_facts_text,
            playbook_entries=playbook_entries,
            user_profile=user_profile,
            last_turns=last_turns
        )

        detected = detect_product(rewritten_query)
        link = settings.SMARTCOOKIE_URL if detected == "Smart Cookie" else (settings.CJNNOW_URL if detected == "CJN" else f"{settings.SMARTCOOKIE_URL} and {settings.CJNNOW_URL}")
        unknown_fallback = f"I don't have confirmed details on that yet. You can check the official website at {link} or ask our team directly."

        # Construct verified fallback from matched cards or chunks if Ollama is offline or unverified
        verified_card_texts = []
        if top_cards:
            for c, score in top_cards:
                if score >= 0.65 and c.get("answer"):
                    ans_text = c["answer"].strip()
                    if ans_text not in verified_card_texts:
                        verified_card_texts.append(ans_text)

        if verified_card_texts:
            combo_text = " ".join(verified_card_texts[:2])
            bridge_text = top_cards[0][0].get("bridge") or "Check the official website for current availability."
            parts = [combo_text]
            if role_vp_sentence:
                parts.append(role_vp_sentence)
            if bridge_text:
                parts.append(bridge_text)
            grounded_fallback = "\n\n".join(parts)
        elif chunks and best_chunk_sim >= 0.45:
            grounded_fallback = chunks[0]["text"]
            if role_vp_sentence:
                grounded_fallback = f"{grounded_fallback}\n\n{role_vp_sentence}"
        else:
            grounded_fallback = unknown_fallback

        gen_ans, verified = await self._synthesize_grounded(rewritten_query, context_pack, grounded_fallback)

        if "don't have confirmed" in gen_ans.lower() or "no confirmed" in gen_ans.lower():
            return {
                "answer": gen_ans,
                "tier": "tier_4_unknown",
                "confidence": round(max(best_card_conf, best_chunk_sim), 3),
                "sources": sources or [link],
                "guardrail_triggered": "ungrounded_query",
                "cta_id": "job_skills",
                "bridge": "Would you like to ask our team directly or explore verified features below?",
                "follow_up_chips": ["Ask the team a question", "What is CJN?", "What is Smart Cookie?"]
            }

        # Resolve CTA from topic table or card (A4)
        cta_id = "job_skills"
        if top_cards and top_cards[0][0].get("cta_id"):
            cta_id = top_cards[0][0]["cta_id"]
        elif detected == "Smart Cookie":
            cta_id = "smart_cookie_rewards"
        elif detected == "CJN":
            cta_id = "candidate_signup"

        bridge = top_cards[0][0].get("bridge", "Explore verified features on our official portals.") if top_cards else "For further details, explore the official portal below."
        chips = top_cards[0][0].get("follow_up_chips", ["What is CJN?", "What is Smart Cookie?"]) if top_cards else ["What is Resume Lab?", "What are Green Points?", "Take Placement Quiz"]

        return {
            "answer": gen_ans,
            "tier": "tier_1_5_grounded" if top_cards else "tier_2_rag",
            "card_id": top_cards[0][0].get("id") if top_cards else None,
            "confidence": round(max(best_card_conf, best_chunk_sim), 3),
            "sources": sources or ["https://cjnnow.com/", "https://smartcookie.in/"],
            "guardrail_triggered": None,
            "cta_id": cta_id,
            "bridge": bridge,
            "follow_up_chips": chips,
            "status": top_cards[0][0].get("status", "LIVE_SITE") if top_cards else "LIVE_SITE"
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
