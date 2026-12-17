"""Local copy review. Similarity finds evidence, never proves entailment."""
import json
import re
from functools import lru_cache
from pathlib import Path

from backend.app.rag.embeddings import embedding_service
from backend.app.rag.grounding_verifier import verify_grounding


@lru_cache(maxsize=1)
def evidence_index():
    path = Path(__file__).resolve().parents[3] / "knowledge/cjn/chunks.json"
    records = []
    for doc in json.loads(path.read_text(encoding="utf-8")):
        if doc["metadata"]["source_type"] != "confirmed":
            continue
        text = re.sub(r"^\[[^\]]+\]\s*", "", doc["text"]).strip()
        if text and verify_grounding(text, text)[0]:
            records.append({"id": doc["id"], "section": doc["metadata"]["section"], "text": text})
    return records, embedding_service.embed_texts([item["text"] for item in records])


def review_claims(lines: list[str]) -> list[dict]:
    records, matrix = evidence_index()
    scores = embedding_service.embed_texts(lines) @ matrix.T
    reviews = []
    for line, row in zip(lines, scores):
        top = int(row.argmax())
        evidence = records[top] if row[top] >= 0.46 else None
        source = evidence["text"] if evidence else ""
        passed, reason = verify_grounding(line, source)
        if not passed or re.search(r"\b(guarantee[sd]?|assured)\b|100%", line, re.I):
            status = "risk"
            if passed:
                reason = "outcome promise"
        elif not evidence:
            status, reason = "missing", "No close passage in confirmed CJN material."
        elif line == source:
            status, reason = "exact", "Matches published wording in the knowledge base."
        else:
            status, reason = "review", "Related wording only. Check the meaning before publishing."
        reviews.append({"claim": line, "status": status, "reason": reason.replace("_", " "),
                        "evidence": evidence})
    return reviews
