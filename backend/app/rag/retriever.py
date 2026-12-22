"""Hybrid CJN RAG Retriever: Dense Chroma + BM25 merged with Reciprocal Rank Fusion (RRF) and Audience Boosting."""

from __future__ import annotations

import logging
import json
import re
from pathlib import Path
from typing import Any

from backend.app.rag.bm25 import BM25Index, normalize_query_text
from backend.app.rag.store import get_or_create_collection

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
BM25_INDEX_PATH = REPO_ROOT / "knowledge" / "cjn" / "chunks.json"

CANDIDATE_MARKERS = (
    "student", "third year", "third-year", "final year", "final-year", "btech", "b.tech",
    "fresher", "internship", "job seeker", "candidate", "my resume", "my offer",
    "interview", "aptitude", "coding", "practice", "my drives", "salary ladder",
    "experienced professional", "ca ", "accountant",
)
COLLEGE_MARKERS = (
    "college", "tpo", "placement officer", "our college", "our students", "campus",
    "faculty", "dean", "hod", "principal", "ppu", "ppo", "college infomercial", "tpo showcase",
)
EMPLOYER_MARKERS = (
    "company", "employer", "hiring", "recruiter", "hr ", "hr manager", "our vacancies",
    "company infomercial", "hire on cjn", "cabin", "judge", "job description",
)


def detect_audience(query: str, user_profile: dict[str, Any] | None = None) -> str:
    """Detect target audience from query keywords and session profile."""
    q = f" {normalize_query_text(query)} "
    if any(m in q for m in COLLEGE_MARKERS):
        return "college"
    if any(m in q for m in EMPLOYER_MARKERS):
        return "employer"
    if any(m in q for m in CANDIDATE_MARKERS):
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


class HybridCJNRetriever:
    """Combines Chroma dense vector search and BM25 using Reciprocal Rank Fusion."""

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
        Run dense + BM25 search, fuse with RRF (k=60), boost matching audience,
        and return top_k chunks/QA records.
        """
        norm_q = normalize_query_text(query)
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
                    # Collapse qa_question / qa_full onto canonical qa_id if present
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
                        # Prefer qa_full text if available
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

        # 3. Audience Boosting (boost, never filter)
        results = list(fused.values())
        for item in results:
            item_aud = item.get("metadata", {}).get("audience", "all")
            if audience != "all" and item_aud == audience:
                item["rrf_score"] *= 1.25
            # Use actual dense cosine similarity for confidence threshold checks
            item["similarity"] = round(item["dense_sim"], 4)

        results.sort(key=lambda x: (x["rrf_score"], x["dense_sim"]), reverse=True)
        return results[:top_k]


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
