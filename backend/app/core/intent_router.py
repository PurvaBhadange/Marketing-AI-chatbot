import re
import logging
from typing import Any
from collections import defaultdict, deque

logger = logging.getLogger(__name__)

# Intent definitions
INTENT_CLASSES = [
    "greeting",
    "small_talk",
    "role_identification",
    "cjn_comparison",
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
    "ambiguous",
    "abusive",
]

# Pure conversational / speech-act patterns
GREETING_ONLY_RE = re.compile(
    r"^(?:hi+|hello+|hey+|heyy+|namaste|namaskar|hola|yo|howdy|greetings|"
    r"good\s*(?:morning|afternoon|evening|day)|sup|wassup|what'?s\s*up)"
    r"(?:\s+(?:there|bot|assistant|cjn|friend|bro|dude|sir|ma'?am|team))?[!.,?~\s]*$",
    re.IGNORECASE,
)

WELLBEING_RE = re.compile(
    r"^(?:(?:hi+|hello+|hey+)\s*[,!.\s]*)?"
    r"(?:how\s+(?:are|r)\s+(?:you|u)(?:\s+doing|\s+today)?|"
    r"how'?s\s+it\s+going|how\s+do\s+you\s+do|"
    r"kaise\s+ho|kya\s+haal(?:\s+hai)?|all\s+good|you\s+good\??)[!.,?\s]*$",
    re.IGNORECASE,
)

THANKS_RE = re.compile(
    r"^(?:thanks?(?:\s+(?:a\s+lot|so\s+much|you))?|thank\s+you(?:\s+(?:so\s+much|very\s+much))?|"
    r"ty|thx|tysm|appreciated|much\s+appreciated|dhanyawad|shukriya)[!.,?\s]*$",
    re.IGNORECASE,
)

COMPLIMENT_RE = re.compile(
    r"^(?:(?:that'?s|this\s+is|you'?re|it'?s)\s+)?(?:(?:very|so|really|super|quite)\s+)?"
    r"(?:awesome|great|cool|nice|helpful|amazing|good\s+job|well\s+done|smart|brilliant|love\s+(?:this|it))(?:\s+(?:thanks?|thank\s+you))?[!.,?\s]*$",
    re.IGNORECASE,
)

FAREWELL_RE = re.compile(
    r"^(?:bye+|good\s*bye|see\s+you(?:\s+soon|\s+later)?|take\s+care|good\s*night|cya|ttyl)[!.,?\s]*$",
    re.IGNORECASE,
)

ACK_RE = re.compile(
    r"^(?:ok(?:ay)?|got\s+it|alright|sure|fine|sounds\s+good|cool|nice|hmm+|uh+h|aha|noted)[!.,?\s]*$",
    re.IGNORECASE,
)

# Leading greeting prefix that may precede a substantive query
LEADING_GREETING_RE = re.compile(
    r"^(?:(?:hi+|hello+|hey+|heyy+|namaste|good\s*(?:morning|afternoon|evening)|hola)"
    r"(?:\s+(?:there|bot|assistant|cjn))?\s*[,!.\-:]*\s*)+",
    re.IGNORECASE,
)

GREETING_PATTERNS = [
    r"^(hi+|hello+|hey+|namaste|good\s*(morning|afternoon|evening)|yo|hola|greetings)\b",
    r"^(start|menu|help|options)$",
]

OUT_OF_SCOPE_PATTERNS = [
    r"\b(weather|temperature|rain|climate|forecast|humidity|sunny|cloudy)\b",
    r"\b(president|prime\s*minister|election|politics|government|parliament|senate)\b",
    r"\b(recipe|cook|cooking|food|bake|ingredients|biryani|pizza|pasta|coffee|tea)\b",
    r"\b(write\s*(a\s*)?(python|javascript|c\+\+|java|html|css)?\s*(code|script|game|program|bot)|fibonacci|palindrome|sort\s*array)\b",
    r"\b(capital\s*of|distance\s*to|population\s*of|who\s*won\s*the\s*(world\s*cup|match|ipl)|cricket\s*score|football\s*match)\b",
    r"\b(movie|song|lyrics|netflix|celebrity|actor|actress|horoscope|astrology|joke|tell\s*me\s*a\s*joke)\b",
    r"\b(bitcoin|crypto|stock\s*price|share\s*market|forex)\b",
    r"\b(medicine|symptom|fever|headache|doctor|diagnosis|legal\s*advice|divorce)\b",
]

ABUSIVE_PATTERNS = [
    r"\b(fuck|shit|bitch|bastard|asshole|idiot|stupid|scam|fraud)\b",
]

START_ASSESSMENT_PATTERNS = [
    r"\b(readiness\s*quiz|start\s*(the\s*)?(quiz|assessment|test)|placement\s*quiz|check\s*my\s*score|readiness\s*test)\b",
    r"\b(aptitude\s*quiz|take\s*assessment|placement\s*assessment)\b",
]

RESUME_CHECK_PATTERNS = [
    r"\b(resume\s*check|check\s*my\s*resume|review\s*my\s*resume|analyze\s*my\s*resume|resume\s*quick\s*check|ats\s*check)\b",
]

ROLE_IDENTIFICATION_PATTERNS = [
    r"\bwhich\s+role\s+(?:suits|fits|is\s+(?:right|best|good)\s+for)\s+me\b",
    r"\bshould\s+i\s+(?:register|join|sign\s*up|login|log\s*in)\s+as\b",
    r"\b(?:student|candidate|mentor|employer|recruiter|college|tpo)\s*(?:,|/|or|vs)\s*(?:student|candidate|mentor|employer|recruiter|college|tpo)\b",
    r"\b(?:what|which)\s+(?:role|account|portal)\s+(?:should\s+i|do\s+i)\s+(?:choose|pick|select|use|register)\b",
    r"\bam\s+i\s+(?:a\s+)?(?:candidate|student|mentor|employer)\b",
]

COMPARISON_PATTERNS = [
    r"\b(coursera|udemy|edx|upgrad|naukri|linkedin|indeed|internshala|glassdoor|monster|shine|youtube|google\s*meet|zoom)\b",
    r"\b(different\s+from|better\s+than|compare[ds]?\s+(?:to|with)|vs\.?|versus|why\s+(?:should\s+.*?|use|choose|join)\s*cjn|what\s+makes\s+cjn\s+different|already\s+(?:use|have)\s*(?:linkedin|naukri))\b",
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
    r"\b(how\s*(?:to|should\s+i)\s*(?:write|prepare|improve|format|crack|build|describe|highlight)\s*(?:a\s+|an\s+|my\s+)?(?:\w+\s+){0,3}(resume|cv|interview|portfolio|career|achievements?|extracurriculars?))\b",
    r"\b(star\s*method|\bstar\b|behavioral\s+questions?|behavioral\s*interviews?|ats\s*tips|interview\s*anxiety|group\s*discussion\s*tips|placement\s*roadmap|career\s*roadmap)\b",
    r"\b(quantify\s*resume|introduce\s*myself|greatest\s*weakness|no\s*(?:prior\s*)?(?:internship|experience)|tier[\s-]?3|no\s*(?:reply|callbacks?)|not\s*getting\s*shortlisted|student\s*achievements?|extracurriculars?)\b",
]

PRODUCT_INFO_PATTERNS = [
    r"\b(cjn|continuous\s*job\s*network|jnn|job\s*news|talent\s*parade|shark\s*tank|offer\s*room|salary\s*ladder|infomercial|tpo|project\s*showcase|alumni|ai\s*interview|resume\s*lab|browse\s*jobs|my\s*drives|my\s*shows|qr\s*code|video\s*resume|aptitude)\b",
]

DOMAIN_SIGNAL_RE = re.compile(
    r"\b(cjn|continuous\s*job\s*network|jnn|jobs?|interns?|internships?|careers?|placements?|placement\s*cell|"
    r"resumes?|cv|interviews?|behavioral|star|aptitude|coding|skills?|mentors?|mentoring|alumni|colleges?|campus|tpos?|"
    r"employers?|recruiters?|recruiting|compan(?:y|ies)|hiring|hire|vacanc(?:y|ies)|salary|offers?|students?|candidates?|freshers?|graduates?|"
    r"training|demo|advertiser|sponsor|features?|working|broken|error|issue|stuck|problem|bug|crash|otp|upload|failed|register|signup|sign\s*up|login|account|portal|role|free|coursera|naukri|linkedin|indeed|internshala|google\s*meet)\b",
    re.IGNORECASE,
)


def expand_student_shorthand(text: str) -> str:
    """Normalize informal student abbreviations without changing meaning."""
    out = text
    replacements = [
        (r"\bcgn\b", "cjn"),
        (r"\bty\b", "third year"),
        (r"\bsy\b", "second year"),
        (r"\bfy\b", "first year"),
        (r"\bclg\b", "college"),
        (r"\bplz\b|\bpls\b", "please"),
        (r"\bu\b", "you"),
        (r"\br\b", "are"),
        (r"\bhw\b", "how"),
        (r"\bwat\b|\bwht\b", "what"),
        (r"\babt\b", "about"),
        (r"\bdiff\b", "different"),
        (r"\bexp\b", "experience"),
        (r"\bcomp\b", "company"),
    ]
    for pat, rep in replacements:
        out = re.sub(pat, rep, out, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", out).strip()


class IntentRouter:
    """
    Classifies user intentions (including multi-intent & small talk), tracks 6-turn
    sliding conversation memory, and extracts cumulative user profile metadata.
    """

    def __init__(self, max_history_turns: int = 6):
        self.max_history_turns = max_history_turns
        self.session_memory: dict[str, deque[dict[str, str]]] = defaultdict(lambda: deque(maxlen=self.max_history_turns))
        self.session_profiles: dict[str, dict[str, Any]] = defaultdict(dict)
        self.session_topics: dict[str, str] = {}

    def add_turn(self, session_id: str, role: str, content: str, *, topic: str | None = None):
        turn = {"role": role, "content": content}
        if topic:
            turn["topic"] = topic
        self.session_memory[session_id].append(turn)
        if role == "user":
            self._extract_profile(session_id, content)

    def set_last_topic(self, session_id: str, topic: str):
        if session_id and topic:
            self.session_topics[session_id] = topic

    def get_last_topic(self, session_id: str) -> str:
        return self.session_topics.get(session_id, "")

    def get_session_memory(self, session_id: str) -> list[dict[str, str]]:
        return list(self.session_memory[session_id])

    def get_history(self, session_id: str) -> list[dict[str, str]]:
        return list(self.session_memory[session_id])

    def get_profile(self, session_id: str) -> dict[str, Any]:
        return dict(self.session_profiles[session_id])

    def _extract_profile(self, session_id: str, text: str):
        low = expand_student_shorthand(text).lower()
        prof = self.session_profiles[session_id]

        is_hiring = bool(re.search(r"\b(we\s+are\s+hiring|want\s+to\s+hire|post\s+(?:a\s+)?(?:job|internship|vacancy)|our\s+vacancies|i\s+am\s+(?:an?\s+)?(?:employer|recruiter|hr\b)|as\s+an?\s+(?:employer|recruiter))\b", low))
        is_college = bool(re.search(r"\b(i\s+am\s+(?:a\s+)?(?:tpo|placement\s+officer|faculty|hod|dean|principal)|as\s+a\s+tpo|our\s+college|our\s+campus|tier[\s-]?3\s+college)\b", low))
        is_student = bool(re.search(r"\b(i\s+am\s+(?:a\s+)?(?:student|fresher|candidate|job\s*seeker)|b\.?tech|b\.?e\.?|bca|mca|mba|bsc|msc|third[\s-]*year|second[\s-]*year|first[\s-]*year|final[\s-]*year)\b", low))

        # Explicit current-turn role always overrides previous conversation role
        if is_hiring and not is_student:
            prof["role"] = "employer"
        elif is_college and not is_student:
            prof["role"] = "college_tpo"
        elif is_student:
            prof["role"] = "student"

        yr = re.search(r"\b(first|1st|second|2nd|third|3rd|fourth|4th|final)[\s-]*year\b", low)
        if yr:
            prof["year"] = yr.group(0)

        br = re.search(r"\b(cse|computer\s*science|it|ece|eee|mechanical|mech|civil|ai\s*&?\s*ds|data\s*science)\b", low)
        if br:
            prof["branch"] = br.group(0).upper()

        work_m = re.search(r"\b(?:working|interning|intern|placed)\s+(?:at|in|with)\s+([a-z0-9][a-z0-9 &.-]{1,30})", text, re.IGNORECASE)
        if work_m:
            comp = work_m.group(1).strip(" .,?!")
            comp = re.split(r"\b(?:which|what|how|should|and|or)\b", comp, flags=re.IGNORECASE)[0].strip(" .,?!")
            if comp:
                prof["company"] = comp

        if re.search(r"\b(jobs?|placements?|hiring|careers?|interviews?)\b", low):
            prof["goal"] = "placement"
        elif re.search(r"\b(internships?|training)\b", low):
            prof["goal"] = "internship"

    def detect_small_talk(self, text: str) -> str | None:
        clean = text.strip()
        if GREETING_ONLY_RE.match(clean):
            return "greeting"
        if WELLBEING_RE.match(clean):
            return "wellbeing"
        if THANKS_RE.match(clean):
            return "thanks"
        if COMPLIMENT_RE.match(clean):
            return "compliment"
        if FAREWELL_RE.match(clean):
            return "farewell"
        if ACK_RE.match(clean):
            return "ack"
        return None

    def analyze_query(self, text: str, session_id: str | None = None) -> dict[str, Any]:
        """
        Dynamic multi-category query analyzer.
        Distinguishes pure small talk, mixed small talk + question, role identification,
        comparisons, career advice, CJN queries, out-of-scope, and ambiguous inputs.
        """
        raw = text.strip()
        expanded = expand_student_shorthand(raw)
        clean = expanded.lower()

        for pat in ABUSIVE_PATTERNS:
            if re.search(pat, clean):
                return {
                    "primary_intent": "abusive",
                    "intents": ["abusive"],
                    "small_talk_kind": None,
                    "is_pure_small_talk": False,
                    "stripped_query": raw,
                    "sub_queries": [],
                }

        st_kind = self.detect_small_talk(raw)
        if st_kind:
            return {
                "primary_intent": "greeting" if st_kind == "greeting" else "small_talk",
                "intents": [st_kind],
                "small_talk_kind": st_kind,
                "is_pure_small_talk": True,
                "stripped_query": raw,
                "sub_queries": [],
            }

        has_leading_greeting = bool(LEADING_GREETING_RE.match(raw))
        stripped = LEADING_GREETING_RE.sub("", raw).strip() if has_leading_greeting else raw
        stripped_expanded = expand_student_shorthand(stripped)
        stripped_low = stripped_expanded.lower()

        if has_leading_greeting:
            st_after = self.detect_small_talk(stripped)
            if not stripped or st_after:
                kind = st_after or "greeting"
                return {
                    "primary_intent": "greeting" if kind == "greeting" else "small_talk",
                    "intents": [kind],
                    "small_talk_kind": kind,
                    "is_pure_small_talk": True,
                    "stripped_query": raw,
                    "sub_queries": [],
                }

        has_domain = bool(DOMAIN_SIGNAL_RE.search(stripped_low))
        if not has_domain:
            for pat in OUT_OF_SCOPE_PATTERNS:
                if re.search(pat, stripped_low):
                    return {
                        "primary_intent": "out_of_scope",
                        "intents": ["out_of_scope"],
                        "small_talk_kind": "greeting" if has_leading_greeting else None,
                        "is_pure_small_talk": False,
                        "stripped_query": stripped,
                        "sub_queries": [],
                    }

        intents: list[str] = []
        if has_leading_greeting:
            intents.append("small_talk")

        checks = [
            ("start_assessment", START_ASSESSMENT_PATTERNS),
            ("resume_check", RESUME_CHECK_PATTERNS),
            ("role_identification", ROLE_IDENTIFICATION_PATTERNS),
            ("cjn_comparison", COMPARISON_PATTERNS),
            ("pricing_or_free", PRICING_PATTERNS),
            ("how_to_join", HOW_TO_JOIN_PATTERNS),
            ("contact_team", CONTACT_TEAM_PATTERNS),
            ("recommendation", RECOMMENDATION_PATTERNS),
            ("career_advice", CAREER_ADVICE_PATTERNS),
            ("product_info", PRODUCT_INFO_PATTERNS),
        ]
        for intent_name, pats in checks:
            if any(re.search(p, stripped_low) for p in pats):
                intents.append(intent_name)

        history = self.get_session_memory(session_id) if session_id else []
        is_followup = bool(
            history
            and len(stripped_low.split()) <= 7
            and (
                any(re.search(rf"\b{re.escape(w)}\b", stripped_low) for w in ["it", "they", "this", "that", "them", "these", "there"])
                or any(p in stripped_low for p in ["what about", "how about", "and for", "tell me more", "more", "what else", "how much", "is it free"])
            )
        )

        substantive_intents = [i for i in intents if i != "small_talk"]
        if not substantive_intents and not has_domain and not is_followup:
            words = re.findall(r"[a-z0-9]+", stripped_low)
            if 1 <= len(words) <= 3 and all(len(w) <= 12 and not any(ch.isdigit() for ch in w) for w in words):
                return {
                    "primary_intent": "ambiguous",
                    "intents": ["ambiguous"],
                    "small_talk_kind": "greeting" if has_leading_greeting else None,
                    "is_pure_small_talk": False,
                    "stripped_query": stripped,
                    "sub_queries": [],
                }
            if len(words) >= 4 and all(len(w) <= 18 for w in words):
                return {
                    "primary_intent": "out_of_scope",
                    "intents": ["out_of_scope"],
                    "small_talk_kind": "greeting" if has_leading_greeting else None,
                    "is_pure_small_talk": False,
                    "stripped_query": stripped,
                    "sub_queries": [],
                }

        primary = substantive_intents[0] if substantive_intents else "product_info"
        sub_queries = [
            p.strip(" ?!.")
            for p in re.split(r"[?!;]+|\b(?:and\s+also|also)\b", stripped, flags=re.IGNORECASE)
            if len(p.strip(" ?!.")) >= 4
        ]

        return {
            "primary_intent": primary,
            "intents": intents or [primary],
            "small_talk_kind": "greeting" if has_leading_greeting else None,
            "is_pure_small_talk": False,
            "stripped_query": stripped,
            "sub_queries": sub_queries if len(sub_queries) > 1 else [],
            "is_followup": is_followup,
        }

    def classify_intent(self, text: str) -> str:
        """Backward-compatible single-intent classifier."""
        analysis = self.analyze_query(text)
        p = analysis["primary_intent"]
        if p in ("small_talk", "greeting"):
            return "greeting"
        if p == "cjn_comparison":
            return "objection"
        if p in ("role_identification", "ambiguous"):
            return "recommendation"
        return p

    def rewrite_query(self, query: str, session_id: str) -> str:
        """
        Incorporates recent context if query is short, anaphoric, or a follow-up.
        Expands student shorthand and preserves standalone questions.
        """
        clean_q = expand_student_shorthand(query.strip())
        words = clean_q.split()
        history = self.get_session_memory(session_id)
        if not history:
            return clean_q

        low_q = clean_q.lower()
        if any(low_q.startswith(p) for p in ["what is ", "what are ", "who is ", "who are ", "how does ", "why is ", "explain ", "define ", "tell me about "]):
            return clean_q

        role_shift = re.match(r"^(?:what|how)\s+about\s+(.+)$|^and\s+(?:for\s+)?(.+)$", low_q)
        last_topic = self.get_last_topic(session_id)

        anaphoric = any(re.search(rf"\b{re.escape(w)}\b", low_q) for w in ["it", "they", "this", "that", "them", "these"])
        follow_up = any(p in low_q for p in ["how much", "is it free", "tell me more", "how so", "why so", "points", "what else", "more details"])

        if len(words) < 7 and (anaphoric or follow_up or role_shift):
            if role_shift and last_topic:
                return f"{last_topic} for {role_shift.group(1) or role_shift.group(2)}"
            for turn in reversed(history):
                last_content = turn.get("content", "")
                topic = re.search(
                    r"\b(talent parade|salary ladder|offer room|video resume|project showcase|"
                    r"college infomercial|company infomercial|ai interview|group discussion|aptitude test|resume lab|browse jobs)\b",
                    last_content, re.I,
                )
                if topic:
                    return f"CJN {topic.group()}: {clean_q}"
                if "cjn" in last_content.lower() or "show" in last_content.lower() or "interview" in last_content.lower():
                    return f"CJN (Continuous Job Network): {clean_q}"

        return clean_q


# Global singleton
intent_router = IntentRouter()
