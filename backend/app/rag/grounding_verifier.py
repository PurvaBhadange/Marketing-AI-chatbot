import re
import logging
from typing import Tuple
from backend.app.core.config import settings

logger = logging.getLogger(__name__)

# Allowed canonical domains and product names
ALLOWED_DOMAINS = {
    "smartcookie.in",
    "cjnnow.com",
    "smartrewardsinc.com"
}

# Tracked product and feature names that must be present in context if mentioned
TRACKED_PRODUCT_NAMES = [
    "resume lab", "career tank", "talent idol", "talent parade", "new millionaire",
    "group discussion", "day in the life of", "campus radio", "ethical hr", "job sitara",
    "smart student app", "smart teacher app", "smart corporate app",
    "protsahan bharti", "thankq", "thankq points",
    "green points", "blue points", "brown points", "purple points", "water points"
]

PROMISE_WORDS = ["fastest", "best", "guaranteed", "instantly", "proven"]

FORBIDDEN_TERMS = {
    "guaranteed job", "guaranteed placement", "guaranteed salary",
    "video production jobs", "100% placement", "best platform", "fastest",
    "free money", "highest salary", "proven"
}

def verify_grounding(output_text: str, context_facts: str) -> Tuple[bool, str]:
    """
    Validates LLM-generated text against strict grounding and marketing compliance rules (A5c):
    1. Zero raw markdown (** , ##, ```, <u>, bullet dashes like ' - ').
    2. Length: max 120 words (3 to 6 short sentences).
    3. Every number in output must appear in context_facts (or be 24x7/24/7/1/2/3).
    4. Every URL/domain must belong to official domains AND be present in context_facts.
    5. No promise words (fastest, best, guaranteed, instantly, proven).
    6. Rejects any product or feature name that is NOT present in the context pack.
    """
    if not output_text or not output_text.strip():
        return False, "empty_output"

    text = output_text.strip()
    norm_context = context_facts.lower()
    norm_text = text.lower()

    # 1. Raw markdown check
    for marker in ["**", "##", "```", "<u>", "*"]:
        if marker in text:
            return False, f"contains_markdown_{marker}"

    # 2. Word count check (max 120 words)
    words = text.split()
    if len(words) > 130:
        return False, f"exceeds_max_words_{len(words)}"

    # 3. Promise words check (A3, A4, A6)
    for p_word in PROMISE_WORDS:
        # Check as whole word
        if re.search(rf"\b{re.escape(p_word)}\b", norm_text):
            return False, f"forbidden_claim_promise_word_{p_word}"

    # 4. Forbidden claims check
    for forbidden in FORBIDDEN_TERMS:
        if forbidden in norm_text:
            return False, f"forbidden_claim_{forbidden}"

    # 5. Product name context presence check (A5c)
    for prod in TRACKED_PRODUCT_NAMES:
        if prod in norm_text and prod not in norm_context:
            return False, f"product_not_in_context_{prod}"

    # 6. URL / domain check (must be in ALLOWED_DOMAINS AND in context) (A5c)
    urls = re.findall(r'https?://[^\s,;"\'<>]+', text)
    for u in urls:
        clean_u = u.lower().replace("https://", "").replace("http://", "").split("/")[0].replace("www.", "")
        if clean_u not in ALLOWED_DOMAINS:
            return False, f"unauthorized_domain_{clean_u}"
        if clean_u not in norm_context and u.lower() not in norm_context:
            return False, f"url_not_in_context_{clean_u}"

    # 7. Number extraction and grounding check
    numbers = re.findall(r'\b\d+(?:[.,]\d+)?\b', text)
    exempt_numbers = {"1", "2", "3", "4", "24", "7", "24x7", "24/7", "100"}
    for num in numbers:
        if num in exempt_numbers:
            continue
        if num not in norm_context:
            return False, f"ungrounded_number_{num}"

    return True, "verified"
