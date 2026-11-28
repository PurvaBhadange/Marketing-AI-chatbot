from typing import Any
from backend.app.core.normalizer import normalize_text

TEACHER_QUESTIONS = [
    {
        "id": "q1_role",
        "question": "What is your primary role at your educational institution?",
        "options": [
            {"id": "teacher", "label": "Teacher / Professor / Faculty"},
            {"id": "hod", "label": "Head of Department (HOD)"},
            {"id": "principal_dean", "label": "Principal / Dean / Director"},
            {"id": "trustee_admin", "label": "Management / Trustee / Campus Administrator"}
        ]
    },
    {
        "id": "q2_institution_type",
        "question": "What type of educational institution do you represent?",
        "options": [
            {"id": "engineering_college", "label": "Engineering & Technology Institute"},
            {"id": "degree_college", "label": "Arts, Science & Commerce College"},
            {"id": "school", "label": "K-12 School / Junior College"},
            {"id": "university", "label": "University / Multi-Campus Group"}
        ]
    },
    {
        "id": "q3_student_count",
        "question": "Approximately how many students are enrolled across your campus?",
        "options": [
            {"id": "under_500", "label": "Under 500 students"},
            {"id": "500_to_2000", "label": "500 to 2,000 students"},
            {"id": "2000_to_5000", "label": "2,000 to 5,000 students"},
            {"id": "5000_plus", "label": "5,000+ students"}
        ]
    }
]


def generate_teacher_pitch(answers: dict[str, str]) -> dict[str, Any]:
    """
    Generates a tailored institutional pitch grounded strictly in validated Smart Cookie company materials.
    Highlights:
    - Multi-tier administration: Cookie Admin -> Group Admin -> School Admin -> Teachers & Students
    - Batch roster upload via Excel
    - Positive teacher-student recognition & ThankQ points
    - Permanent verifiable achievement records
    """
    role = answers.get("q1_role", "teacher")
    inst_type = answers.get("q2_institution_type", "engineering_college")
    student_count = answers.get("q3_student_count", "500_to_2000")

    role_titles = {
        "teacher": "Educator & Mentor",
        "hod": "Department Leader",
        "principal_dean": "Institutional Leader",
        "trustee_admin": "Campus Administrator"
    }
    role_label = role_titles.get(role, "Educator")

    pitch_bullets = [
        "Reward Student Effort: Teachers can award Green Points to recognize academic excellence, sports, positive behavior, and community initiatives.",
        "Receive Student Gratitude: Students can thank faculty with Blue Points (ThankQ points) for dedication, mentorship, and guidance.",
        "Structured Roster Management: School Admins upload student, teacher, and subject master data directly via standard Excel spreadsheets into the platform.",
        "Hierarchical Multi-Campus Governance: Supports multi-school clusters through Group Admin and School Admin access tiers.",
        "Verifiable Achievement Records: All achievements and soft rewards can be permanently tracked and verified by employers using the student's Member ID."
    ]

    executive_summary = normalize_text(
        f"Smart Cookie provides an end-to-end positive reinforcement ecosystem tailored for {role_label}s. "
        f"By introducing gamified reward points and peer gratitude into your campus of {student_count.replace('_', ' ')} students, "
        f"your institution can boost classroom engagement, celebrate faculty dedication, and provide students with verifiable career portfolios."
    )

    return {
        "executive_summary": executive_summary,
        "role_addressed": role_label,
        "key_pillars": [normalize_text(p) for p in pitch_bullets],
        "call_to_action": "Request an Institutional Walkthrough & Demonstration",
        "cta_id": "teacher_lead",
        "disclaimer": "According to Smart Cookie's company materials, institutional deployments are configured via school administrative setup on https://smartcookie.in/."
    }
