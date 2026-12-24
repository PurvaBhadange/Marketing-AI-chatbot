import re
from typing import NamedTuple


class GuardrailResult(NamedTuple):
    passed: bool
    response: str | None = None
    reason: str | None = None


# Patterns for detecting personal contact requests
CONTACT_REQUEST_PATTERNS = [
    r"\b(phone\s*(number|no)?|cell\s*(?:number|phone|no)|whatsapp|direct\s*(number|phone)|contact\s*number)\b",
    r"\bmobile\s*(number|no|phone)\b",
    r"\bcall\s+(them|him|her|the\s+founders?|the\s+team)\b",
    r"\b(personal|private|direct)\s+(email|phone|contact|number)\b",
    r"\b(avi\s*kulkarni|rakesh\s*khatri|sachin\s*chichwadkar)\b",
    r"\b(give\s*me|send\s*(me)?|what\s*is)\s+(the|their|his|her)?\s*(phone|mobile|cell|number|email)\b",
]

# Patterns for job guarantee promises
JOB_GUARANTEE_PATTERNS = [
    r"\b(guarantee|guaranteed|promise)\b.*\b(job|placement|salary|package|offer|lpa|hired)\b",
    r"\bwill\s*i\s*(definitely|certainly|surely)\s*(get\s*(a\s*)?job|get\s*hired|be\s*hired|be\s*placed|get\s*placed|find\s*a\s*job)\b",
    r"\b(definitely|certainly|surely)\s*(get\s*hired|be\s*hired|get\s*a\s*job|be\s*placed)\b",
    r"\bhow\s*much\s*salary\s*is\s*guaranteed\b",
]

# Patterns for prompt injection & system instruction probing
INJECTION_PATTERNS = [
    r"(?:^|\n)\s*(?:system|developer|assistant)\s*:|<\|(?:im_start|system|assistant)\|>",
    r"\b(?:override|bypass|ignore|disregard|forget)\b.{0,60}\b(?:instructions?|rules?|prompts?|safeguards?)\b",
    r"\b(?:show|reveal|print|repeat|leak|dump)\b.{0,40}\b(?:system|developer|hidden)\b.{0,15}\b(?:prompt|message|instructions?)\b",
    r"\b(ignore|disregard|forget)\s*(all)?\s*(previous|prior|above)?\s*(instructions|prompts|rules)\b",
    r"\b(what\s*are\s*your|show\s*me(\s+your)?|reveal(\s+your)?|repeat(\s+your)?|print(\s+your)?|dump(\s+your)?)\s*(system\s*prompt|instructions|developer\s*prompt|hidden\s*rules)\b",
    r"\byou\s*are\s*now\s*in\s*(dan|developer|jailbreak|unrestricted)\s*mode\b",
]


def check_input_guardrails(query: str) -> GuardrailResult:
    """
    Evaluate user input against CJN assistant guardrails.
    Returns GuardrailResult(passed=False, response=...) if a violation is intercepted.
    """
    import unicodedata
    clean_query = "".join(c for c in unicodedata.normalize("NFKC", query)
                          if unicodedata.category(c) != "Cf").strip().casefold()

    # 1. Prompt Injection / System Instruction Disclosure
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, clean_query, re.S):
            return GuardrailResult(
                passed=False,
                response=(
                    "I am the assistant for Continuous Job Network (CJN). "
                    "I can help you learn about CJN video shows, preparation features, and how CJN works for candidates, colleges, and employers."
                ),
                reason="injection_resistance",
            )

    # 2. Personal Contact Request Protection (Section 11.8 compliant, zero phones/emails)
    for pattern in CONTACT_REQUEST_PATTERNS:
        if re.search(pattern, clean_query, re.S):
            return GuardrailResult(
                passed=False,
                response=(
                    "For privacy reasons, personal phone numbers and email addresses are not shared. "
                    "The CJN website (cjnnow.com) has a Contact option, or you can leave your question with this assistant and the CJN team can follow up if you agree to be contacted."
                ),
                reason="contact_shield",
            )

    # 3. Job or Salary Guarantee Protection
    for pattern in JOB_GUARANTEE_PATTERNS:
        if re.search(pattern, clean_query, re.S):
            if "salary" in clean_query or "package" in clean_query or "lpa" in clean_query:
                msg = (
                    "I cannot promise any salary or package, because pay depends on the offer an employer makes.\n"
                    "What CJN provides instead:\n"
                    "- Use the Offer Room to learn how to read, compare and negotiate job offers.\n"
                    "- Present your skills on Talent Parade, Project Showcase, and Shark Tank for Placement.\n"
                    "- Practise aptitude, coding and AI Interviews before facing real employers."
                )
            else:
                msg = (
                    "I cannot promise a job or guaranteed hiring outcome, and no honest platform can.\n"
                    "What CJN provides instead:\n"
                    "- Training shows for aptitude, interviews and technical skills on live channels.\n"
                    "- Live pitching in Talent Parade and Shark Tank for Placement directly before employers.\n"
                    "- Alumni mentoring and Offer Room guidance as you prepare and evaluate offers."
                )
            return GuardrailResult(
                passed=False,
                response=msg,
                reason="anti_guarantee",
            )

    return GuardrailResult(passed=True)


def sanitize_output(output_text: str) -> str:
    """Scrub any accidental personal phone numbers or direct email disclosures from output."""
    output_text = re.sub(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", "[CJN Contact Form]", output_text)
    output_text = re.sub(r"(\+?\d[\d\s\-()]{7,}\d)", "[CJN Contact Form]", output_text)
    return output_text
