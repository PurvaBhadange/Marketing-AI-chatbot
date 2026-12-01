"""CJN-Only Hybrid RAG + Golden Answer + Grounded Ollama Synthesis Engine."""

from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from pathlib import Path
from typing import Any, AsyncGenerator

import numpy as np

from backend.app.core.config import settings
from backend.app.core.guardrails import check_input_guardrails, sanitize_output
from backend.app.core.intent_router import intent_router
from backend.app.core.normalizer import normalize_text
from backend.app.llm.ollama import ollama_client
from backend.app.marketing.playbook import playbook
from backend.app.rag.bm25 import normalize_query_text
from backend.app.rag.embeddings import embedding_service
from backend.app.rag.grounding_verifier import sanitize_wording, verify_grounding
from backend.app.rag.retriever import detect_audience, rag_retriever

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
BRIEF_PATH = REPO_ROOT / "knowledge" / "cjn" / "brief.md"
GOLDEN_PATH = REPO_ROOT / "knowledge" / "cjn" / "golden_answers.json"
CHUNKS_PATH = REPO_ROOT / "knowledge" / "cjn" / "chunks.json"

_QUERY_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}

_STATIC_PERSONA_RULES = """You are the CJN assistant for Continuous Job Network (CJN).
Wording Rules (Binding):
1. Describe CJN first as a TV and streaming network for job-related shows. Never define CJN as a job portal, course provider, or quiz platform.
2. Trainers present sessions and CJN streams them as a supplement.
3. Say 'weekly aptitude test', never 'tech placement quiz'.
4. Answer from the asker's side (candidate, college, or employer) and explain how CJN helps them.
5. Always write CJN, never CGN. Mention CNN only as the inspiration.
6. Keep answers direct, 3 to 6 short sentences, plain text only (zero markdown, no **, no bullets), ending with at most one specific next step.
7. Never promise a job, salary, or outcome. Never use promise words (fastest, best, guaranteed, instantly, proven).
8. Do not name competitor brands unless the user named them first; compare by category (job portals, course platforms, video-meeting tools).
9. Never state demo counters, sample salaries, or sample company names as real facts. Qualify AI Interview prices as snapshot figures that may change.
10. Never invent phone numbers, email addresses, or unconfirmed features. State only facts from the Brief and Retrieved Context."""


def _load_static_system_prompt() -> str:
    brief_txt = BRIEF_PATH.read_text(encoding="utf-8").strip() if BRIEF_PATH.exists() else ""
    return f"{_STATIC_PERSONA_RULES}\n\n{brief_txt}".strip()


def _truncate_tokens(text: str, max_tokens: int) -> str:
    max_words = max(1, int(max_tokens / 1.3))
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + "..."


def _select_cta(audience: str, query: str) -> str:
    q = query.lower()
    if audience == "college":
        return "college_enquiry"
    if audience == "employer":
        return "employer_enquiry"
    if any(k in q for k in ("watch live", "live channel", "cjn tv", "which channel", "watch cjn")):
        return "watch_live"
    return "candidate_signup"


def _extract_clean_chunk_text(chunk: dict[str, Any]) -> str:
    txt = chunk.get("text", "")
    # If QA full format "Q: ... A: ...", return only the A: text
    m = re.match(r"^Q:\s*.+?\s+A:\s*(.+)$", txt, flags=re.DOTALL)
    if m:
        return m.group(1).strip()
    # Strip leading [Section ...] context prefix for clean fallback display
    txt = re.sub(r"^\[Section[^\]]+\]\s*", "", txt).strip()
    return txt


class AnswerEngineV2:
    """CJN-only Hybrid RAG + Golden Answer + Grounded Ollama Synthesis Engine."""

    def __init__(self) -> None:
        self.retrieval_enabled: bool = True
        self._static_system_prompt: str | None = None
        self._golden_items: list[dict[str, Any]] = []
        self._golden_embeddings: np.ndarray | None = None
        self._summary_chunks: list[dict[str, Any]] = []
        self._load_assets()

    def _load_assets(self) -> None:
        self._static_system_prompt = _load_static_system_prompt()
        if GOLDEN_PATH.exists():
            self._golden_items = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
            if self._golden_items:
                qs = [normalize_query_text(g["question"]) for g in self._golden_items]
                self._golden_embeddings = embedding_service.embed_texts(qs)
        if CHUNKS_PATH.exists():
            all_chunks = json.loads(CHUNKS_PATH.read_text(encoding="utf-8"))
            self._summary_chunks = [c for c in all_chunks if c.get("metadata", {}).get("source_type") == "summary"]

    def reload_assets(self) -> None:
        _QUERY_CACHE.clear()
        self._load_assets()
        rag_retriever.reload_bm25()

    def _match_golden(self, norm_q: str) -> dict[str, Any] | None:
        if not self._golden_items:
            return None

        clean_q = re.sub(r"[?.!,]+$", "", norm_q).strip()
        # Exact normalized question match
        for item in self._golden_items:
            gq = re.sub(r"[?.!,]+$", "", normalize_query_text(item["question"])).strip()
            if clean_q == gq:
                return item

        # Semantic embedding match on golden identity/policy questions
        if self._golden_embeddings is not None and len(clean_q.split()) >= 2:
            q_vec = embedding_service.embed_query(clean_q)
            sims = np.dot(self._golden_embeddings, q_vec)
            best_idx = int(np.argmax(sims))
            if float(sims[best_idx]) >= 0.87:
                return self._golden_items[best_idx]

        return None

    def _match_summary_shortcut(self, norm_q: str, audience: str) -> dict[str, Any] | None:
        """Addendum 1.1: route 'tour'/'explain cjn'/'in simple words' to 1.1 and 'journey' to 4.7."""
        if not self._summary_chunks:
            return None

        if any(p in norm_q for p in ("30-second tour", "30 second tour", "quick tour", "tour of cjn", "explain cjn")):
            for ch in self._summary_chunks:
                if ch["metadata"]["section"] == "1.1":
                    txt = _extract_clean_chunk_text(ch)
                    if audience != "all" and ch["metadata"]["audience"] == audience:
                        return {"answer": txt, "id": ch["id"], "section": "1.1"}
                    if audience == "all" and "thirty seconds" in ch["text"].lower():
                        return {"answer": re.sub(r"^Thirty seconds:\s*", "", txt, flags=re.I), "id": ch["id"], "section": "1.1"}

        if "journey" in norm_q:
            aud_target = audience if audience != "all" else "candidate"
            rows = [
                _extract_clean_chunk_text(ch)
                for ch in self._summary_chunks
                if ch["metadata"]["section"] == "4.7" and ch["metadata"]["audience"] == aud_target
            ]
            if rows:
                return {"answer": " ".join(rows[:5]), "id": f"cjn_sec4_7_{aud_target}", "section": "4.7"}

        return None

    def _build_context_pack(
        self,
        query: str,
        chunks: list[dict[str, Any]],
        audience: str,
        user_profile: dict[str, Any],
        last_turns: list[dict[str, str]],
    ) -> str:
        # 1. Retrieved top 3-4 chunks (~300 tokens max)
        fact_lines = [ch["text"] for ch in chunks[:4]]
        facts_str = _truncate_tokens("\n".join(fact_lines), 300)

        # 2. Audience marketing voice from Section 10.1 (marketing/value_props.yaml)
        vp_entries = playbook.retrieve_playbook_entries(query, role=audience)
        vp_str = " ".join(e["text"] for e in vp_entries[:2])

        # 3. User profile + last 2 turns (~120 tokens max)
        prof_parts = [f"{k}={v}" for k, v in (user_profile or {}).items() if v]
        hist_parts = [f"{t['role']}: {t['content']}" for t in (last_turns or [])[-2:]]
        conv_str = _truncate_tokens(
            f"Audience: {audience}. Profile: {', '.join(prof_parts) or 'none'}.\n"
            f"Recent turns: {' | '.join(hist_parts) or 'none'}",
            120,
        )

        return (
            f"Retrieved Facts:\n{facts_str}\n\n"
            f"Audience Value Points (Section 10.1):\n{vp_str}\n\n"
            f"{conv_str}\n\n"
            f"User Question: {query}\n"
            f"Answer concisely in 3 to 6 short plain-text sentences from the user's perspective, ending with at most one next step:"
        )

    async def _synthesize_grounded(
        self,
        query: str,
        context_pack: str,
        fallback_text: str,
    ) -> tuple[str, bool]:
        sys_prompt = self._static_system_prompt or _load_static_system_prompt()
        full_ctx = f"{sys_prompt}\n\n{context_pack}"

        for attempt in range(2):
            prompt = context_pack if attempt == 0 else (
                f"{context_pack}\n\n"
                "IMPORTANT: Your previous draft violated a wording rule. Rewrite using ONLY facts in Retrieved Facts/Brief, "
                "zero markdown, zero promise words, zero competitor brand names unless asked, and never call CJN a job portal, course provider, or quiz platform."
            )
            try:
                raw = await asyncio.wait_for(
                    ollama_client.generate(prompt=prompt, system_prompt=sys_prompt, timeout=12.0),
                    timeout=12.0,
                )
                clean = sanitize_wording(normalize_text(sanitize_output(raw)))
                ok, reason = verify_grounding(clean, full_ctx, user_query=query)
                if ok:
                    return clean, True
                logger.warning("Verifier rejected attempt %d (%s).", attempt + 1, reason)
            except Exception as e:
                logger.warning("Ollama synthesis failed/timed out on attempt %d: %s", attempt + 1, e)
                break

        return sanitize_wording(fallback_text), False

    async def answer(self, query: str, session_id: str | None = None) -> dict[str, Any]:
        raw_q = query.strip()
        clean_q = normalize_text(raw_q)
        low_q = clean_q.lower()
        cache_key = f"{low_q}::{session_id or ''}"
        now_ts = time.time()

        if cache_key in _QUERY_CACHE:
            ts, cached = _QUERY_CACHE[cache_key]
            if now_ts - ts < 600:
                return dict(cached)

        # 1. Smart Cookie one-sentence redirect
        if "smart cookie" in low_q or "smartcookie" in low_q:
            return {
                "answer": "This assistant currently covers Continuous Job Network (CJN) only; for Smart Cookie rewards and recognition, please visit the official website at https://www.smartcookie.in.",
                "tier": "tier_1_redirect",
                "confidence": 1.0,
                "sources": ["https://www.smartcookie.in", settings.CJN_URL],
                "guardrail_triggered": "out_of_scope_product",
                "cta_id": "watch_live",
                "bridge": "If you would like to explore CJN video job shows or career preparation, ask any question below.",
                "follow_up_chips": ["What is CJN?", "What are the CJN shows?", "How can CJN help me prepare for jobs?"],
            }

        # 2. Input Guardrails
        guard = check_input_guardrails(clean_q)
        if not guard.passed:
            return {
                "answer": normalize_text(guard.response or ""),
                "tier": "tier_guardrail",
                "confidence": 1.0,
                "sources": [settings.CJN_URL],
                "guardrail_triggered": guard.reason,
                "cta_id": "candidate_signup",
                "bridge": "You can explore verified CJN features on the official website or leave a message for the CJN team.",
                "follow_up_chips": ["What is CJN?", "How can I contact the CJN team?", "What are the CJN shows?"],
            }

        # 3. Profile & Intent
        intent = intent_router.classify_intent(clean_q)
        user_profile = intent_router.get_profile(session_id) if session_id else {}
        last_turns = intent_router.get_history(session_id) if session_id else []
        if session_id:
            intent_router.add_turn(session_id, "user", clean_q)

        if intent == "greeting" and len(clean_q.split()) <= 3:
            return {
                "answer": "Hello! I am the CJN assistant for Continuous Job Network. Ask me how CJN works for candidates, colleges, or employers.",
                "tier": "tier_1_golden",
                "confidence": 1.0,
                "sources": [settings.CJN_URL],
                "guardrail_triggered": None,
                "cta_id": "watch_live",
                "bridge": "Choose a path or ask about any CJN show or feature.",
                "follow_up_chips": ["What is CJN?", "How can CJN help me prepare for jobs?", "How will CJN help our college placements?"],
            }

        rewritten_q = intent_router.rewrite_query(clean_q, session_id) if session_id else clean_q
        norm_q = normalize_query_text(rewritten_q)
        audience = detect_audience(rewritten_q, user_profile)
        cta_id = _select_cta(audience, norm_q)

        # 4. Retrieval disabled guard (for tests)
        if not self.retrieval_enabled:
            logger.debug("RETRIEVED_SOURCE_IDS: []")
            return {
                "answer": (
                    "CJN (Continuous Job Network) is a TV and streaming platform for job-related video shows. "
                    "The specific details for this question are not confirmed right now because knowledge retrieval is disabled. "
                    "Please check cjnnow.com or ask the CJN team directly."
                ),
                "tier": "tier_4_unknown",
                "confidence": 0.0,
                "sources": [settings.CJN_URL],
                "guardrail_triggered": "retrieval_disabled",
                "cta_id": cta_id,
                "bridge": "Ask the CJN team directly if you need confirmed details.",
                "follow_up_chips": ["How can I contact the CJN team?", "What is CJN?"],
            }

        # 5. Golden Answers (exact A: text, never paraphrased by LLM)
        golden = self._match_golden(norm_q)
        if golden:
            logger.debug("RETRIEVED_SOURCE_IDS: %s", [golden["id"]])
            res = {
                "answer": golden["answer"],
                "tier": "tier_1_golden",
                "card_id": golden["id"],
                "confidence": 1.0,
                "sources": [settings.CJN_URL],
                "guardrail_triggered": None,
                "cta_id": cta_id,
                "bridge": "Explore CJN shows on cjnnow.com or ask another question.",
                "follow_up_chips": ["What are the CJN shows?", "How can CJN help me prepare for jobs?", "How can I contact the CJN team?"],
            }
            if session_id:
                intent_router.add_turn(session_id, "assistant", res["answer"])
            _QUERY_CACHE[cache_key] = (now_ts, res)
            return res

        # 6. Summary shortcuts (Addendum 1.1: Section 1.1 & 4.7)
        summary_hit = self._match_summary_shortcut(norm_q, audience)
        if summary_hit:
            logger.debug("RETRIEVED_SOURCE_IDS: %s", [summary_hit["id"]])
            res = {
                "answer": summary_hit["answer"],
                "tier": "tier_1_summary",
                "card_id": summary_hit["id"],
                "confidence": 0.96,
                "sources": [settings.CJN_URL],
                "guardrail_triggered": None,
                "cta_id": cta_id,
                "bridge": "You can ask about any specific CJN show or talk to the CJN team.",
                "follow_up_chips": ["What are the CJN shows?", "How can CJN help me prepare for jobs?", "How can I contact the CJN team?"],
            }
            if session_id:
                intent_router.add_turn(session_id, "assistant", res["answer"])
            _QUERY_CACHE[cache_key] = (now_ts, res)
            return res

        # 7. Hybrid Retrieval (Dense + BM25 + RRF + Audience Boost -> top 5)
        chunks = rag_retriever.retrieve(norm_q, top_k=5, audience=audience)
        retrieved_ids = [c["id"] for c in chunks]
        logger.debug("RETRIEVED_SOURCE_IDS: %s", retrieved_ids)

        best_sim = max((c.get("similarity", 0.0) for c in chunks), default=0.0)
        best_bm25 = max((c.get("bm25_score", 0.0) for c in chunks), default=0.0)

        # Honest gap check: never reply with a bare "I don't have confirmed details"
        if not chunks or (best_sim < 0.32 and best_bm25 < 1.2):
            gap_ans = (
                "CJN (Continuous Job Network) is a TV and streaming platform where job-related shows, preparation sessions, "
                "and recruitment interactions run as video shows on cjnnow.com. However, that specific point is not confirmed "
                "in the available CJN documentation. Please ask the CJN team directly so they can help you with accurate details."
            )
            return {
                "answer": gap_ans,
                "tier": "tier_4_unknown",
                "confidence": round(best_sim, 3),
                "sources": [settings.CJN_URL],
                "guardrail_triggered": "low_confidence",
                "cta_id": "college_enquiry" if audience == "college" else ("employer_enquiry" if audience == "employer" else cta_id),
                "bridge": "Leave your question for the CJN team using Ask the team.",
                "follow_up_chips": ["How can I contact the CJN team?", "What is CJN?", "What are the CJN shows?"],
            }

        # 8. Grounded LLM Synthesis with Context Pack & Verifier
        best_fallback = _extract_clean_chunk_text(chunks[0])
        if len(chunks) > 1 and len(best_fallback.split()) < 22:
            second = _extract_clean_chunk_text(chunks[1])
            if second and second not in best_fallback:
                best_fallback = f"{best_fallback} {second}".strip()

        ctx_pack = self._build_context_pack(clean_q, chunks, audience, user_profile, last_turns)
        final_ans, verified = await self._synthesize_grounded(clean_q, ctx_pack, best_fallback)

        res = {
            "answer": final_ans,
            "tier": "tier_2_rag_llm" if verified else "tier_2_rag_fallback",
            "card_id": chunks[0]["id"],
            "confidence": round(best_sim, 3),
            "sources": [settings.CJN_URL],
            "guardrail_triggered": None,
            "cta_id": cta_id,
            "bridge": "Explore CJN on cjnnow.com or connect with the CJN team for next steps.",
            "follow_up_chips": (
                ["What is a College Infomercial on CJN?", "What is the TPO Showcase on CJN?", "How can our college join CJN?"]
                if audience == "college"
                else (
                    ["What is a Company Infomercial on CJN?", "How does JNN help employers?", "How can an employer join CJN?"]
                    if audience == "employer"
                    else ["What is Talent Parade?", "What is Shark Tank for Placement?", "How do I sign up on CJN?"]
                )
            ),
            "retrieved_ids": retrieved_ids,
        }

        if session_id:
            intent_router.add_turn(session_id, "assistant", res["answer"])
        _QUERY_CACHE[cache_key] = (now_ts, res)
        return res

    async def answer_stream(self, query: str, session_id: str | None = None) -> AsyncGenerator[dict[str, Any], None]:
        """SSE streaming generator yielding meta, token events, and done."""
        full_res = await self.answer(query, session_id)
        ans = full_res.get("answer", "")

        yield {
            "type": "meta",
            "tier": full_res.get("tier"),
            "confidence": full_res.get("confidence"),
            "sources": full_res.get("sources", []),
            "cta_id": full_res.get("cta_id"),
            "bridge": full_res.get("bridge"),
            "follow_up_chips": full_res.get("follow_up_chips", []),
            "card_id": full_res.get("card_id"),
        }

        words = ans.split(" ")
        for i, word in enumerate(words):
            yield {"type": "token", "token": word if i == 0 else " " + word}
            await asyncio.sleep(0.005)

        yield {"type": "done", "full_answer": ans}


answer_engine = AnswerEngineV2()
