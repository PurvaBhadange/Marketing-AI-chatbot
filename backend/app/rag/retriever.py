"""Hybrid CJN RAG Retriever: Dense Chroma + BM25 merged with RRF, Semantic Reranking, and Audience Boosting."""

from __future__ import annotations

import logging
import json
import re
from pathlib import Path
from typing import Any

import numpy as np

from backend.app.core.intent_router import expand_student_shorthand
from backend.app.rag.bm25 import BM25Index, normalize_query_text
from backend.app.rag.embeddings import embedding_service
from backend.app.rag.store import get_or_create_collection

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
BM25_INDEX_PATH = REPO_ROOT / "knowledge" / "cjn" / "chunks.json"

CANDIDATE_MARKERS = (
    "student", "third year", "third-year", "final year", "final-year", "second year", "first year",
    "btech", "b.tech", "bca", "mca", "mba",
    "fresher", "internship", "job seeker", "candidate", "my resume", "my offer",
    "interview", "aptitude", "coding", "practice", "my drives", "salary ladder",
    "experienced professional", "ca ", "accountant",
)
COLLEGE_MARKERS = (
    "college", "tpo", "placement officer", "placement cell", "our college", "prompt engineering", "our students", "campus",
    "faculty", "dean", "hod", "principal", "ppu", "ppo", "college infomercial", "tpo showcase",
)
EMPLOYER_MARKERS = (
    "company", "employer", "hiring", "recruiter", "hr ", "hr manager", "our vacancies",
    "company infomercial", "hire on cjn", "cabin", "judge", "job description", "post a job", "job posting", "recruiting",
)

_QUERY_STOPWORDS = frozenset(
    "a an the is are am was were be been being have has had do does did will would could should "
    "can may might must shall i me my we our you your he she it they them this that these those "
    "what which who whom whose where when why how in on at to for of with by from as into about "
    "and or but if so than then please tell explain".split()
)


def detect_audience(query: str, user_profile: dict[str, Any] | None = None) -> str:
    """Detect target audience from query keywords and session profile."""
    expanded = expand_student_shorthand(query)
    q = f" {normalize_query_text(expanded)} "

    has_student_identity = bool(re.search(r"\b(i am|i'm|im)\b.*\b(student|fresher|btech|b\.tech|bca|mca|third year|final year)\b", q))
    has_hiring_intent = bool(re.search(r"\b(post a job|job posting|our job|hire|hiring|recruiter|recruiting|our vacancies|employer portal)\b", q))

    if has_hiring_intent and not has_student_identity:
        return "employer"
    if any(m in q for m in COLLEGE_MARKERS):
        return "college"
    if any(m in q for m in EMPLOYER_MARKERS) and not has_student_identity:
        return "employer"
    if has_student_identity or any(m in q for m in CANDIDATE_MARKERS):
        return "candidate"

    if user_profile:
        role = str(user_profile.get("role", "")).lower()
        if "college" in role or "tpo" in role or "teacher" in role:
            return "college"
        if "employer" in role or "recruiter" in role or "hr" in role:
            return "employer"
        if "student" in role or "fresher" in role or "candidate" in role:
            return "candidate"

    return "all"


def detect_product(query: str) -> str:
    """CJN-only scope: returns 'CJN'."""
    return "CJN"


def is_product_query(query: str) -> bool:
    """All CJN queries are handled through the CJN retrieval pipeline."""
    q = normalize_query_text(query)
    return bool(
        re.search(
            r"\b(cjn|continuous job network|jnn|job news|talent parade|shark tank|offer room|"
            r"salary ladder|infomercial|tpo|project showcase|alumni|ai interview|aptitude|"
            r"group discussion|gd|video resume|qr|cjnnow|browse jobs|my drives|practice)\b",
            q,
        )
    )


def _content_tokens(text: str) -> set[str]:
    toks = set(re.findall(r"[a-z0-9]+", text.lower()))
    return {t for t in toks if len(t) > 1 and t not in _QUERY_STOPWORDS}


class HybridCJNRetriever:
    """Combines Chroma dense vector search and BM25 using RRF + semantic reranking."""

    def __init__(self) -> None:
        self._bm25: BM25Index | None = None

    def _get_bm25(self) -> BM25Index | None:
        if self._bm25 is None and BM25_INDEX_PATH.exists():
            docs = json.loads(BM25_INDEX_PATH.read_text(encoding="utf-8"))
            self._bm25 = BM25Index([d for d in docs if d["metadata"]["record_type"] != "qa_question"])
        return self._bm25

    def reload_bm25(self) -> None:
        self._bm25 = None
        self._get_bm25()

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        audience: str = "all",
    ) -> list[dict[str, Any]]:
        """
        Run dense + BM25 search, fuse with RRF (k=60), rerank semantically with
        dense similarity + lexical token coverage + audience boosting, and return top_k.
        """
        expanded = expand_student_shorthand(query)
        norm_q = normalize_query_text(expanded)
        if not norm_q:
            return []

        rrf_k = 60.0
        fused: dict[str, dict[str, Any]] = {}

        # 1. Dense Chroma Search
        try:
            collection = get_or_create_collection()
            n_items = collection.count()
            if n_items > 0:
                res = collection.query(
                    query_texts=[norm_q],
                    n_results=min(15, n_items),
                    include=["documents", "metadatas", "distances"],
                )
                ids = res.get("ids", [[]])[0]
                docs = res.get("documents", [[]])[0]
                metas = res.get("metadatas", [[]])[0]
                dists = res.get("distances", [[]])[0]

                for rank, (doc_id, doc_txt, meta, dist) in enumerate(zip(ids, docs, metas, dists), start=1):
                    sim = max(0.0, 1.0 - float(dist))
                    canonical_id = meta.get("qa_id") or doc_id
                    if canonical_id not in fused:
                        fused[canonical_id] = {
                            "id": canonical_id,
                            "vector_id": doc_id,
                            "text": doc_txt,
                            "metadata": meta,
                            "dense_sim": sim,
                            "bm25_score": 0.0,
                            "rrf_score": 0.0,
                        }
                    else:
                        fused[canonical_id]["dense_sim"] = max(fused[canonical_id]["dense_sim"], sim)
                        if meta.get("record_type") == "qa_full":
                            fused[canonical_id]["text"] = doc_txt
                            fused[canonical_id]["metadata"] = meta
                    if not fused[canonical_id]["rrf_score"]:
                        fused[canonical_id]["rrf_score"] = 1.0 / (rrf_k + rank)
        except Exception as e:
            logger.warning("Dense retrieval failed: %s", e)

        # 2. BM25 Search
        bm25 = self._get_bm25()
        if bm25 is not None:
            bm25_hits = bm25.search(norm_q, top_k=15)
            for rank, (doc, b_score) in enumerate(bm25_hits, start=1):
                meta = doc.get("metadata", {})
                canonical_id = meta.get("qa_id") or doc["id"]
                if canonical_id not in fused:
                    fused[canonical_id] = {
                        "id": canonical_id,
                        "vector_id": doc["id"],
                        "text": doc["text"],
                        "metadata": meta,
                        "dense_sim": 0.0,
                        "bm25_score": float(b_score),
                        "rrf_score": 0.0,
                    }
                else:
                    if meta.get("record_type") == "qa_full":
                        fused[canonical_id].update(text=doc["text"], metadata=meta, vector_id=doc["id"])
                    fused[canonical_id]["bm25_score"] = max(fused[canonical_id]["bm25_score"], float(b_score))
                fused[canonical_id]["rrf_score"] += 1.0 / (rrf_k + rank)

        results = list(fused.values())
        if not results:
            return []

        # 3. Semantic Reranking + Audience Boosting
        missing_dense = [item for item in results if item["dense_sim"] == 0.0 and item.get("text")]
        if missing_dense:
            try:
                q_vec = embedding_service.embed_query(norm_q)
                doc_vecs = embedding_service.embed_texts([it["text"] for it in missing_dense])
                sims = np.dot(doc_vecs, q_vec)
                for item, s in zip(missing_dense, sims):
                    item["dense_sim"] = max(0.0, float(s))
            except Exception as e:
                logger.debug("Semantic backfill skipped: %s", e)

        q_toks = _content_tokens(norm_q)
        max_rrf = max((item["rrf_score"] for item in results), default=1.0) or 1.0

        for item in results:
            doc_toks = _content_tokens(item.get("text", ""))
            coverage = (len(q_toks & doc_toks) / max(len(q_toks), 1)) if q_toks else 0.0
            norm_rrf = item["rrf_score"] / max_rrf
            rerank_score = 0.50 * norm_rrf + 0.35 * item["dense_sim"] + 0.15 * coverage

            item_aud = item.get("metadata", {}).get("audience", "all")
            if audience != "all" and item_aud == audience:
                rerank_score *= 1.20
                item["rrf_score"] *= 1.25

            item["token_coverage"] = round(coverage, 4)
            item["rerank_score"] = round(rerank_score, 4)
            item["similarity"] = round(item["dense_sim"], 4)

        results.sort(key=lambda x: (x["rerank_score"], x["dense_sim"]), reverse=True)
        return results[:top_k]

    def validate_context(self, query: str, chunks: list[dict[str, Any]], min_sim: float = 0.32) -> list[dict[str, Any]]:
        """Filter retrieved chunks by semantic + lexical relevance thresholds."""
        if not chunks:
            return []
        valid: list[dict[str, Any]] = []
        for ch in chunks:
            sim = float(ch.get("similarity", ch.get("dense_sim", 0.0)))
            bm25 = float(ch.get("bm25_score", 0.0))
            cov = float(ch.get("token_coverage", 0.0))
            if sim >= min_sim or (bm25 >= 1.8 and cov >= 0.20):
                valid.append(ch)
        return valid


rag_retriever = HybridCJNRetriever()


def retrieve_topics(query: str, audience: str, top_k: int = 5) -> list[dict[str, Any]]:
    """Retain the original ranking and reserve a slot per supported subquestion."""
    primary = rag_retriever.retrieve(query, top_k=top_k, audience=audience)
    parts = re.split(r"[?;]+|\band\s+(?=how|what|where|can|which|does|is )", query, flags=re.I)
    parts = [s.strip() for s in parts if len(s.split()) >= 3]
    if len(parts) < 2:
        return primary
    from backend.app.rag.bm25 import tokenize

    selected = {}
    for part in parts[:3]:
        terms = set(tokenize(part)) - {"cjn", "job", "jobs", "please"}
        if not terms:
            continue
        ranked = []
        for hit in rag_retriever.retrieve(part, top_k=top_k, audience=audience):
            meta = hit.get("metadata", {})
            if meta.get("record_type") == "qa_question":
                continue
            if audience != "all" and meta.get("audience", "all") not in ("all", audience):
                continue
            overlap = len(terms.intersection(tokenize(hit["text"]))) / len(terms)
            if overlap >= .5 and (hit.get("similarity", 0) >= .44 or hit.get("bm25_score", 0) >= 1.6):
                ranked.append((overlap, hit))
        if ranked:
            winner = max(ranked, key=lambda item: item[0])[1]
            selected[winner["id"]] = winner
    for hit in primary:
        selected.setdefault(hit["id"], hit)
    return list(selected.values())[:top_k]
