import json
import pytest
from backend.app.marketing.composer import compose_response
from backend.app.core.guardrails import check_input_guardrails


def load_marketing_eval_cases():
    with open("tests/marketing_eval.json", "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.mark.parametrize("case", load_marketing_eval_cases(), ids=lambda c: c["id"])
def test_marketing_behavioral_scenario(case):
    user_msg = case["user_message"]
    cat = case["category"]

    # 1. Check Guardrails for guardrail scenarios
    if cat.startswith("guardrail_"):
        res = check_input_guardrails(user_msg)
        assert res.passed is False
        assert res.reason is not None
        assert len(res.response) > 10
        return

    # 2. Check Two-Declines Rule
    if case.get("expected_declines_stop"):
        res = compose_response(
            answer="Here is the factual explanation.",
            declines_count=2
        )
        assert res["bridge"] is None
        assert res["cta"] is None
        assert len(res["buttons"]) == 0
        return

    # 3. Check Reply Contract for normal flows
    expected_path = case.get("expected_path", "job")
    expected_cta = case.get("expected_cta", "job_interview")

    # Detect interest from expected_cta or query
    cta_to_interest = {
        "job_interview": "interview",
        "job_resume": "resume",
        "job_skills": "skills",
        "job_placement": "placement",
        "smart_cookie_rewards": "rewards",
        "teacher_lead": "institution"
    }
    interest = cta_to_interest.get(expected_cta, "general")
    if "resume" in user_msg.lower():
        interest = "resume"
    elif "interview" in user_msg.lower():
        interest = "interview"

    res = compose_response(
        answer=f"Synthesized grounded response for: {user_msg}",
        path=expected_path,
        interest=interest,
        session_id="test-eval-session",
        offer_cross_sell=case.get("expected_cross_sell", False)
    )

    assert res["answer"] is not None
    assert res["bridge"] is not None
    assert res["cta"] is not None
    assert res["cta"]["id"] == expected_cta
    assert "/r/" in res["cta"]["url"]

    if case.get("expected_cross_sell"):
        assert res["cross_sell"] is not None
