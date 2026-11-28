import pytest
import httpx
from backend.app.main import app
from backend.app.marketing.playbook import playbook
from backend.app.marketing.composer import compose_response
from backend.app.api.redirects import is_allowed_destination, append_utm_parameters

def test_playbook_loaded():
    assert "personas" in playbook.data
    assert "opening" in playbook.data
    assert "ctas" in playbook.data
    assert "bridges" in playbook.data
    assert "lead_scoring" in playbook.data
    assert len(playbook.forbidden_claims) > 0

    # Test opening variants
    assert "A" in playbook.opening["variants"]
    assert "B" in playbook.opening["variants"]
    assert len(playbook.opening["buttons"]) == 4

def test_response_composer_reply_contract():
    # Regular response should have Answer + Bridge + CTA Button
    res = compose_response(
        answer="Continuous Job Network provides AI interview prep.",
        path="job",
        interest="interview",
        variant="A",
        session_id="test-session-123"
    )
    assert res["answer"] == "Continuous Job Network provides AI interview prep."
    assert res["bridge"] is not None
    assert len(res["bridge"]) > 0
    assert res["cta"] is not None
    assert res["cta"]["id"] == "job_interview"
    assert "/r/job_interview" in res["cta"]["url"]
    assert len(res["buttons"]) == 1
    assert res["cta"]["label"] in res["buttons"][0]["label"]

def test_response_composer_two_declines_stop_rule():
    # If user declines twice, bridge and CTA must be suppressed
    res = compose_response(
        answer="Here is the information you requested.",
        path="job",
        interest="interview",
        variant="A",
        declines_count=2
    )
    assert res["answer"] == "Here is the information you requested."
    assert res["bridge"] is None
    assert res["cta"] is None
    assert len(res["buttons"]) == 0
    assert res["full_message"] == "Here is the information you requested."

def test_redirect_allow_list_security():
    # Allowed hosts
    assert is_allowed_destination("https://cjnnow.com/")
    assert is_allowed_destination("https://cjnnow.com/candidate-login")
    assert is_allowed_destination("https://www.smartcookie.in")
    assert is_allowed_destination("https://www.smartrewardsinc.com")

    # Disallowed external hosts (must prevent open redirects)
    assert not is_allowed_destination("https://evil-site.com/steal-data")
    assert not is_allowed_destination("https://google.com/")
    assert not is_allowed_destination("javascript:alert(1)")
    assert not is_allowed_destination("http://attacker.org")

def test_utm_parameters_injection():
    url = "https://cjnnow.com/candidate-login"
    tagged = append_utm_parameters(url, path="job", variant="B")
    assert "utm_source=chatbot" in tagged
    assert "utm_medium=widget" in tagged
    assert "utm_campaign=job" in tagged
    assert "utm_content=B" in tagged

@pytest.mark.asyncio
async def test_redirect_endpoint_execution():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        # Valid CTA redirect returns 307
        res = await client.get("/r/job_interview?variant=A&path=job", follow_redirects=False)
        assert res.status_code == 307
        assert "cjnnow.com" in res.headers["location"]
        assert "utm_source=chatbot" in res.headers["location"]

        # Malicious open redirect attempt returns 400
        bad_res = await client.get("/r/job_interview?dest=https://malicious-site.com", follow_redirects=False)
        assert bad_res.status_code == 400
        assert "Invalid or unauthorized" in bad_res.json()["detail"]
