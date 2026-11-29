import pytest
import httpx
from fastapi import HTTPException
from backend.app.main import app
from backend.app.marketing.assessment import score_placement_assessment
from backend.app.marketing.challenges import score_aptitude_challenge, _deterministic_interview_scoring
from backend.app.marketing.achievement_check import evaluate_achievements, VALIDATION_DISCLAIMER
from backend.app.marketing.teacher_flow import generate_teacher_pitch
from backend.app.marketing.lead_scoring import compute_lead_score_and_temperature, validate_lead_consent


def test_placement_assessment_scoring():
    # Test boundary: All minimum answers (0)
    zero_answers = {f"q{i}": 0 for i in range(1, 10)}
    res_zero = score_placement_assessment(zero_answers)
    assert res_zero["score"] == 0
    assert len(res_zero["strengths"]) == 2
    assert len(res_zero["improvements"]) == 3
    assert "0/100" in res_zero["coaching_summary"]

    # Test boundary: All maximum answers (3) -> 27/27 = 100%
    max_answers = {
        "q1_skills": 3, "q2_projects": 3,
        "q3_resume_status": 3, "q4_resume_ats": 3,
        "q5_mock_interviews": 3, "q6_star_method": 3,
        "q7_company_research": 3, "q8_group_discussion": 3, "q9_timeline": 3
    }
    res_max = score_placement_assessment(max_answers)
    assert res_max["score"] == 100
    assert "100/100" in res_max["coaching_summary"]

    # Test realistic mixed answers
    mixed_answers = {
        "q1_skills": 2, "q2_projects": 2,  # 4/6
        "q3_resume_status": 1, "q4_resume_ats": 0,  # 1/6 (weakest)
        "q5_mock_interviews": 2, "q6_star_method": 1,  # 3/6
        "q7_company_research": 2, "q8_group_discussion": 2, "q9_timeline": 2  # 6/9
    }
    res_mixed = score_placement_assessment(mixed_answers)
    # Total = 4 + 1 + 3 + 6 = 14 / 27 = 51.85% -> 52%
    assert res_mixed["score"] == 52
    assert res_mixed["weakest_area"] == "resume"
    assert "resume" in res_mixed["improvements"][0].lower() or "cjn" in res_mixed["improvements"][0].lower()


def test_aptitude_challenge_scoring():
    # Correct answer for apt_1 is 'B' (72 km/h)
    correct_res = score_aptitude_challenge("apt_1", "B")
    assert correct_res["is_correct"] is True
    assert correct_res["score"] == 100
    assert "72 km/h" in correct_res["feedback"]

    # Case-insensitive or option text match
    text_res = score_aptitude_challenge("apt_1", "72 km/h")
    assert text_res["is_correct"] is True
    assert text_res["score"] == 100

    # Incorrect answer
    wrong_res = score_aptitude_challenge("apt_1", "A")
    assert wrong_res["is_correct"] is False
    assert wrong_res["score"] == 0
    assert "The correct answer is (B)" in wrong_res["feedback"]


def test_interview_scoring_fallback():
    # Very short answer
    short_res = _deterministic_interview_scoring("I fixed the bug.", 4)
    assert short_res["score"] <= 60
    assert "STAR" in short_res["tip"]

    # Detailed STAR answer
    detailed_text = (
        "During my final year project, our team faced a severe database deadlock before the submission deadline. "
        "As the backend lead, I researched connection pooling, met with my teammates to redesign our queries, "
        "and implemented async transactions. As a result, the deadlock was completely resolved and we completed "
        "our project ahead of schedule."
    )
    detailed_res = _deterministic_interview_scoring(detailed_text, len(detailed_text.split()))
    assert detailed_res["score"] >= 75
    assert "ownership" in detailed_res["feedback"].lower()


def test_achievement_check_evaluation():
    achievements = [
        {"title": "Built AI Chatbot Project", "category": "projects"},
        {"title": "Winner Inter-college Hackathon", "category": "academics"}
    ]
    res = evaluate_achievements(achievements)
    assert res["total_estimated_points"] == 250  # 150 (projects) + 100 (academics)
    assert len(res["soft_rewards"]) == 2
    assert "Green Points" in res["point_type"]
    assert VALIDATION_DISCLAIMER in res["disclaimer"]


def test_teacher_flow_pitch_generation():
    answers = {
        "q1_role": "hod",
        "q2_institution_type": "engineering_college",
        "q3_student_count": "500_to_2000"
    }
    res = generate_teacher_pitch(answers)
    assert res["role_addressed"] == "Department Leader"
    assert len(res["key_pillars"]) == 5
    assert any("ThankQ points" in p for p in res["key_pillars"])
    assert res["cta_id"] == "teacher_lead"


def test_lead_scoring_and_temperature():
    # High-intent institutional lead
    teacher_lead = {
        "path": "teacher",
        "is_institution": True,
        "phone": "+91 9876543210",
        "role": "HOD Computer Science",
        "college": "Pune Engineering College"
    }
    score, temp = compute_lead_score_and_temperature(teacher_lead)
    assert score >= 60
    assert temp == "hot"

    # Minimal cold student lead
    student_lead = {
        "path": "job",
        "is_institution": False
    }
    cold_score, cold_temp = compute_lead_score_and_temperature(student_lead)
    assert cold_score < 30
    assert cold_temp == "cold"


def test_lead_consent_validation():
    # Valid consent
    assert validate_lead_consent(True) is True

    # Missing or false consent must raise HTTP 400
    with pytest.raises(HTTPException) as exc_info:
        validate_lead_consent(False)
    assert exc_info.value.status_code == 400
    assert "DPDP" in exc_info.value.detail


@pytest.mark.asyncio
async def test_step2_api_endpoints():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        # 1. Assessment submission endpoint
        ass_res = await client.post(
            "/api/assessment/submit",
            json={
                "session_id": "test-session-step2",
                "path": "job",
                "answers": {"q1_skills": 2, "q2_projects": 2, "q3_resume_status": 1}
            }
        )
        assert ass_res.status_code == 200
        ass_data = ass_res.json()
        assert "score" in ass_data
        assert "weakest_area" in ass_data
        assert "bridge" in ass_data
        assert "cta" in ass_data
        assert "/r/" in ass_data["cta"]["url"]

        # 2. Challenge submission endpoint (Aptitude)
        chal_res = await client.post(
            "/api/challenge/submit",
            json={
                "session_id": "test-session-step2",
                "challenge_type": "aptitude",
                "question_id": "apt_1",
                "answer": "B"
            }
        )
        assert chal_res.status_code == 200
        chal_data = chal_res.json()
        assert chal_data["is_correct"] is True
        assert chal_data["score"] == 100
        assert "cta" in chal_data

        # 3. Achievement check endpoint
        ach_res = await client.post(
            "/api/achievement-check",
            json={
                "session_id": "test-session-step2",
                "achievements": [{"title": "Cricket Captain", "category": "sports"}]
            }
        )
        assert ach_res.status_code == 200
        ach_data = ach_res.json()
        assert ach_data["total_estimated_points"] == 100
        assert "Smart Cookie" in ach_data["disclaimer"]

        # 4. Teacher flow endpoint
        tf_res = await client.post(
            "/api/teacher-flow",
            json={
                "session_id": "test-session-step2",
                "answers": {"q1_role": "teacher", "q2_institution_type": "school", "q3_student_count": "under_500"}
            }
        )
        assert tf_res.status_code == 200
        tf_data = tf_res.json()
        assert "executive_summary" in tf_data
        assert tf_data["cta_id"] == "teacher_lead"

        # 5. Lead endpoint rejecting without consent
        lead_no_consent = await client.post(
            "/api/lead",
            json={
                "session_id": "test-session-step2",
                "name": "Test Candidate",
                "email": "candidate@example.com",
                "consent": False
            }
        )
        assert lead_no_consent.status_code == 400

        # 6. Lead endpoint with valid consent
        lead_valid = await client.post(
            "/api/lead",
            json={
                "session_id": "test-session-step2",
                "name": "Test Candidate",
                "email": "candidate@example.com",
                "phone": "+91 9999988888",
                "role": "Student",
                "college": "Pune University",
                "consent": True
            }
        )
        assert lead_valid.status_code == 200
        lead_data = lead_valid.json()
        assert lead_data["status"] == "received"
        assert lead_data["consent_recorded"] is True
        assert lead_data["temperature"] in ["hot", "warm", "cold"]

        # 7. DPDP Data Deletion endpoint
        del_res = await client.request(
            "DELETE",
            "/api/data",
            json={"session_id": "test-session-step2"}
        )
        assert del_res.status_code == 200
        del_data = del_res.json()
        assert del_data["status"] == "success"
