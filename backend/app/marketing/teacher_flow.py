"""CJN College/TPO 3-Question Path & Employer Path Plan Generators."""

from typing import Any
from backend.app.core.normalizer import normalize_text

COLLEGE_QUESTIONS = [
    {
        "id": "q1_role",
        "question": "What is your role at your college?",
        "options": [
            {"id": "tpo", "label": "Training & Placement Officer (TPO)"},
            {"id": "faculty", "label": "Faculty / Placement Coordinator"},
            {"id": "hod", "label": "Head of Department (HOD)"},
            {"id": "principal_admin", "label": "Principal / Dean / Management"},
        ],
    },
    {
        "id": "q2_college_type",
        "question": "What type of college or institute do you represent?",
        "options": [
            {"id": "engineering", "label": "Engineering & Technology College"},
            {"id": "degree", "label": "Arts, Science & Commerce College"},
            {"id": "management", "label": "Management / Professional Institute"},
            {"id": "university", "label": "University / Multi-Campus Group"},
        ],
    },
    {
        "id": "q3_focus",
        "question": "What is your primary placement focus on CJN?",
        "options": [
            {"id": "stand_out", "label": "Help our college stand out to employers"},
            {"id": "campus_drives", "label": "Run campus drives & track placements"},
            {"id": "student_prep", "label": "Stream custom shows & alumni mentoring"},
            {"id": "all_in_one", "label": "Keep student data in one place & reach recruiters"},
        ],
    },
]

# Backward-compat alias for existing endpoint imports
TEACHER_QUESTIONS = COLLEGE_QUESTIONS


def generate_teacher_pitch(answers: dict[str, str]) -> dict[str, Any]:
    """
    Generates a CJN College & TPO plan grounded strictly in cjn_master_knowledge.md:
    College Infomercial, TPO Showcase, custom shows, student data in one place, and drives.
    """
    role = answers.get("q1_role", "tpo")
    focus = answers.get("q3_focus", "stand_out")

    role_labels = {
        "tpo": "Training & Placement Officer",
        "faculty": "Faculty Coordinator",
        "hod": "Department Leader",
        "principal_admin": "Campus Leader",
    }
    role_label = role_labels.get(role, "College Representative")

    bullets = [
        "College Infomercial: Introduce your departments, labs, students, and technologies to employers.",
        "TPO Showcase: Explain how your college prepares students through aptitude classes, training, webinars, and planned training so your college stands out among many colleges.",
        "Custom Shows: Create and upload your own college shows to play on CJN.",
        "Student Data & Drives: Keep all student data in one place, maintain an employer roster, run campus drives end to end, and track placements.",
        "Remote GDs & Alumni Mentoring: Let students stream group discussions from home or college while alumni mentor students.",
    ]

    if focus == "campus_drives":
        headline = f"CJN Campus Drives & Placement Office Plan for {role_label}"
    elif focus == "student_prep":
        headline = f"CJN Custom Shows & Mentoring Plan for {role_label}"
    else:
        headline = f"CJN College Visibility & Placement Plan for {role_label}"

    return {
        "title": headline,
        "summary": normalize_text(
            "CJN helps your college stand out to employers in video, keep student data in one place, and run campus drives."
        ),
        "bullets": [normalize_text(b) for b in bullets],
        "cta_label": "Ask the CJN team",
        "lead_type": "college",
        "bridge": "Submit the college enquiry form to connect with the CJN team about onboarding your college.",
        "role_addressed": role_label,
        "executive_summary": normalize_text(
            "CJN helps your college stand out to employers in video, keep student data in one place, and run campus drives."
        ),
        "key_pillars": [normalize_text(b) for b in bullets],
        "call_to_action": "Ask the CJN team",
        "cta_id": "college_enquiry",
        "disclaimer": "College onboarding steps and pricing are confirmed directly by the CJN team.",
    }


def generate_employer_plan() -> dict[str, Any]:
    """Employer path overview grounded strictly in cjn_master_knowledge.md."""
    return {
        "title": "CJN Employer Video Hiring Plan",
        "bullets": [
            "Company Infomercial: Introduce your company, background, vacancies, vision, and mission.",
            "CJN Video Job Shows: Turn job descriptions into videos with QR codes leading candidates to interviews, assessments, or training.",
            "Video Resumes & Remote GDs: Watch student video resumes and proctored group discussions live or recorded from your cabin.",
            "Shark Tank for Placement & Offers: Judge live candidate pitches and make offers based on performance.",
        ],
        "cta_label": "Ask the CJN team",
        "lead_type": "employer",
        "bridge": "Submit the employer enquiry form to talk to the CJN team about hiring on CJN.",
    }
