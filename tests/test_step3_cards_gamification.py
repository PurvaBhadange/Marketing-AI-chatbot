import os
import pytest
import httpx
from PIL import Image

from backend.app.main import app
from backend.app.marketing.share_card import generate_share_card
from backend.app.marketing.gamification import (
    get_daily_challenge, calculate_streak
)
from backend.app.reports.funnel import generate_funnel_report


def test_share_card_generation(tmp_path):
    res = generate_share_card(
        nickname="Candidate Alex",
        score=92,
        badge="Placement Star Scholar",
        output_dir=str(tmp_path)
    )

    assert "card_id" in res
    assert res["nickname"] == "Candidate Alex"
    assert res["score"] == 92
    assert "CJN-CANDIDATE-92" in res["invite_code"] or "CJN-" in res["invite_code"]
    assert "utm_source=chatbot" in res["invite_url"]
    assert "utm_campaign=share" in res["invite_url"]

    # Verify physical PNG image properties
    img_path = res["card_path"]
    assert os.path.exists(img_path)
    assert os.path.getsize(img_path) > 1000  # Non-trivial PNG file size

    with Image.open(img_path) as img:
        assert img.size == (1200, 630)
        assert img.format == "PNG"


def test_gamification_streaks_and_daily():
    # 1. Daily challenge retrieval
    challenge = get_daily_challenge("2026-11-30")  # Monday
    assert challenge["day_name"] == "Monday"
    assert len(challenge["options"]) == 4
    assert len(challenge["tip"]) > 0

    # 2. Consecutive day progression: 2026-11-28 to 2026-11-29
    new_streak, inc = calculate_streak("2026-11-28", "2026-11-29")
    assert new_streak == 2
    assert inc is True

    # 3. Same day activity: 2026-11-29 to 2026-11-29
    same_streak, same_inc = calculate_streak("2026-11-29", "2026-11-29")
    assert same_streak == 1
    assert same_inc is False

    # 4. Broken streak: 2026-11-20 to 2026-11-29
    reset_streak, reset_inc = calculate_streak("2026-11-20", "2026-11-29")
    assert reset_streak == 1
    assert reset_inc is True


@pytest.mark.asyncio
async def test_funnel_report_synthetic_generation(tmp_path):
    md_path = str(tmp_path / "funnel_test.md")
    json_path = str(tmp_path / "funnel_test.json")

    metrics = await generate_funnel_report(demo_seed=True, output_md=md_path, output_json=json_path)

    assert metrics["is_demo"] is True
    assert metrics["total_sessions"] == 240
    assert metrics["candidate_funnel"]["conversion_rate_pct"] > 0
    assert metrics["college_funnel"]["conversion_rate_pct"] > 0
    assert metrics["employer_funnel"]["conversion_rate_pct"] > 0

    assert os.path.exists(md_path)
    assert os.path.exists(json_path)

    with open(md_path, "r", encoding="utf-8") as f:
        md_text = f.read()
        assert "CJN Conversion Funnel Report" in md_text
        assert "Candidate Funnel" in md_text


@pytest.mark.asyncio
async def test_step3_api_endpoints():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        session = (await client.post("/api/session", json={})).json()
        # 1. Share card generation endpoint
        card_res = await client.post(
            "/api/card/generate",
            json={
                "session_id": session["session_id"],
                "nickname": "Candidate B.",
                "score": 85,
                "badge": "Placement Ace"
            }
        )
        assert card_res.status_code == 200
        card_data = card_res.json()
        assert "card_url" in card_data
        assert "invite_code" in card_data
        assert "invite_url" in card_data
        assert card_data["score"] == 85

        # 2. Daily gamification drill endpoint
        daily_res = await client.get("/api/gamification/daily?date=2026-11-28")
        assert daily_res.status_code == 200
        daily_data = daily_res.json()
        assert "question" in daily_data
        assert "options" in daily_data

        # 3. Gamification activity logging endpoint
        act_res = await client.post(
            "/api/gamification/activity",
            json={
                "session_id": session["session_id"],
                "user_date": "2026-11-28",
                "activity_type": "daily_drill"
            }
        )
        assert act_res.status_code == 200
        act_data = act_res.json()
        assert act_data["streak_days"] >= 1
        assert act_data["points"] >= 20
        assert "Day 1 Explorer" in act_data["badges"]
