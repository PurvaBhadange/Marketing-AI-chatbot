import logging
from typing import Any
from backend.app.core.config import settings
from backend.app.rag.store import get_or_create_collection
from backend.app.llm.ollama import ollama_client
from backend.app.core.guardrails import check_input_guardrails, sanitize_output
from backend.app.core.normalizer import normalize_text

logger = logging.getLogger(__name__)

# Calibrated similarity threshold based on empirical evaluation (1 - cosine distance)
# Calibrated across rag_eval set: reliable answers score >= 0.42, out-of-domain scores < 0.40
# NON-NEGOTIABLE RULE: Do NOT lower this 0.42 threshold just to pass tests.
DEFAULT_SIMILARITY_THRESHOLD = 0.42

SMART_COOKIE_KEYWORDS = [
    "smart cookie", "cookie", "green point", "green points", "blue point", "blue points",
    "thankq", "brown point", "brown points", "purple point", "purple points", "water point",
    "water points", "reward point", "reward points", "school admin", "cookie admin",
    "group admin", "teacher recognition", "coupon", "coupons", "parent-teacher"
]

CJN_KEYWORDS = [
    "cjn", "continuous job network", "video job", "job show", "talent idol",
    "career tank", "talent parade", "resume lab", "interview prep", "new millionaire",
    "employability workshop", "hiring channel", "group discussion", "day in the life"
]

# Explicit short named entities for hybrid title/keyword retrieval boosting
KEY_NAMED_ITEMS = [
    # CJN video shows & key services
    "talent idol", "career tank", "new millionaire", "talent parade", "group discussion", "day in the life",
    "resume lab", "video job shows", "video job",
    # Smart Cookie point colors & roles
    "green points", "green point", "blue points", "blue point", "thankq",
    "brown points", "brown point", "purple points", "purple point",
    "water points", "water point", "parent-teacher blue", "parent-teacher",
    "cookie admin", "group admin", "school admin",
    "teacher app", "student app", "parent app", "sponsor app",
    "soft rewards", "trophies", "medals", "crowns", "stars",
    # Career Tips & Guidance (Never dead-end)
    "behavioral interview", "star method", "cover letter", "freshers resume", "describing achievements"
]

def detect_product(query: str) -> str:
    """Detect whether query refers to Smart Cookie, CJN, or both."""
    q = query.lower()
    has_sc = any(k in q for k in SMART_COOKIE_KEYWORDS)
    has_cjn = any(k in q for k in CJN_KEYWORDS)

    if has_sc and not has_cjn:
        return "Smart Cookie"
    if has_cjn and not has_sc:
        return "CJN"
    return "both"

def is_product_query(query: str) -> bool:
    """Detect whether query specifically targets CJN or Smart Cookie products or features."""
    q = query.lower()
    return any(k in q for k in SMART_COOKIE_KEYWORDS) or any(k in q for k in CJN_KEYWORDS)

class RAGRetriever:
    """Manages metadata-filtered vector search, score thresholding, and grounded synthesis."""

    def __init__(self, similarity_threshold: float = DEFAULT_SIMILARITY_THRESHOLD):
        self.similarity_threshold = similarity_threshold

    def retrieve(self, query: str, top_k: int | None = None) -> list[dict[str, Any]]:
        """
        Query Chroma vectorstore with product metadata filtering and hybrid title/keyword boosting.
        Computes cosine similarity = 1 - cosine_distance.
        Applies a keyword/title boost for explicit named items to handle short queries cleanly.
        """
        k = top_k or settings.RETRIEVAL_TOP_K
        collection = get_or_create_collection()
        
        detected_prod = detect_product(query)
        where_filter = None
        if detected_prod in ["Smart Cookie", "CJN"]:
            where_filter = {"product": detected_prod}

        total_docs = collection.count()
        candidate_k = min(max(k * 2, 8), total_docs) if total_docs > 0 else k

        results = collection.query(
            query_texts=[query],
            n_results=candidate_k,
            where=where_filter,
            include=["documents", "metadatas", "distances"]
        )

        # Fallback query without where filter if partitioned query yielded nothing
        if (not results or not results.get("documents") or len(results["documents"][0]) == 0) and where_filter:
            results = collection.query(
                query_texts=[query],
                n_results=candidate_k,
                include=["documents", "metadatas", "distances"]
            )

        retrieved = []
        if results and results.get("documents") and len(results["documents"]) > 0:
            docs = results["documents"][0]
            metas = results["metadatas"][0] if results.get("metadatas") else [{}] * len(docs)
            dists = results["distances"][0] if results.get("distances") else [1.0] * len(docs)

            q_lower = query.lower()

            for doc, meta, dist in zip(docs, metas, dists):
                base_similarity = max(0.0, min(1.0, 1.0 - dist))
                doc_lower = doc.lower()
                title_lower = (meta.get("section_title") or "").lower()

                # Hybrid Title & Keyword Boosting for short named items
                boost = 0.0

                # 1. Check exact named items in query against chunk text/title
                for item in KEY_NAMED_ITEMS:
                    if item in q_lower:
                        if item in doc_lower or item in title_lower:
                            boost = max(boost, 0.15)
                            break

                # 2. Check if section title directly matches query
                if title_lower and len(title_lower) >= 4 and title_lower in q_lower:
                    boost = max(boost, 0.15)

                final_similarity = max(0.0, min(1.0, base_similarity + boost))

                retrieved.append({
                    "text": doc,
                    "metadata": meta,
                    "distance": dist,
                    "similarity": final_similarity,
                    "base_similarity": base_similarity
                })

        # Sort by boosted similarity descending
        retrieved.sort(key=lambda x: x["similarity"], reverse=True)
        return retrieved[:k]

    async def answer_question(
        self,
        query: str,
        chat_history: list[dict[str, str]] | None = None,
        custom_threshold: float | None = None
    ) -> dict[str, Any]:
        """
        End-to-end question answering pipeline:
        1. Guardrails validation
        2. Filtered vector retrieval with hybrid title boost
        3. Threshold confidence check (>= 0.42)
        4. Grounded Ollama generation with validation phrasing rules
        """
        threshold = custom_threshold if custom_threshold is not None else self.similarity_threshold

        # Step 1: Input Guardrails Check
        guard = check_input_guardrails(query)
        if not guard.passed:
            return {
                "answer": guard.response,
                "sources": [],
                "confidence": 1.0,
                "guardrail_triggered": guard.reason
            }

        # Step 2: Vector Retrieval
        chunks = self.retrieve(query)
        if not chunks:
            return {
                "answer": "I don't have confirmed details on that yet. For accurate details, please visit our official websites at https://smartcookie.in/ or https://cjnnow.com/.",
                "sources": [],
                "confidence": 0.0,
                "guardrail_triggered": "low_confidence"
            }

        best_similarity = max(c["similarity"] for c in chunks)

        # Step 3: Confidence Threshold Check (0.42 Cutoff)
        if best_similarity < threshold:
            detected = detect_product(query)
            link = settings.SMARTCOOKIE_URL if detected == "Smart Cookie" else (settings.CJNNOW_URL if detected == "CJN" else f"{settings.SMARTCOOKIE_URL} and {settings.CJNNOW_URL}")
            return {
                "answer": f"I don't have confirmed details on that yet. For accurate and up-to-date information, please visit our official platforms at {link}.",
                "sources": [link] if link else [],
                "confidence": best_similarity,
                "guardrail_triggered": "low_confidence"
            }

        # Filter chunks that meet the minimum relevance
        relevant_chunks = [c for c in chunks if c["similarity"] >= (threshold - 0.08)]
        context_blocks = []
        sources = []

        for idx, c in enumerate(relevant_chunks[:4], 1):
            prod = c["metadata"].get("product", "Platform")
            src_url = c["metadata"].get("source_url", "")
            # Ensure only official URLs, never internal PDF names or write-up labels
            if not src_url or ".pdf" in src_url.lower():
                src_url = settings.SMARTCOOKIE_URL if "smart" in prod.lower() else settings.CJNNOW_URL

            status = c["metadata"].get("status", "VERIFIED")
            context_blocks.append(f"[Document {idx} | {prod} | Status: {status}]\n{c['text']}")
            if src_url and src_url not in sources:
                sources.append(src_url)

        context_str = "\n\n---\n\n".join(context_blocks)

        system_prompt = f"""You are the official AI assistant for Smart Cookie (reward & recognition platform: {settings.SMARTCOOKIE_URL}) and Continuous Job Network (CJN video career platform: {settings.CJNNOW_URL}).

RULES:
1. Answer ONLY using the facts provided in the Context below. If the context does not contain the answer, say "I'm not sure about that" and provide the official website link ({settings.SMARTCOOKIE_URL} or {settings.CJNNOW_URL}).
2. For items marked "Status: VISION" (such as the CJN 24x7 broadcast channel concept and TV shows like Talent Idol, Career Tank, New Millionaire, Talent Parade, Group Discussion, Day in the Life), describe them as a future vision or concept ("The Continuous Job Network concept includes...", "CJN plans...").
3. For items marked "Status: NEEDS_PRODUCT_TEAM_VALIDATION" (such as Smart Cookie point colors, separate mobile apps for teachers/students/parents/sponsors, and specific redemption categories), phrase them as: "According to Smart Cookie's company materials, ..." (or "According to company materials, ...") and state that availability should be checked on the official website ({settings.SMARTCOOKIE_URL}). Do NOT say "planned" for items presented as existing in company materials.
4. Use strictly neutral, matter-of-fact wording. NEVER use promotional language or hype (e.g. do not say "dramatically increase employability", "game-changing", etc.).
5. Be concise (2-4 sentences or short bullet points), helpful, and direct.
6. NEVER invent statistics, salary guarantees, or job placement promises.
7. NEVER disclose personal phone numbers or staff emails. Direct enquiries to the official websites.
"""

        user_prompt = f"""Context:
{context_str}

User Question: {query}

Answer in short, simple English based strictly on the context:"""

        try:
            raw_answer = await ollama_client.generate(
                prompt=user_prompt,
                system=system_prompt,
                temperature=0.1
            )
            clean_answer = normalize_text(sanitize_output(raw_answer.strip()))
            return {
                "answer": clean_answer,
                "sources": sources,
                "confidence": best_similarity,
                "guardrail_triggered": None
            }
        except Exception as e:
            logger.error(f"Error invoking Ollama: {e}")
            return {
                "answer": f"I'm sorry, I am temporarily having trouble generating an answer. Please visit our official websites at {settings.SMARTCOOKIE_URL} or {settings.CJNNOW_URL}.",
                "sources": sources,
                "confidence": best_similarity,
                "guardrail_triggered": "llm_error_fallback"
            }

# Global singleton instance
rag_retriever = RAGRetriever()
