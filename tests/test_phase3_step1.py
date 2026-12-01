from pathlib import Path
from backend.app.core.guardrails import check_input_guardrails
from backend.app.marketing.playbook import playbook
from backend.app.marketing.assessment import score_placement_assessment
from backend.app.marketing.teacher_flow import generate_teacher_pitch
from backend.app.marketing.achievement_check import evaluate_achievements

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_guardrails_cjn_only():
    r3 = check_input_guardrails("will i definitely get a job with 10 lpa salary package?")
    assert not r3.passed
    assert r3.reason == "anti_guarantee"


def test_no_banned_words_in_bridges():
    banned = ["fastest", "best", "guaranteed", "instantly", "proven"]
    for k, val in playbook.bridges.items():
        text = " ".join(val.values()) if isinstance(val, dict) else str(val)
        lower = text.lower()
        for word in banned:
            assert word not in lower, f"Bridge '{k}' contains banned hype word '{word}': {text}"


def test_assessment_plain_text():
    res = score_placement_assessment({"q1_skills": 2, "q2_projects": 2})
    assert "**" not in res["coaching_summary"]
    for s in res["strengths"]:
        assert "**" not in s
    for i in res["improvements"]:
        assert "**" not in i


def test_college_flow_plain_text_no_hype():
    pitch = generate_teacher_pitch({"q1_role": "tpo"})
    for p in pitch["bullets"]:
        assert "**" not in p
        assert "instantly" not in p.lower()


def test_achievement_check_plain_text():
    ach = evaluate_achievements([{"category": "projects", "title": "Chatbot"}])
    assert "**" not in ach["profile_summary"]
