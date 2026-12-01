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
    assert "A" in playbook.opening["variants"]
    assert "B" in playbook.opening["variants"]
    assert len(playbook.opening["buttons"]) == 4


def test_response_composer_reply_contract():
    res = compose_response(
        answer="Continuous Job Network offers AI Interview practice.",
        path="candidate",
        interest="placement",
        variant="A",
        session_id="test-session-123"
    )
    assert res["answer"] == "Continuous Job Network offers AI Interview practice."
    assert res["bridge"] is not None
    assert res["cta"] is not None
    assert res["cta"]["id"] == "candidate_signup"
    assert "/r/candidate_signup" in res["cta"]["url"]
    assert len(res["buttons"]) == 1


def test_response_composer_two_declines_stop_rule():
    res = compose_response(
        answer="Here is the information you requested.",
        path="candidate",
        interest="placement",
        variant="A",
        declines_count=2
    )
    assert res["bridge"] is None
    assert res["cta"] is None
    assert len(res["buttons"]) == 0


def test_redirect_allow_list_security():
    assert is_allowed_destination("https://cjnnow.com/")
    assert is_allowed_destination("https://cjnnow.com/candidate-login")
    assert not is_allowed_destination("https://evil-site.com/steal-data")
    assert not is_allowed_destination("https://google.com/")
    assert not is_allowed_destination("javascript:alert(1)")


def test_utm_parameters_injection():
    url = "https://cjnnow.com/candidate-login"
    tagged = append_utm_parameters(url, path="candidate", variant="B")
    assert "utm_source=chatbot" in tagged
    assert "utm_medium=widget" in tagged
    assert "utm_campaign=candidate" in tagged
    assert "utm_content=B" in tagged


@pytest.mark.asyncio
async def test_redirect_endpoint_execution():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        res = await client.get("/r/candidate_signup?variant=A&path=candidate", follow_redirects=False)
        assert res.status_code == 307
        assert "cjnnow.com" in res.headers["location"]

        bad_res = await client.get("/r/candidate_signup?dest=https://malicious-site.com", follow_redirects=False)
        assert bad_res.status_code == 400
