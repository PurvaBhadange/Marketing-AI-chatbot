"""Lightweight, zero-dependency BM25Okapi index with synonym expansion for CJN RAG."""

from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
SYNONYMS_PATH = REPO_ROOT / "knowledge" / "cjn" / "synonyms.yaml"

_STOPWORDS = frozenset(
    {
        "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
        "in", "on", "at", "to", "for", "of", "with", "by", "from", "as",
        "and", "or", "but", "if", "then", "so", "do", "does", "did", "can",
        "could", "will", "would", "should", "may", "might", "i", "me", "my",
        "we", "our", "you", "your", "it", "its", "they", "their", "this",
        "that", "these", "those", "am", "have", "has", "had",
        "what", "how", "why", "who", "where", "which", "when",
    }
)


def load_synonyms_config() -> tuple[list[tuple[re.Pattern[str], str]], dict[str, list[str]]]:
    """Load replacements and synonym expansions from knowledge/cjn/synonyms.yaml."""
    if not SYNONYMS_PATH.exists():
        return [], {}
    data = yaml.safe_load(SYNONYMS_PATH.read_text(encoding="utf-8")) or {}
    replacements: list[tuple[re.Pattern[str], str]] = []
    for pat, repl in (data.get("replacements") or {}).items():
        replacements.append((re.compile(pat, re.IGNORECASE), str(repl)))
    synonyms: dict[str, list[str]] = {}
    for k, vals in (data.get("synonyms") or {}).items():
        synonyms[str(k).lower()] = [str(v).lower() for v in (vals or [])]
    return replacements, synonyms


def normalize_query_text(text: str) -> str:
    """Normalize query using synonyms.yaml replacements, lowercase, and cleanup."""
    replacements, _ = load_synonyms_config()
    q = text.strip().lower()
    for pat, repl in replacements:
        q = pat.sub(repl, q)
    q = re.sub(r"\s+", " ", q).strip()
    return q


def tokenize(text: str, expand_synonyms: bool = False) -> list[str]:
    """Tokenize text into informative terms, optionally expanding via synonyms.yaml."""
    q = normalize_query_text(text) if expand_synonyms else text.lower()
    tokens = [t for t in re.findall(r"[a-z0-9]+", q) if t not in _STOPWORDS]
    if not expand_synonyms:
        return tokens

    _, synonyms = load_synonyms_config()
    extra: list[str] = []
    for key, vals in synonyms.items():
        if re.search(rf"\b{re.escape(key)}\b", q):
            for v in vals:
                extra.extend(t for t in re.findall(r"[a-z0-9]+", v) if t not in _STOPWORDS)
        else:
            for v in vals:
                if re.search(rf"\b{re.escape(v)}\b", q):
                    extra.extend(t for t in re.findall(r"[a-z0-9]+", key) if t not in _STOPWORDS)
                    break
    return tokens + extra


class BM25Index:
    """BM25Okapi scorer over indexed documents and metadata."""

    def __init__(self, docs: list[dict[str, Any]], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.k1 = k1
        self.b = b
        self.doc_freqs: list[Counter[str]] = []
        self.idf: dict[str, float] = {}
        self.doc_lens: list[int] = []
        self.avgdl: float = 0.0
        self._build()

    def _build(self) -> None:
        df: Counter[str] = Counter()
        total_len = 0
        for d in self.docs:
            tokens = tokenize(d["text"], expand_synonyms=False)
            freq = Counter(tokens)
            self.doc_freqs.append(freq)
            dl = len(tokens)
            self.doc_lens.append(dl)
            total_len += dl
            for term in freq:
                df[term] += 1

        n_docs = len(self.docs)
        self.avgdl = (total_len / n_docs) if n_docs else 0.0
        for term, freq in df.items():
            self.idf[term] = math.log(1.0 + (n_docs - freq + 0.5) / (freq + 0.5))

    def search(self, query: str, top_k: int = 10) -> list[tuple[dict[str, Any], float]]:
        q_tokens = tokenize(query, expand_synonyms=True)
        if not q_tokens or not self.docs:
            return []

        scores: list[tuple[int, float]] = []
        for idx, freq in enumerate(self.doc_freqs):
            dl = self.doc_lens[idx]
            score = 0.0
            for term in q_tokens:
                if term not in freq:
                    continue
                tf = freq[term]
                idf = self.idf.get(term, 0.0)
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / self.avgdl)) if self.avgdl else 1.0
                score += idf * (tf * (self.k1 + 1.0)) / denom
            if score > 0.0:
                scores.append((idx, score))

        scores.sort(key=lambda x: x[1], reverse=True)
        return [(self.docs[idx], sc) for idx, sc in scores[:top_k]]
