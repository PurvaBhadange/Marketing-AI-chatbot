import logging
from typing import Any
from backend.app.core.config import settings
from backend.app.rag.store import get_or_create_collection
from backend.app.llm.ollama import ollama_client
from backend.app.core.guardrails import check_input_guardrails, sanitize_output

logger = logging.getLogger(__name__)

# Calibrated similarity threshold based on empirical evaluation (1 - cosine distance)
# Calibrated across rag_eval set: reliable answers score >= 0.42, out-of-domain scores < 0.40
DEFAULT_SIMILARITY_THRESHOLD = 0.42

SMART_COOKIE_KEYWORDS = [
    "smart cookie", "cookie", "green point", "blue point", "thankq", "brown point",
    "purple point", "water point", "reward point", "school admin", "cookie admin",
    "teacher recognition", "coupon"
]

CJN_KEYWORDS = [
    "cjn", "continuous job network", "video job", "job show", "talent idol",
    "career tank", "talent parade", "resume lab", "interview prep", "new millionaire",
    "employability workshop", "hiring channel"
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

class RAGRetriever:
    """Manages metadata-filtered vector search, score thresholding, and grounded synthesis."""

    def __init__(self, similarity_threshold: float = DEFAULT_SIMILARITY_THRESHOLD):
        self.similarity_threshold = similarity_threshold

    def retrieve(self, query: str, top_k: int | None = None) -> list[dict[str, Any]]:
        """
        Query Chroma vectorstore with product metadata filtering.
        Computes cosine similarity = 1 - cosine_distance.
        """
        k = top_k or settings.RETRIEVAL_TOP_K
        collection = get_or_create_collection()
        
        detected_prod = detect_product(query)
        where_filter = None
        if detected_prod in ["Smart Cookie", "CJN"]:
            where_filter = {"product": detected_prod}

        results = collection.query(
            query_texts=[query],
            n_results=k,
            where=where_filter,
            include=["documents", "metadatas", "distances"]
        )

        retrieved = []
        if results and results.get("documents") and len(results["documents"]) > 0:
            docs = results["documents"][0]
            metas = results["metadatas"][0] if results.get("metadatas") else [{}] * len(docs)
            dists = results["distances"][0] if results.get("distances") else [1.0] * len(docs)

            for doc, meta, dist in zip(docs, metas, dists):
                # Cosine distance to cosine similarity
                similarity = max(0.0, min(1.0, 1.0 - dist))
                retrieved.append({
                    "text": doc,
                    "metadata": meta,
                    "distance": dist,
                    "similarity": similarity
                })

        return retrieved

    async def answer_question(
        self,
        query: str,
        chat_history: list[dict[str, str]] | None = None,
        custom_threshold: float | None = None
    ) -> dict[str, Any]:
        """
        End-to-end question answering pipeline:
        1. Guardrails validation
        2. Filtered vector retrieval
        3. Threshold confidence check
        4. Grounded Ollama generation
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
                "answer": "I'm not sure about that. For accurate details, please visit our official websites at https://smartcookie.in/ or https://cjnnow.com/.",
                "sources": [],
                "confidence": 0.0,
                "guardrail_triggered": "low_confidence_fallback"
            }

        best_similarity = max(c["similarity"] for c in chunks)

        # Step 3: Confidence Threshold Check
        if best_similarity < threshold:
            detected = detect_product(query)
            link = settings.SMARTCOOKIE_URL if detected == "Smart Cookie" else (settings.CJNNOW_URL if detected == "CJN" else f"{settings.SMARTCOOKIE_URL} and {settings.CJNNOW_URL}")
            return {
                "answer": f"I'm not sure about that. For accurate and up-to-date information, please visit our official platforms at {link}.",
                "sources": [],
                "confidence": best_similarity,
                "guardrail_triggered": "low_confidence_fallback"
            }

        # Filter chunks that meet the minimum relevance
        relevant_chunks = [c for c in chunks if c["similarity"] >= (threshold - 0.08)]
        context_blocks = []
        sources = []

        for idx, c in enumerate(relevant_chunks[:4], 1):
            prod = c["metadata"].get("product", "Platform")
            src_url = c["metadata"].get("source_url", "")
            status = c["metadata"].get("status", "VERIFIED")
            context_blocks.append(f"[Document {idx} | {prod} | Status: {status}]\n{c['text']}")
            if src_url and src_url not in sources:
                sources.append(src_url)

        context_str = "\n\n---\n\n".join(context_blocks)

        system_prompt = f"""You are the official AI marketing assistant for Smart Cookie (reward & recognition platform: {settings.SMARTCOOKIE_URL}) and Continuous Job Network (CJN video career platform: {settings.CJNNOW_URL}).

RULES:
1. Answer ONLY using the facts provided in the Context below. If the context does not contain the answer, say "I'm not sure about that" and provide the official link.
2. For items marked "Status: VISION" and PDF design details (such as colored point types, separate role-based apps, and video broadcast shows), ALWAYS describe them as "planned", "designed to", or "architected for", NEVER as confirmed live facts. Direct users to the official websites for currently active live features.
3. Be friendly, concise (2-4 sentences or short bullet points), and helpful.
4. NEVER invent statistics, salary guarantees, or job promises.
5. NEVER disclose personal phone numbers or staff emails. Direct enquiries to the official websites.
"""

        user_prompt = f"""Context:
{context_str}

User Question: {query}

Answer in short, simple English based strictly on the context:"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        try:
            raw_answer = await ollama_client.chat(messages)
            answer = sanitize_output(raw_answer)
        except Exception as e:
            logger.error("LLM generation error: %s", e)
            answer = f"I'm having trouble connecting to my AI engine right now, but you can learn more directly at {settings.SMARTCOOKIE_URL} and {settings.CJNNOW_URL}."

        return {
            "answer": answer,
            "sources": sources,
            "confidence": best_similarity,
            "guardrail_triggered": None
        }

rag_retriever = RAGRetriever()
