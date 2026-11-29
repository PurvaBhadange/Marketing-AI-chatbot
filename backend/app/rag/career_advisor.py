import logging
from pathlib import Path
from typing import Any
import re
from backend.app.core.normalizer import normalize_text
from backend.app.rag.chunker import parse_frontmatter_markdown

logger = logging.getLogger(__name__)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
TIPS_DIR = REPO_ROOT / "knowledge" / "career_tips"

class CareerAdvisor:
    """
    Tier 3 Answer Engine:
    Provides verified general career tips (STAR framework, ATS formatting, metrics, intro)
    without unvalidated product claims in the advice body, and bridges to validated features.
    """

    def __init__(self, tips_dir: Path = TIPS_DIR):
        self.tips_dir = tips_dir
        self.tips: list[dict[str, Any]] = []
        self._load_tips()

    def _load_tips(self):
        self.tips = []
        if not self.tips_dir.exists():
            return

        for fpath in self.tips_dir.glob("*.md"):
            try:
                content = fpath.read_text(encoding="utf-8")
                meta, body = parse_frontmatter_markdown(content)
                self.tips.append({
                    "topic": meta.get("topic", fpath.stem),
                    "title": meta.get("title", fpath.stem.replace("_", " ").title()),
                    "body": body,
                    "file": fpath.name
                })
            except Exception as e:
                logger.error("Failed to load career tip %s: %s", fpath, e)

    def advise(self, query: str) -> dict[str, Any] | None:
        clean_q = query.lower()

        # Specific product inquiries must not be intercepted by general career advice (A1, A5)
        product_triggers = [
            "resume lab", "smart cookie", "cjn", "continuous job network",
            "talent idol", "career tank", "new millionaire", "talent parade",
            "green point", "blue point", "brown point", "purple point", "water point",
            "thankq", "student app", "teacher app", "corporate app", "protsahan bharti"
        ]
        if any(pt in clean_q for pt in product_triggers):
            return None

        # Interview advice
        if any(k in clean_q for k in ["interview", "star method", "behavioral", "introduce myself", "weakness", "anxiety", "nervous"]):
            for tip in self.tips:
                if "interview" in tip["topic"]:
                    ans = (
                        "For interview preparation, hiring panels evaluate structured storytelling and calm articulation. "
                        "Use the STAR framework: Situation (set the context), Task (define your challenge), Action (explain what you specifically did), and Result (share the measurable outcome). "
                        "Prepare 2 to 3 adaptable stories from your academic projects or student activities. "
                        "Next, explore mock interview practice to structure your responses with confidence."
                    )
                    return {
                        "matched": True,
                        "tier": "tier_3_career_advice",
                        "title": "Behavioral Interview Preparation",
                        "answer": normalize_text(ans),
                        "confidence": 0.85,
                        "sources": ["https://cjnnow.com/"],
                        "cta_id": "job_interview",
                        "bridge": "Structured interview practice helps you organize your thoughts and build confidence for recruitment conversations.",
                        "follow_up_chips": ["Practice AI mock interview", "60-second intro tips", "What is Resume Lab?"]
                    }

        # Resume advice
        if any(k in clean_q for k in ["resume", "cv", "ats", "quantify", "action verbs", "one page"]):
            for tip in self.tips:
                if "resume" in tip["topic"]:
                    ans = (
                        "A student or fresher resume should be concise, professional, and strictly one page. "
                        "Use a clean single-column format with standard headings (Education, Projects, Technical Skills). "
                        "Begin bullet points with strong action verbs (Engineered, Implemented, Designed) and quantify outcomes with numbers or scale where possible. "
                        "Next, review your current draft using structured resume guidelines on the candidate portal."
                    )
                    return {
                        "matched": True,
                        "tier": "tier_3_career_advice",
                        "title": "Fresher Resume Guidelines",
                        "answer": normalize_text(ans),
                        "confidence": 0.85,
                        "sources": ["https://cjnnow.com/candidate-login"],
                        "cta_id": "job_resume",
                        "bridge": "A clear, well-structured resume ensures your accomplishments are easy for hiring recruiters to review.",
                        "follow_up_chips": ["Resume Quick Check", "ATS optimization tips", "Explore Resume Lab"]
                    }

        # Extracurricular & achievement advice
        if any(k in clean_q for k in ["achievement", "extracurricular", "portfolio", "showcase", "activities"]):
            ans = (
                "When documenting achievements, focus on verified milestones and consistent effort. "
                "Highlight team leadership in college clubs, hackathon participation, academic distinctions, and sports. "
                "Describe the specific impact you created and keep certificates or digital badges organized for recruiter review. "
                "Next, check your achievement records to ensure milestones are ready for verification."
            )
            return {
                "matched": True,
                "tier": "tier_3_career_advice",
                "title": "Describing Student Achievements",
                "answer": normalize_text(ans),
                "confidence": 0.85,
                "sources": ["https://www.smartcookie.in"],
                "cta_id": "smart_cookie_rewards",
                "bridge": "Recognizing everyday achievements supports student engagement and builds a verifiable portfolio.",
                "follow_up_chips": ["What are Green Points?", "How does Smart Cookie record achievements?", "Explore Soft Rewards"]
            }

        return None

# Global singleton
career_advisor = CareerAdvisor()
