import logging
import pytest
import httpx
from unittest.mock import patch
from httpx import AsyncClient, ASGITransport

from backend.app.main import app
from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.marketing.cjn_leads import (
    ALLOWED_CJN_LEADS_URLS,
    clear_submission_cache,
    resolve_cjn_leads_target,
)

_ORIG_ASYNC_POST = httpx.AsyncClient.post


@pytest.fixture(autouse=True)
def _reset_leads_state(monkeypatch):
    clear_submission_cache()
    monkeypatch.setattr(settings, "CJN_LEADS_ENV", "DEV")
    monkeypatch.setattr(settings, "CJN_LEADS_API_URL", None)

    async def _fake_db():
        yield None

    app.dependency_overrides[get_db] = _fake_db
    yield
    app.dependency_overrides.pop(get_db, None)
    clear_submission_cache()


def _mock_httpx_post(status_code=200, json_body=None, side_effect=None):
    captured = {}

    async def _post(self, url, json=None, headers=None, **kwargs):
        if not str(url).startswith("https://"):
            return await _ORIG_ASYNC_POST(self, url, json=json, headers=headers, **kwargs)
        if side_effect:
            raise side_effect
        captured["url"] = url
        captured["json"] = json
        captured["headers"] = headers
        return httpx.Response(status_code=status_code, json=json_body if json_body is not None else {"ok": True})

    return captured, patch.object(httpx.AsyncClient, "post", new=_post)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "lead_type,expected_type,org,role",
    [
        ("employer", "employer", "Acme Corp", "HR Manager"),
        ("college", "college", "ABC Engineering College", "TPO"),
        ("sponsor", "sponsor", "BrandX", "Marketing Head"),
        ("intern", "intern", "State University", "3rd Year CSE Student"),
        ("general", "general", "Local Institute", "Student"),
    ],
)
async def test_all_five_lead_types_dev_mocked(lead_type, expected_type, org, role, caplog):
    caplog.set_level(logging.INFO)
    captured, patcher = _mock_httpx_post(200, {"ok": True})
    payload = {
        "name": "Test User",
        "email": f"user.{expected_type}@example.com",
        "organization": org,
        "role": role,
        "phone": "9876543210",
        "message": f"Testing {expected_type} lead",
        "leadType": lead_type,
        "source": "chatbot",
        "consent": True,
    }
    with patcher:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            res = await client.post("/api/lead", json=payload)

    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "accepted"
    assert data["official_ok"] is True
    assert data["environment"] == "DEV"
    assert data["lead_type"] == expected_type
    assert data["source"] == "chatbot"
    assert data["consent_recorded"] is True

    assert captured["url"] == ALLOWED_CJN_LEADS_URLS["DEV"]
    sent = captured["json"]
    assert sent["source"] == "chatbot"
    assert sent["leadType"] == expected_type
    assert sent["name"] == "Test User"
    assert sent["email"] == f"user.{expected_type}@example.com"
    assert sent["organization"] == org
    assert sent["role"] == role
    assert sent["phone"] == "9876543210"
    assert "utm" not in sent
    assert "hp" not in sent
    assert "elapsedMs" not in sent

    log_text = " ".join(r.getMessage() for r in caplog.records)
    assert "Test User" not in log_text
    assert f"user.{expected_type}@example.com" not in log_text
    assert "9876543210" not in log_text


@pytest.mark.asyncio
async def test_switch_to_test_environment(monkeypatch):
    monkeypatch.setattr(settings, "CJN_LEADS_ENV", "TEST")
    captured, patcher = _mock_httpx_post(200, {"ok": True})
    with patcher:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            res = await client.post(
                "/api/lead",
                json={"name": "TPO Lead", "email": "tpo@college.edu", "leadType": "tpo", "source": "chatbot", "consent": True},
            )
    assert res.status_code == 200
    assert res.json()["environment"] == "TEST"
    assert res.json()["lead_type"] == "college"
    assert captured["url"] == ALLOWED_CJN_LEADS_URLS["TEST"]


@pytest.mark.asyncio
@pytest.mark.parametrize("bad_env,bad_url", [("PROD", None), ("", None), ("STAGING", None), ("DEV", "https://cjnnow.com/api/leads")])
async def test_strict_allowlist_blocks_prod_and_invalid(monkeypatch, bad_env, bad_url):
    monkeypatch.setattr(settings, "CJN_LEADS_ENV", bad_env)
    monkeypatch.setattr(settings, "CJN_LEADS_API_URL", bad_url)
    with pytest.raises(ValueError):
        resolve_cjn_leads_target()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res = await client.post(
            "/api/lead",
            json={"name": "Blocked User", "email": "blocked@example.com", "leadType": "employer", "consent": True},
        )
    assert res.status_code == 500


@pytest.mark.asyncio
async def test_official_api_failure_blocks_success():
    _, patcher = _mock_httpx_post(400, {"error": "Please enter a valid email."})
    with patcher:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            res = await client.post(
                "/api/lead",
                json={"name": "User", "email": "user@example.com", "leadType": "general", "consent": True},
            )
    assert res.status_code == 400
    assert "valid email" in res.json()["detail"].lower()

    _, patcher2 = _mock_httpx_post(200, {"ok": False, "error": "Rejected"})
    with patcher2:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            res2 = await client.post(
                "/api/lead",
                json={"name": "User", "email": "user2@example.com", "leadType": "general", "consent": True},
            )
    assert res2.status_code == 502

    _, patcher3 = _mock_httpx_post(side_effect=httpx.ReadTimeout("timed out"))
    with patcher3:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            res3 = await client.post(
                "/api/lead",
                json={"name": "User", "email": "user3@example.com", "leadType": "general", "consent": True},
            )
    assert res3.status_code == 504


@pytest.mark.asyncio
async def test_duplicate_submission_prevented():
    _, patcher = _mock_httpx_post(200, {"ok": True})
    payload = {"name": "Dup User", "email": "dup@example.com", "organization": "DupOrg", "leadType": "sponsor", "consent": True}
    with patcher:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            r1 = await client.post("/api/lead", json=payload)
            r2 = await client.post("/api/lead", json=payload)
    assert r1.status_code == 200
    assert r2.status_code == 409
