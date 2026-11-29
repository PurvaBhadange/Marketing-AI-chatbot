import logging
import hashlib
import yaml
from pathlib import Path
from typing import Any
import numpy as np
from backend.app.rag.embeddings import embedding_service
from backend.app.core.normalizer import normalize_text

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
CARDS_DIR = REPO_ROOT / "knowledge" / "answer_cards"
CACHE_PATH = CARDS_DIR / ".cache_embeddings.npz"

class AnswerCardMatcher:
    """
    Tier 1 Answer Engine:
    Matches user questions against structured answer cards with 5+ phrasing variants
    (including short, misspelled, and Hinglish queries). Returns instant, verified answers.
    """

    def __init__(self, cards_dir: Path = CARDS_DIR, threshold: float = 0.70):
        self.cards_dir = cards_dir
        self.threshold = threshold
        self.cards: list[dict[str, Any]] = []
        self.question_entries: list[dict[str, Any]] = []
        self.question_embeddings: np.ndarray | None = None
        self._load_and_index_cards()

    def _load_and_index_cards(self):
        self.cards = []
        self.question_entries = []

        if not self.cards_dir.exists():
            logger.warning("Answer cards directory not found at %s", self.cards_dir)
            return

        yaml_files = list(self.cards_dir.glob("*.yaml")) + list(self.cards_dir.glob("*.yml"))
        all_questions = []

        for fpath in yaml_files:
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    card = yaml.safe_load(f)
                    if not card or "id" not in card:
                        continue
                    self.cards.append(card)
                    questions = card.get("questions", [])
                    # Also include title as a question entry
                    if card.get("title") and card["title"] not in questions:
                        questions.append(card["title"])
                    for q in questions:
                        all_questions.append(q)
                        self.question_entries.append({
                            "question": q.lower().strip(),
                            "card": card
                        })
            except Exception as e:
                logger.error("Failed to load answer card %s: %s", fpath, e)

        if all_questions:
            try:
                # Cache lookup by MD5 hash of questions
                q_hash = hashlib.md5("||".join(all_questions).encode("utf-8")).hexdigest()
                cached_valid = False
                if CACHE_PATH.exists():
                    try:
                        data = np.load(str(CACHE_PATH), allow_pickle=True)
                        if str(data.get("hash", "")) == q_hash:
                            self.question_embeddings = data["embeddings"]
                            cached_valid = True
                            logger.info("Loaded cached embeddings for %d questions across %d cards.", len(all_questions), len(self.cards))
                    except Exception as ce:
                        logger.warning("Failed to load cached embeddings: %s", ce)

                if not cached_valid:
                    raw_embeddings = embedding_service.embed_texts(all_questions)
                    self.question_embeddings = np.array(raw_embeddings, dtype=np.float32)
                    norms = np.linalg.norm(self.question_embeddings, axis=1, keepdims=True)
                    norms[norms == 0] = 1e-9
                    self.question_embeddings = self.question_embeddings / norms
                    try:
                        np.savez_compressed(str(CACHE_PATH), embeddings=self.question_embeddings, hash=q_hash)
                    except Exception as se:
                        logger.warning("Failed to save embeddings cache: %s", se)
                    logger.info("Indexed %d questions across %d answer cards.", len(all_questions), len(self.cards))
            except Exception as e:
                logger.error("Failed to precompute card embeddings: %s", e)
                self.question_embeddings = None

    def match(self, query: str, user_profile: dict[str, Any] | None = None) -> dict[str, Any] | None:
        """
        Match query against cards.
        Returns dict with card details if best score >= threshold; otherwise None.
        """
        if not self.question_entries or self.question_embeddings is None:
            return None

        clean_q = query.lower().strip()
        if not clean_q:
            return None

        # 1. Exact string matching (instant 1.0 confidence)
        for entry in self.question_entries:
            target_q = entry["question"]
            if clean_q == target_q or clean_q == target_q.rstrip("?").strip():
                card = entry["card"]
                return self._build_card_response(card, 1.0, user_profile)

        # 2. Vector cosine similarity matching
        try:
            q_emb = np.array(embedding_service.embed_query(clean_q), dtype=np.float32)
            q_norm = np.linalg.norm(q_emb)
            if q_norm > 0:
                q_emb = q_emb / q_norm
            similarities = np.dot(self.question_embeddings, q_emb)
        except Exception as e:
            logger.error("Error computing query embedding for card matching: %s", e)
            return None

        # 3. Keyword / title boosting
        boosted_scores = []
        for idx, (sim, entry) in enumerate(zip(similarities, self.question_entries)):
            score = float(sim)
            card = entry["card"]
            q_text = entry["question"]
            card_title = card.get("title", "").lower()

            # Boost if query shares distinct multi-word phrase with card question or title
            if len(clean_q) >= 4:
                if clean_q in q_text or q_text in clean_q:
                    score += 0.20
                elif clean_q in card_title or card_title in clean_q:
                    score += 0.20

            # Boost for explicit key product identifiers
            if "talent idol" in clean_q and "talent idol" in q_text:
                score += 0.25
            elif "career tank" in clean_q and "career tank" in q_text:
                score += 0.25
            elif "green point" in clean_q and "green point" in q_text:
                score += 0.25
            elif "blue point" in clean_q and "blue point" in q_text:
                score += 0.25
            elif "thankq" in clean_q and "thankq" in q_text:
                score += 0.25
            elif "water point" in clean_q and "water point" in q_text:
                score += 0.25
            elif "purple point" in clean_q and "purple point" in q_text:
                score += 0.25
            elif "brown point" in clean_q and "brown point" in q_text:
                score += 0.25
            elif "resume lab" in clean_q and "resume lab" in q_text:
                score += 0.25
            elif "star method" in clean_q and "star" in q_text:
                score += 0.25
            elif "ats" in clean_q and "ats" in q_text:
                score += 0.25
            elif "mobile app" in clean_q and "mobile app" in q_text:
                score += 0.25

            boosted_scores.append((min(1.0, score), card))

        best_score, best_card = max(boosted_scores, key=lambda x: x[0])

        if best_score >= self.threshold:
            return self._build_card_response(best_card, best_score, user_profile)

        return None

    def match_top_k(self, query: str, k: int = 3) -> list[tuple[dict[str, Any], float]]:
        """
        Return top-k distinct matching cards with their confidence scores.
        """
        if not self.question_entries or self.question_embeddings is None:
            return []

        clean_q = query.lower().strip()
        if not clean_q:
            return []

        exact_cards: list[tuple[dict[str, Any], float]] = []
        for entry in self.question_entries:
            target_q = entry["question"]
            if clean_q == target_q or clean_q == target_q.rstrip("?").strip():
                exact_cards.append((entry["card"], 1.0))

        try:
            q_emb = np.array(embedding_service.embed_query(clean_q), dtype=np.float32)
            q_norm = np.linalg.norm(q_emb)
            if q_norm > 0:
                q_emb = q_emb / q_norm
            similarities = np.dot(self.question_embeddings, q_emb)
        except Exception as e:
            logger.error("Error computing query embedding: %s", e)
            return []

        card_max_scores: dict[str, tuple[dict[str, Any], float]] = {}
        for sim, entry in zip(similarities, self.question_entries):
            score = float(sim)
            card = entry["card"]
            cid = card.get("id", "")
            q_text = entry["question"]
            card_title = card.get("title", "").lower()

            if len(clean_q) >= 4:
                if clean_q in q_text or q_text in clean_q:
                    score += 0.20
                elif clean_q in card_title or card_title in clean_q:
                    score += 0.20

            for kw in [
                "talent idol", "career tank", "green point", "blue point", "thankq",
                "water point", "purple point", "brown point", "resume lab", "star method",
                "ats", "mobile app", "smart student app", "smart teacher app", "smart corporate app",
                "scan to apply", "video resume", "ecosystem", "just in time"
            ]:
                if kw in clean_q and (kw in q_text or kw in card_title):
                    score += 0.25

            score = min(1.0, score)
            if cid not in card_max_scores or score > card_max_scores[cid][1]:
                card_max_scores[cid] = (card, score)

        sorted_cards = sorted(card_max_scores.values(), key=lambda x: x[1], reverse=True)
        return sorted_cards[:k]

    def _build_card_response(self, card: dict[str, Any], confidence: float, user_profile: dict[str, Any] | None) -> dict[str, Any]:
        answer_text = normalize_text(card.get("answer", ""))
        bridge_text = normalize_text(card.get("bridge", ""))

        # Optional first-sentence profile tailoring if role is known
        if user_profile and user_profile.get("role"):
            role = user_profile["role"].lower()
            if "student" in role and card.get("product") == "Smart Cookie":
                if not answer_text.startswith("As a student,"):
                    pass

        return {
            "matched": True,
            "tier": "tier_1_card",
            "card_id": card.get("id"),
            "title": card.get("title"),
            "product": card.get("product", "both"),
            "answer": answer_text,
            "confidence": round(confidence, 3),
            "sources": [card.get("source_url", "https://cjnnow.com/")],
            "cta_id": card.get("cta_id", "job_skills"),
            "bridge": bridge_text,
            "follow_up_chips": card.get("follow_up_chips", []),
            "status": card.get("status", "LIVE_SITE"),
            "reason": "answer_card_matched"
        }

# Global singleton instance
card_matcher = AnswerCardMatcher()
