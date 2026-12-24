"""Wording filter and grounding verifier for CJN-only assistant responses."""

from __future__ import annotations

import re
from urllib.parse import urlparse

FORBIDDEN_PROMISE_WORDS = ("fastest", "best", "guaranteed", "instantly", "proven")

SUPPRESSED_LEGACY_SHOWS = ("talent idol", "career tank", "new millionaire", "day in the life")

COMPETITOR_BRANDS = (
    "glassdoor", "foundit", "wellfound", "ziprecruiter", "timesjobs", "simplyhired", "careerbuilder", "dice.com",
    "naukri", "linkedin", "indeed", "internshala", "shine", "monster",
    "udemy", "coursera", "youtube", "google meet", "zoom", "microsoft teams", "unstop",
)

AUTHORIZED_DOMAINS = ("cjnnow.com",)

_PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d[\d\s\-()]{7,}\d)(?!\d)")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_URL_RE = re.compile(r"https?://[^\s,)>]+", re.IGNORECASE)
_NUM_RE = re.compile(r"\b\d+(?:\.\d+)?\b")


def sanitize_wording(text: str) -> str:
    """Apply deterministic Section 12 replacements before verification."""
    out = text
    out = re.sub(r"\bCGN\b", "CJN", out)
    out = re.sub(r"\bcgn\b", "CJN", out)
    out = re.sub(r"\btech\s+placement\s+quiz\b", "weekly aptitude test", out, flags=re.IGNORECASE)
    out = out.replace("**", "").replace("##", "").replace("`", "")
    # Normalize asterisk/numbered markdown bullets to plain '- ' bullets while preserving '- '
    out = re.sub(r"^\s*\*\s+", "- ", out, flags=re.MULTILINE)
    out = re.sub(r"^(?:Q:|A:|Next step:)\s*", "", out, flags=re.MULTILINE | re.IGNORECASE)
    # Remove forbidden filler openers if an LLM slips them in
    out = re.sub(
        r"^(?:I can provide that information[.!,:]*\s*|Certainly[.!,:]*\s*|Sure[.!,:]*\s*|Great question[.!,:]*\s*|Of course[.!,:]*\s*|Here is (?:what I found|the answer)[.!,:]*\s*)",
        "",
        out,
        flags=re.IGNORECASE,
    )
    out = re.sub(r"\bcaptured\b", "listed on the portal", out, flags=re.IGNORECASE)
    return re.sub(r"\n{3,}", "\n\n", out).strip()


def verify_grounding(
    response_text: str,
    context_text: str,
    user_query: str = "",
    allow_smartcookie_redirect: bool = False,
) -> tuple[bool, str]:
    """
    Verify CJN wording rules and grounding against the context pack:
    - No raw markdown
    - No CGN typo
    - No 'tech placement quiz'
    - Never define CJN as a job portal, course provider, or quiz platform
    - No promise words (fastest, best, guaranteed, instantly, proven)
    - No competitor brand names
    - No superseded legacy show names (Talent Idol, Career Tank, etc.)
    - No Smart Cookie mention (unless one-sentence redirect)
    - No phone numbers or emails
    - Numbers & URLs must appear in context_text (except benign list/count words)
    """
    if not response_text or not response_text.strip():
        return False, "empty_response"

    low_resp = response_text.lower()
    low_ctx = context_text.lower()

    # 1. Markdown check
    if "**" in response_text or "##" in response_text or "`" in response_text:
        return False, "raw_markdown_detected"

    # 1b. Forbidden structural artifacts / defect markers (D2, D4, D7)
    if re.search(r"(?:^|\s)(?:Q:|A:|Next step:)", response_text, re.IGNORECASE):
        return False, "forbidden_raw_qa_or_next_step_marker"
    if re.search(r"\bcaptured\b", low_resp):
        return False, "forbidden_captured_wording"
    if re.search(r"watch\s+(?:your\s+)?project\s+showcase", low_resp) or re.search(r"watch\s+(?:the\s+)?ai\s+interview", low_resp):
        return False, "forbidden_invented_watch_action"

    # 2. CGN check
    if re.search(r"\bcgn\b", low_resp):
        return False, "forbidden_cgn_typo"

    # 3. Tech placement quiz check
    if "tech placement quiz" in low_resp:
        return False, "forbidden_tech_placement_quiz"

    # 4. Identity exclusions (must not define CJN as job portal / course provider / quiz platform)
    identity_violations = (
        r"cjn is a job portal",
        r"cjn is an online job portal",
        r"cjn is a job board",
        r"cjn is a course provider",
        r"cjn provides courses",
        r"cjn is a training provider",
        r"cjn is a quiz platform",
    )
    for pat in identity_violations:
        if re.search(pat, low_resp):
            return False, f"identity_violation:{pat}"

    # 5. Promise words
    for pw in FORBIDDEN_PROMISE_WORDS:
        if re.search(rf"\b{pw}\b", low_resp):
            return False, f"forbidden_claim_promise_word_{pw}"

    # 6. Legacy superseded show names
    for show in SUPPRESSED_LEGACY_SHOWS:
        if show in low_resp:
            return False, f"forbidden_legacy_show:{show}"

    # 7. Smart Cookie exclusion
    if not allow_smartcookie_redirect and ("smart cookie" in low_resp or "smartcookie" in low_resp):
        return False, "forbidden_smart_cookie_mention"

    # 8. Competitor brand names
    for brand in COMPETITOR_BRANDS:
        if re.search(rf"\b{re.escape(brand)}\b", low_resp):
            return False, f"forbidden_competitor_brand:{brand}"

    if re.search(r"\b(?:use|try|visit|join|check|keep|recommend|search|browse|apply)(?:\s+\w+){0,4}\s+(?:job (?:boards?|portals?|sites?|websites?)|recruitment sites?)\b", low_resp):
        return False, "external_job_referral"

    # 9. PII: never output phone numbers or email addresses
    if _EMAIL_RE.search(response_text):
        return False, "forbidden_email_output"
    for pm in _PHONE_RE.findall(response_text):
        digits = re.sub(r"\D", "", pm)
        if len(digits) >= 8:
            return False, "forbidden_phone_output"

    # 10. URL check: any URL in response must be authorized or present in context
    for url in _URL_RE.findall(response_text):
        clean_u = url.rstrip(".").lower()
        try:
            parsed = urlparse(clean_u)
            trusted = parsed.hostname in (*AUTHORIZED_DOMAINS, "www.cjnnow.com") and parsed.username is None
        except ValueError:
            trusted = False
        if not trusted:
            return False, f"unauthorized_url:{url}"

    # 11. Number grounding check (every number > 1 and not in benign set must exist in context)
    benign_nums = {"1", "2", "3", "4", "5", "6", "10", "12", "15", "20", "24", "30"}
    for num in _NUM_RE.findall(response_text):
        if num not in benign_nums and num not in set(_NUM_RE.findall(context_text)):
            return False, f"ungrounded_number:{num}"

    return True, "ok"
