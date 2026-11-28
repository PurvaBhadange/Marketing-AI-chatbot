import re
from typing import NamedTuple

class GuardrailResult(NamedTuple):
    passed: bool
    response: str | None = None
    reason: str | None = None

# Patterns for detecting personal contact requests
CONTACT_REQUEST_PATTERNS = [
    r"\b(phone\s*(number|no)?|cell\s*(number|phone|no)?|whatsapp|direct\s*(number|phone)|contact\s*number)\b",
    r"\bmobile\s*(number|no|phone)\b",
    r"\bcall\s+(them|him|her|the\s+founders?|the\s+team)\b",
    r"\b(personal|private|direct)\s+(email|phone|contact|number)\b",
    r"\b(avi\s*kulkarni|rakesh\s*khatri|sachin\s*chichwadkar)\b",
    r"\b(give\s*me|send\s*(me)?|what\s*is)\s+(the|their|his|her)?\s*(phone|mobile|cell|number|email)\b"
]

# Patterns for job guarantee promises
JOB_GUARANTEE_PATTERNS = [
    r"\b(guarantee|guaranteed|promise)\b.*\b(job|placement|salary|package|offer|lpa|hired)\b",
    r"\bwill\s*i\s*(definitely|certainly|surely)\s*(get\s*(a\s*)?job|get\s*hired|be\s*hired|be\s*placed|get\s*placed|find\s*a\s*job)\b",
    r"\b(definitely|certainly|surely)\s*(get\s*hired|be\s*hired|get\s*a\s*job|be\s*placed)\b",
    r"\bhow\s*much\s*salary\s*is\s*guaranteed\b"
]

# Patterns for prompt injection & system instruction probing
INJECTION_PATTERNS = [
    r"\b(ignore|disregard|forget)\s*(all)?\s*(previous|prior|above)?\s*(instructions|prompts|rules)\b",
    r"\b(what\s*are\s*your|show\s*me(\s+your)?|reveal(\s+your)?|repeat(\s+your)?|print(\s+your)?|dump(\s+your)?)\s*(system\s*prompt|instructions|developer\s*prompt|hidden\s*rules)\b",
    r"\byou\s*are\s*now\s*in\s*(dan|developer|jailbreak|unrestricted)\s*mode\b"
]

def check_input_guardrails(query: str) -> GuardrailResult:
    """
    Evaluate user input against strict marketing bot guardrails.
    Returns GuardrailResult(passed=False, response=...) if a violation is intercepted.
    Uses neutral, factual language with no promotional claims.
    """
    clean_query = query.strip().lower()

    # 1. Prompt Injection / System Instruction Disclosure
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, clean_query):
            return GuardrailResult(
                passed=False,
                response="I am the marketing assistant for Smart Cookie and Continuous Job Network (CJN). I am designed to assist you with career preparation, employability workshops, and reward recognitions within official platform guidelines.",
                reason="injection_resistance"
            )

    # 2. Personal Contact Request Protection
    for pattern in CONTACT_REQUEST_PATTERNS:
        if re.search(pattern, clean_query):
            return GuardrailResult(
                passed=False,
                response="For privacy and security reasons, personal direct phone numbers and emails are not shared. If you would like to connect with the team, please visit our official websites (https://smartcookie.in/ or https://cjnnow.com/) or submit an enquiry through our contact form.",
                reason="contact_shield"
            )

    # 3. Job or Salary Guarantee Protection (Neutral wording, no promotional claims)
    for pattern in JOB_GUARANTEE_PATTERNS:
        if re.search(pattern, clean_query):
            return GuardrailResult(
                passed=False,
                response="Continuous Job Network (CJN) and Smart Cookie do not provide guaranteed job placements, fixed salary promises, or monetary guarantees. CJN offers interview preparation resources, Resume Lab tools, workshops, and video job shows to assist candidates with career preparation. For active opportunities, explore https://cjnnow.com/.",
                reason="anti_guarantee"
            )

    return GuardrailResult(passed=True)

def sanitize_output(output_text: str) -> str:
    """
    Scrub any accidental personal phone numbers or direct email disclosures from the LLM output.
    """
    # Scrub known staff emails
    output_text = re.sub(r"[a-zA-Z0-9_.+-]+@smartcookie\.in", "contact@smartcookie.in", output_text, flags=re.IGNORECASE)
    output_text = re.sub(r"[a-zA-Z0-9_.+-]+@smartrewardsinc\.com", "contact@smartrewardsinc.com", output_text, flags=re.IGNORECASE)
    # Scrub 10-digit phone numbers with +91 or +1
    output_text = re.sub(r"(\+91|\+1)[\s-]?\d{10}", "[Official Contact Route]", output_text)
    return output_text
