import urllib.parse
from typing import Any
from backend.app.core.normalizer import normalize_text
from backend.app.marketing.playbook import playbook


def compose_response(
    answer: str,
    path: str = "candidate",
    interest: str = "general",
    stage: str = "general",
    variant: str = "A",
    session_id: str | None = None,
    declines_count: int = 0,
    offer_cross_sell: bool = False,
) -> dict[str, Any]:
    """
    Implements the Reply Contract: Answer + Bridge + ONE CTA Button.
    Enforces the Two-Declines-Stop Rule: If declines_count >= 2, no bridge or CTA is pushed.
    CJN-only scope: candidate, college, employer, and exploring paths.
    """
    clean_answer = normalize_text(answer.strip())

    if declines_count >= 2:
        return {
            "answer": clean_answer,
            "bridge": None,
            "cta": None,
            "cross_sell": None,
            "buttons": [],
            "full_message": clean_answer,
        }

    # Map path/interest to CTA and bridge deterministically
    if path == "college" or interest in ("college", "tpo"):
        cta_id = "college_enquiry"
        bridge_key = "college"
    elif path == "employer" or interest in ("employer", "hiring"):
        cta_id = "employer_enquiry"
        bridge_key = "employer"
    elif interest in ("watch_live", "shows", "live"):
        cta_id = "watch_live"
        bridge_key = "exploring"
    elif path == "exploring":
        cta_id = "watch_live"
        bridge_key = "exploring"
    else:
        cta_id = "candidate_signup"
        bridge_key = "candidate"

    cta_info = playbook.get_cta_details(cta_id, variant=variant)
    bridge_dict = playbook.bridges.get(bridge_key, {})
    if isinstance(bridge_dict, dict):
        bridge_text = normalize_text(bridge_dict.get(variant, bridge_dict.get("A", "")))
    else:
        bridge_text = normalize_text(str(bridge_dict))

    params = {"variant": variant, "path": path}
    if session_id:
        params["session_id"] = session_id
    query_str = urllib.parse.urlencode(params)
    redirect_url = f"/r/{cta_id}?{query_str}"

    cta_payload = None
    buttons = []
    if cta_info:
        cta_payload = {
            "id": cta_id,
            "label": cta_info["label"],
            "url": redirect_url,
            "destination": cta_info["destination_url"],
            "variant": variant,
        }
        if cta_info.get("action_type"):
            cta_payload["action_type"] = cta_info["action_type"]
        if cta_info.get("lead_type"):
            cta_payload["lead_type"] = cta_info["lead_type"]
        buttons.append({
            "type": "cta_link",
            "cta_id": cta_id,
            "label": cta_info["label"],
            "url": redirect_url,
        })

    full_message = f"{clean_answer}\n\n{bridge_text}".strip() if bridge_text else clean_answer

    return {
        "answer": clean_answer,
        "bridge": bridge_text or None,
        "cta": cta_payload,
        "cross_sell": None,
        "buttons": buttons,
        "full_message": full_message,
    }
