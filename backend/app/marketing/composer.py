import urllib.parse
from typing import Any
from backend.app.core.normalizer import normalize_text
from backend.app.marketing.playbook import playbook

def compose_response(
    answer: str,
    path: str = "general",
    interest: str = "general",
    stage: str = "general",
    variant: str = "A",
    session_id: str | None = None,
    declines_count: int = 0,
    offer_cross_sell: bool = False
) -> dict[str, Any]:
    """
    Implements the Reply Contract: Answer + Bridge + ONE CTA Button.
    Enforces the Two-Declines-Stop Rule: If declines_count >= 2, no bridge or CTA is pushed.
    Normalizes all text to guarantee ZERO markdown symbols.
    """
    clean_answer = normalize_text(answer.strip())

    # Rule: If user declines twice, stop pushing CTAs and just provide pure helpful assistance
    if declines_count >= 2:
        return {
            "answer": clean_answer,
            "bridge": None,
            "cta": None,
            "cross_sell": None,
            "buttons": [],
            "full_message": clean_answer
        }

    # Map (path, interest) to appropriate CTA and Bridge using topic_to_cta mapping
    topic_cta_map = getattr(playbook, "topic_to_cta", {})
    if interest in topic_cta_map:
        cta_id = topic_cta_map[interest]
        bridge_key = interest if interest in playbook.bridges else (
            "job_resume" if "resume" in cta_id else (
                "job_interview" if "interview" in cta_id else (
                    "recognition" if "cookie" in cta_id or "smart" in cta_id else "faq_general"
                )
            )
        )
    elif path == "job" or interest in ["interview", "resume", "skills", "placement"]:
        if interest == "resume":
            cta_id = "job_resume"
            bridge_key = "job_resume"
        elif interest == "skills":
            cta_id = "job_skills"
            bridge_key = "job_skills"
        elif interest == "placement":
            cta_id = "job_placement"
            bridge_key = "job_placement"
        elif interest == "interview":
            cta_id = "job_interview"
            bridge_key = "job_interview"
        else:
            cta_id = "job_skills"
            bridge_key = "job_skills"
    elif path == "recognition" or interest in ["rewards", "points", "achievement", "cookie"]:
        cta_id = "smart_cookie_rewards"
        bridge_key = "recognition"
    elif path == "teacher" or interest in ["institution", "college", "admin"]:
        cta_id = "teacher_lead"
        bridge_key = "teacher"
    elif interest == "general_advice":
        cta_id = "job_skills"
        bridge_key = "general_advice"
    else:
        # Default for general FAQ: general career or exploration
        cta_id = "job_skills"
        bridge_key = "faq_general"

    cta_info = playbook.get_cta_details(cta_id, variant=variant)
    bridge_text = normalize_text(playbook.bridges.get(bridge_key, ""))

    # Build tracked redirect URL
    params = {
        "variant": variant,
        "path": path
    }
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
            "variant": variant
        }
        buttons.append({
            "type": "cta_link",
            "cta_id": cta_id,
            "label": cta_info["label"],
            "url": redirect_url
        })

    # Optional single cross-sell
    cross_sell_payload = None
    if offer_cross_sell:
        if path == "job":
            cs_cfg = playbook.cross_sells.get("job_to_recognition", {})
            cs_dest = playbook.resolve_destination_url(cs_cfg.get("destination_key", "SMARTCOOKIE_URL"))
            cs_redirect = f"/r/smart_cookie_rewards?{query_str}&cross_sell=true"
            cross_sell_payload = {
                "line": cs_cfg.get("line", ""),
                "cta_label": cs_cfg.get("cta", "Explore Smart Cookie"),
                "url": cs_redirect,
                "destination": cs_dest
            }
            buttons.append({
                "type": "cross_sell_link",
                "cta_id": "smart_cookie_rewards",
                "label": cs_cfg.get("cta", "Explore Smart Cookie"),
                "url": cs_redirect
            })
        elif path == "recognition":
            cs_cfg = playbook.cross_sells.get("recognition_to_job", {})
            cs_dest = playbook.resolve_destination_url(cs_cfg.get("destination_key", "CJN_URL"))
            cs_redirect = f"/r/job_placement?{query_str}&cross_sell=true"
            cross_sell_payload = {
                "line": cs_cfg.get("line", ""),
                "cta_label": cs_cfg.get("cta", "Explore CJN Career Tools"),
                "url": cs_redirect,
                "destination": cs_dest
            }
            buttons.append({
                "type": "cross_sell_link",
                "cta_id": "job_placement",
                "label": cs_cfg.get("cta", "Explore CJN Career Tools"),
                "url": cs_redirect
            })

    # Full message text for display
    parts = [clean_answer]
    if bridge_text:
        parts.append(bridge_text)
    if cross_sell_payload and cross_sell_payload.get("line"):
        parts.append(cross_sell_payload["line"])

    full_message = "\n\n".join(parts)

    return {
        "answer": clean_answer,
        "bridge": bridge_text,
        "cta": cta_payload,
        "cross_sell": cross_sell_payload,
        "buttons": buttons,
        "full_message": full_message
    }
