"""Official CJN Leads API client with strict DEV/TEST environment allowlist and PII-safe logging."""

from __future__ import annotations

import hashlib
import logging
import re
import time
from threading import Lock
from typing import Any

import httpx

from backend.app.core.config import settings

logger = logging.getLogger(__name__)

# Strict allowlist: ONLY DEV and TEST endpoints are permitted.
ALLOWED_CJN_LEADS_URLS: dict[str, str] = {
    "DEV": "https://devnextjs.cjnnow.com/api/leads",
    "TEST": "https://testnextjs.cjnnow.com/api/leads",
}

LEAD_TYPE_ALIASES: dict[str, str] = {
    "employer": "employer",
    "recruiter": "employer",
    "hr": "employer",
    "college": "college",
    "school": "college",
    "tpo": "college",
    "college or tpo": "college",
    "sponsor": "sponsor",
    "advertiser": "sponsor",
    "intern": "intern",
    "internship": "intern",
    "internship applicant": "intern",
    "general": "general",
    "student": "general",
    "candidate": "general",
    "other": "general",
}

_DEDUP_TTL_SECONDS = 60.0
_RECENT_SUBMISSIONS: dict[str, float] = {}
_IN_FLIGHT_KEYS: set[str] = set()
_DEDUP_LOCK = Lock()


def normalize_lead_type(raw_type: str | None) -> str:
    """Normalize leadType to one of: employer, college, sponsor, intern, general."""
    clean = (raw_type or "").strip().lower()
    return LEAD_TYPE_ALIASES.get(clean, "general")


def resolve_cjn_leads_target() -> tuple[str, str]:
    """
    Verify and return (env_name, target_url) before every submission.
    Strictly permits ONLY DEV and TEST environments.
    """
    env_name = (settings.CJN_LEADS_ENV or "").strip().upper()
    if env_name not in ALLOWED_CJN_LEADS_URLS:
        raise ValueError(
            f"Invalid or disallowed CJN_LEADS_ENV '{settings.CJN_LEADS_ENV}'. "
            "Only 'DEV' and 'TEST' are permitted."
        )

    expected_url = ALLOWED_CJN_LEADS_URLS[env_name]
    override_url = (settings.CJN_LEADS_API_URL or "").strip()
    if override_url:
        if override_url not in ALLOWED_CJN_LEADS_URLS.values() or override_url != expected_url:
            raise ValueError(
                "CJN_LEADS_API_URL is not on the DEV/TEST allowlist or does not match CJN_LEADS_ENV."
            )
    return env_name, expected_url


def build_cjn_leads_payload(
    *,
    name: str,
    email: str,
    lead_type: str | None = None,
    organization: str | None = None,
    role: str | None = None,
    phone: str | None = None,
    message: str | None = None,
    landing_page: str | None = None,
) -> dict[str, Any]:
    """
    Build payload strictly matching CJN Leads API Guide.
    Always sends source='chatbot' and omits utm, hp, and elapsedMs.
    """
    payload: dict[str, Any] = {
        "name": name.strip(),
        "email": email.strip(),
        "leadType": normalize_lead_type(lead_type),
        "source": "chatbot",
    }
    if organization and organization.strip():
        payload["organization"] = organization.strip()
    if role and role.strip():
        payload["role"] = role.strip()
    if phone and phone.strip():
        payload["phone"] = phone.strip()
    if message and message.strip():
        payload["message"] = message.strip()
    if landing_page and landing_page.strip().startswith(("http://", "https://")):
        payload["landingPage"] = landing_page.strip()
    return payload


def _submission_fingerprint(email: str, lead_type: str, organization: str | None) -> str:
    raw = f"{email.strip().lower()}|{lead_type}|{(organization or '').strip().lower()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def acquire_submission_slot(email: str, lead_type: str, organization: str | None) -> str:
    """Prevent duplicate or concurrent identical lead submissions within 60s."""
    key = _submission_fingerprint(email, lead_type, organization)
    now = time.monotonic()
    with _DEDUP_LOCK:
        expired = [k for k, ts in _RECENT_SUBMISSIONS.items() if now - ts > _DEDUP_TTL_SECONDS]
        for k in expired:
            _RECENT_SUBMISSIONS.pop(k, None)
        if key in _IN_FLIGHT_KEYS or key in _RECENT_SUBMISSIONS:
            raise DuplicateLeadError("Duplicate submission detected. Please wait before submitting again.")
        _IN_FLIGHT_KEYS.add(key)
    return key


def release_submission_slot(key: str, *, accepted: bool) -> None:
    with _DEDUP_LOCK:
        _IN_FLIGHT_KEYS.discard(key)
        if accepted:
            _RECENT_SUBMISSIONS[key] = time.monotonic()


def clear_submission_cache() -> None:
    """Helper for unit tests."""
    with _DEDUP_LOCK:
        _RECENT_SUBMISSIONS.clear()
        _IN_FLIGHT_KEYS.clear()


class DuplicateLeadError(Exception):
    """Raised when an identical lead submission is already in flight or recently accepted."""


class CJNLeadsAPIError(Exception):
    """Raised when the official CJN Leads API rejects or fails a submission."""

    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code
        self.message = message


async def forward_lead_to_cjn(payload: dict[str, Any], lead_id: str) -> tuple[str, dict[str, Any]]:
    """
    Forward validated lead payload to the allowlisted CJN DEV/TEST Leads API.
    Confirms success ONLY on HTTP 200 with {"ok": true}.
    Logs only non-PII metadata.
    """
    env_name, target_url = resolve_cjn_leads_target()
    lead_type = payload.get("leadType", "general")

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.post(
                target_url,
                json=payload,
                headers={"Content-Type": "application/json"},
            )
    except httpx.TimeoutException as exc:
        logger.warning("CJN Leads API timeout: env=%s lead_id=%s lead_type=%s", env_name, lead_id, lead_type)
        raise CJNLeadsAPIError(504, "CJN Leads service timed out. Please try again.") from exc
    except httpx.RequestError as exc:
        logger.warning("CJN Leads API connection error: env=%s lead_id=%s lead_type=%s", env_name, lead_id, lead_type)
        raise CJNLeadsAPIError(502, "Unable to reach CJN Leads service. Please try again.") from exc

    body: dict[str, Any] = {}
    try:
        parsed = resp.json()
        if isinstance(parsed, dict):
            body = parsed
    except Exception:
        body = {}

    if resp.status_code == 200 and body.get("ok") is True:
        logger.info("CJN Leads API accepted: env=%s lead_id=%s lead_type=%s source=%s", env_name, lead_id, lead_type, payload.get("source"))
        return env_name, body

    raw_text = (resp.text or "").strip()
    redacted_snippet = re.sub(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", "[redacted-email]", raw_text)
    redacted_snippet = re.sub(r"\+?\d[\d\s\-()]{6,}\d", "[redacted-phone]", redacted_snippet)[:200]
    ct = resp.headers.get("content-type", "unknown")

    if resp.status_code == 403 and "not allowed by policy" in raw_text.lower():
        err_msg = (
            "Outbound request to CJN Leads API was blocked by the local proxy/sandbox policy (HTTP 403). "
            "Run the backend outside the sandbox (e.g. in your Windows PowerShell terminal) to reach DEV/TEST."
        )
    else:
        err_msg = body.get("error") or (f"CJN Leads API returned HTTP {resp.status_code}: {redacted_snippet}" if redacted_snippet else f"CJN Leads API returned HTTP {resp.status_code}.")

    logger.warning(
        "CJN Leads API rejected: env=%s lead_id=%s lead_type=%s status=%s content_type=%s detail=%s",
        env_name,
        lead_id,
        lead_type,
        resp.status_code,
        ct,
        redacted_snippet or "none",
    )
    status_out = 400 if resp.status_code == 400 else 502
    raise CJNLeadsAPIError(status_out, str(err_msg))
