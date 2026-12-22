import re
import logging
from typing import Any
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

# Intent definitions
INTENT_CLASSES = [
    "greeting",
    "product_info",
    "recommendation",
    "how_to_join",
    "pricing_or_free",
    "objection",
    "contact_team",
    "career_advice",
    "start_assessment",
    "resume_check",
    "out_of_scope",
    "abusive"
]

GREETING_PATTERNS = [
    r"^(hi|hello|hey|namaste|good\s*(morning|afternoon|evening)|yo|hola|greetings)\b",
    r"^(start|menu|help|options)$"
]

OUT_OF_SCOPE_PATTERNS = [
    r"\b(weather|temperature|rain|climate|forecast)\b",
    r"\b(president|prime\s*minister|election|politics|government)\b",
    r"\b(recipe|cook|food|bake|ingredients)\b",
    r"\b(write\s*(a\s*)?(python|javascript|c\+\+|java)?\s*(code|script|game))\b",
    r"\b(capital\s*of|distance\s*to|population\s*of|who\s*won\s*the\s*world\s*cup)\b"
]

ABUSIVE_PATTERNS = [
    r"\b(fuck|shit|bitch|bastard|asshole|idiot|stupid|scam|fraud)\b"
]

START_ASSESSMENT_PATTERNS = [
    r"\b(readiness\s*quiz|start\s*(the\s*)?(quiz|assessment|test)|placement\s*quiz|check\s*my\s*score|readiness\s*test)\b",
    r"\b(aptitude\s*quiz|take\s*assessment|placement\s*assessment)\b"
]

RESUME_CHECK_PATTERNS = [
    r"\b(resume\s*check|check\s*my\s*resume|review\s*my\s*resume|analyze\s*my\s*resume|resume\s*quick\s*check|ats\s*check)\b"
]

RECOMMENDATION_PATTERNS = [
    r"\b(which\s*(feature|show|one)\s*(is|should\s*i)\s*(right|choose|use|start)\s*(for\s*me)?)\b",
    r"\b(where\s*should\s*i\s*start|recommend\s*me|guide\s*me|what\s*should\s*i\s*(do|choose|watch))\b",
]

HOW_TO_JOIN_PATTERNS = [
    r"\bhow\s*(?:do\s*i\s*|can\s*i\s*|to\s*)?(?:join|register|signup|sign\s*up|enroll|apply)\b",
    r"\b(create\s*(an?\s*)?account|candidate\s*login|student\s*registration|college\s*onboarding)\b",
]

PRICING_PATTERNS = [
    r"\b(is\s+([a-zA-Z\s]+\s+)?free|free\s+to\s+use|free\s+for|free\s+of\s+cost|\bfree\b|pricing|fees?|charges?|how\s*much\s*(does\s*it\s*)?cost|subscription|payment)\b",
]

OBJECTION_PATTERNS = [
    r"\b(already\s*(use|have)\s*linkedin|why\s*not\s*linkedin|difference\s*from\s*linkedin)\b",
    r"\b(why\s*should\s*college\s*use|is\s*this\s*worth\s*it|why\s*not\s*naukri|why\s*not\s*google\s*meet)\b",
]

CONTACT_TEAM_PATTERNS = [
    r"\b(contact\s*(the\s*)?(cjn\s*)?(team|support|admin)|talk\s*to\s*(a\s*|the\s*)?(human|cjn\s*team|team)|customer\s*care|ask\s*the\s*team|submit\s*question)\b",
]

CAREER_ADVICE_PATTERNS = [
    r"\b(how\s*to\s*(write|prepare|improve|format)\s*(a\s*)?(resume|cv|interview))\b",
    r"\b(star\s*method|behavioral\s*interview|ats\s*tips|interview\s*anxiety|group\s*discussion\s*tips|placement\s*roadmap)\b",
    r"\b(quantify\s*resume|introduce\s*myself|greatest\s*weakness)\b",
]

PRODUCT_INFO_PATTERNS = [
    r"\b(cjn|continuous\s*job\s*network|jnn|job\s*news|talent\s*parade|shark\s*tank|offer\s*room|salary\s*ladder|infomercial|tpo|project\s*showcase|alumni|ai\s*interview)\b",
]

class IntentRouter:
    """
    Classifies user intentions, tracks 6-turn sliding conversation memory,
    and extracts cumulative user profile metadata.
    """

    def __init__(self, max_history_turns: int = 6):
        self.max_history_turns = max_history_turns
        # session_id -> deque of dict(role=..., content=...)
        self.session_memory: dict[str, deque[dict[str, str]]] = defaultdict(lambda: deque(maxlen=self.max_history_turns))
        # session_id -> dict(role=..., year=..., branch=..., goal=...)
        self.session_profiles: dict[str, dict[str, Any]] = defaultdict(dict)

    def add_turn(self, session_id: str, role: str, content: str, *, topic: str | None = None):
        turn = {"role": role, "content": content}
        if topic:
            turn["topic"] = topic
        self.session_memory[session_id].append(turn)
        if role == "user":
            self._extract_profile(session_id, content)

    def get_session_memory(self, session_id: str) -> list[dict[str, str]]:
        return list(self.session_memory[session_id])

    def get_history(self, session_id: str) -> list[dict[str, str]]:
        return list(self.session_memory[session_id])

    def get_profile(self, session_id: str) -> dict[str, Any]:
        return dict(self.session_profiles[session_id])

    def _extract_profile(self, session_id: str, text: str):
        low = text.lower()
        prof = self.session_profiles[session_id]

        # Role
        if re.search(r"\b(tpo|placement\s*officer|principal|dean|director|trustee|hod|college|faculty)\b", low):
            prof["role"] = "college"
        elif re.search(r"\b(employer|recruiter|hr\b|hiring\s*manager|company)\b", low):
            prof["role"] = "employer"
        elif re.search(r"\b(fresher|graduate|passed\s*out|job\s*seeker)\b", low):
            prof["role"] = "fresher"
        elif re.search(r"\b(student|engineering|btech)\b", low):
            if "role" not in prof:
                prof["role"] = "student"

        # Year
        if re.search(r"\b(1st\s*year|first\s*year|fe)\b", low):
            prof["year"] = "1st year"
        elif re.search(r"\b(2nd\s*year|second\s*year|se)\b", low):
            prof["year"] = "2nd year"
        elif re.search(r"\b(3rd\s*year|third\s*year|te)\b", low):
            prof["year"] = "3rd year"
        elif re.search(r"\b(4th\s*year|final\s*year|last\s*year|be)\b", low):
            prof["year"] = "final year"

        # Branch
        if re.search(r"\b(computer\s*science|cs|it|software|ai|ml|data\s*science)\b", low):
            prof["branch"] = "Computer Science / IT"
        elif re.search(r"\b(mechanical|mech)\b", low):
            prof["branch"] = "Mechanical Engineering"
        elif re.search(r"\b(electrical|electronics|entc|ece)\b", low):
            prof["branch"] = "Electronics & Electrical"
        elif re.search(r"\b(civil)\b", low):
            prof["branch"] = "Civil Engineering"

        # Goal
        if re.search(r"\b(jobs?|placements?|hiring|careers?|interviews?)\b", low):
            prof["goal"] = "placement"
        elif re.search(r"\b(internships?|training)\b", low):
            prof["goal"] = "internship"

    def classify_intent(self, text: str) -> str:
        """
        Classifies incoming query into one of 12 structured intent classes using
        rule-first pattern hierarchy.
        """
        clean = text.strip().lower()

        # 1. Abusive language check
        for pat in ABUSIVE_PATTERNS:
            if re.search(pat, clean):
                return "abusive"

        # 2. Out of scope check
        for pat in OUT_OF_SCOPE_PATTERNS:
            if re.search(pat, clean):
                return "out_of_scope"

        # 3. Assessment trigger
        for pat in START_ASSESSMENT_PATTERNS:
            if re.search(pat, clean):
                return "start_assessment"

        # 4. Resume check trigger
        for pat in RESUME_CHECK_PATTERNS:
            if re.search(pat, clean):
                return "resume_check"

        # 5. Recommendation / Guided planning
        for pat in RECOMMENDATION_PATTERNS:
            if re.search(pat, clean):
                return "recommendation"

        # 6. Pricing or free
        for pat in PRICING_PATTERNS:
            if re.search(pat, clean):
                return "pricing_or_free"

        # 7. How to join / signup
        for pat in HOW_TO_JOIN_PATTERNS:
            if re.search(pat, clean):
                return "how_to_join"

        # 8. Contact human / Ask team
        for pat in CONTACT_TEAM_PATTERNS:
            if re.search(pat, clean):
                return "contact_team"

        # 9. Objection handlers
        for pat in OBJECTION_PATTERNS:
            if re.search(pat, clean):
                return "objection"

        # 10. Greetings
        for pat in GREETING_PATTERNS:
            if re.search(pat, clean):
                return "greeting"

        # 11. Career advice
        for pat in CAREER_ADVICE_PATTERNS:
            if re.search(pat, clean):
                return "career_advice"

        # 12. Product info
        for pat in PRODUCT_INFO_PATTERNS:
            if re.search(pat, clean):
                return "product_info"

        return "product_info"

    def rewrite_query(self, query: str, session_id: str) -> str:
        """
        Incorporates recent context if query is short, anaphoric, or ambiguous.
        Never rewrites standalone definitions, tech queries, or direct questions.
        """
        clean_q = query.strip()
        words = clean_q.split()
        if len(words) >= 6:
            return query

        history = self.get_session_memory(session_id)
        if not history:
            return query

        low_q = clean_q.lower()
        # Never rewrite standalone questions, definitions, or general queries
        if any(low_q.startswith(p) for p in ["what is ", "what are ", "who is ", "who are ", "how does ", "why is ", "explain ", "define ", "tell me about "]):
            return query

        # Only rewrite if true anaphoric pronouns or follow-up markers exist
        anaphoric = any(re.search(rf"\b{re.escape(w)}\b", low_q) for w in ["it", "they", "this", "that", "them", "these"])
        follow_up = any(p in low_q for p in ["how much", "is it free", "tell me more", "how so", "why so", "points"])

        if anaphoric or follow_up:
            for turn in reversed(history):
                last_content = turn.get("content", "")
                topic = re.search(
                    r"\b(talent parade|salary ladder|offer room|video resume|project showcase|"
                    r"college infomercial|ai interview|group discussion|aptitude test)\b",
                    last_content, re.I,
                )
                if topic:
                    return f"CJN {topic.group()}: {query}"
                if "cjn" in last_content.lower() or "show" in last_content.lower() or "interview" in last_content.lower():
                    return f"CJN (Continuous Job Network): {query}"

        return query

# Global singleton
intent_router = IntentRouter()
