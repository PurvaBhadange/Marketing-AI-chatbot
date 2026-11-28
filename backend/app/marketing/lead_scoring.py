from typing import Any
from fastapi import HTTPException


def validate_lead_consent(consent: bool, consent_version: str | None = None) -> bool:
    """
    DPDP Compliance Check: Enforces that consent is explicitly True.
    Rejects missing or False consent with HTTP 400.
    """
    if consent is not True:
        raise HTTPException(
            status_code=400,
            detail="Consent is strictly required to submit lead information under DPDP regulations."
        )
    return True


def compute_lead_score_and_temperature(
    lead_data: dict[str, Any],
    session_data: dict[str, Any] | None = None
) -> tuple[int, str]:
    """
    Calculates lead score (0-100) and lead temperature ('hot', 'warm', 'cold').

    Scoring formula:
    - Path weights:
      - teacher/institution: 40 points (high enterprise value)
      - job: 25 points
      - recognition: 20 points
      - exploring: 15 points
    - Contact attributes:
      - Phone number provided: +15 points
      - Role provided: +10 points
      - College / Institution name provided: +10 points
      - Notes provided: +5 points
    - Session engagement indicators:
      - Completed placement assessment: +20 points
      - Completed skill challenge (aptitude/interview): +15 points
      - More than 3 messages exchanged: +5 points

    Temperature thresholds:
    - Hot: >= 60 points
    - Warm: 30 - 59 points
    - Cold: < 30 points
    """
    score = 0
    path = lead_data.get("path") or (session_data.get("path") if session_data else "job") or "job"
    is_institution = bool(lead_data.get("is_institution", False)) or (path == "teacher")

    # Base path points
    if is_institution or path == "teacher":
        score += 40
    elif path == "job":
        score += 25
    elif path == "recognition":
        score += 20
    else:
        score += 15

    # Contact richness
    if lead_data.get("phone"):
        score += 15
    if lead_data.get("role"):
        score += 10
    if lead_data.get("college"):
        score += 10
    if lead_data.get("notes"):
        score += 5

    # Session engagement bonuses
    if session_data:
        if session_data.get("assessment_completed"):
            score += 20
        if session_data.get("challenge_completed"):
            score += 15
        if session_data.get("messages_count", 0) >= 3:
            score += 5

    # Bound score between 10 and 100
    score = max(10, min(100, score))

    # Temperature categorization
    if score >= 60:
        temperature = "hot"
    elif score >= 30:
        temperature = "warm"
    else:
        temperature = "cold"

    return score, temperature
