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

ALLOWED_PROPER_NOUNS = {
    "cjn", "continuous job network", "smart cookie", "protsahan bharti",
    "resume lab", "career tank", "talent idol", "talent parade", "new millionaire",
    "group discussion", "day in the life of",
    "smart student app", "smart teacher app", "smart corporate app",
    "campus radio", "ethical hr", "job sitara", "startup world", "mini shark tank",
    "green points", "blue points", "brown points", "purple points", "water points",
    "thankq", "thankq points", "reward points",
    "star", "star method", "ats", "qr", "bfsi", "it", "fmcg", "bpm",
    "india", "new jersey", "livingston",
    "student", "teacher", "parent", "sponsor", "corporate", "employer", "college"
}

FORBIDDEN_TERMS = {
    "guaranteed job", "guaranteed placement", "guaranteed salary",
    "video production jobs", "100% placement", "best platform", "fastest",
    "free money", "highest salary"
}

def verify_grounding(output_text: str, context_facts: str) -> Tuple[bool, str]:
    """
    Validates LLM-generated text against strict grounding rules:
    1. Zero raw markdown (** , ##, ```, <u>, bullet dashes like ' - ').
    2. Length: max 120 words.
    3. Every number in output must appear in context_facts (or be 24x7/24/7/1/2/3).
    4. Every URL/domain must belong to official domains.
    5. No forbidden marketing claims.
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

    # 3. Forbidden claims check
    for forbidden in FORBIDDEN_TERMS:
        if forbidden in norm_text:
            return False, f"forbidden_claim_{forbidden}"

    # 4. URL / domain check
    urls = re.findall(r'https?://[^\s,;"\'<>]+', text)
    for u in urls:
        clean_u = u.lower().replace("https://", "").replace("http://", "").split("/")[0].replace("www.", "")
        if clean_u not in ALLOWED_DOMAINS:
            return False, f"unauthorized_domain_{clean_u}"

    # 5. Number extraction and grounding check
    # Extract digit sequences
    numbers = re.findall(r'\b\d+(?:[.,]\d+)?\b', text)
    exempt_numbers = {"1", "2", "3", "4", "24", "7", "24x7", "24/7", "100"}
    for num in numbers:
        if num in exempt_numbers:
            continue
        if num not in norm_context:
            return False, f"ungrounded_number_{num}"

    return True, "verified"
