import re
from typing import Any

ACTION_VERBS = {
    "developed", "built", "engineered", "designed", "implemented", "deployed",
    "optimized", "automated", "created", "analyzed", "managed", "led", "configured",
    "integrated", "achieved", "reduced", "increased", "delivered", "researched", "tested"
}

STANDARD_SECTIONS = [
    ("education", [r"\beducation\b", r"\bacademics?\b", r"\buniversity\b", r"\bcollege\b", r"\bdegree\b"]),
    ("experience_or_projects", [r"\bexperience\b", r"\bprojects?\b", r"\bwork\s*history\b", r"\binternships?\b"]),
    ("skills", [r"\bskills?\b", r"\btechnologies\b", r"\btechnical\s*skills\b", r"\btools\b"]),
    ("achievements_or_certs", [r"\bachievements?\b", r"\bcertifications?\b", r"\bawards?\b", r"\bextracurricular\b"])
]

def score_resume_quick_check(resume_text: str) -> dict[str, Any]:
    """
    Module M-B: Resume Quick Check.
    Evaluates up to 4000 characters against a deterministic code rubric.
    DPDP Compliance: ZERO text storage. Input text is never persisted or logged.
    Returns plain-text feedback without raw markdown.
    """
    if not resume_text or not resume_text.strip():
        return {
            "score": 0,
            "level": "Incomplete",
            "strengths": [],
            "improvements": ["Please provide your resume text (up to 4000 characters) for evaluation."],
            "cta_id": "job_resume",
            "bridge": "Upload and manage your full resume in CJN Resume Lab."
        }

    clean_text = resume_text.strip()
    if len(clean_text) > 4000:
        clean_text = clean_text[:4000]

    words = re.findall(r"\b[A-Za-z0-9+#.-]+\b", clean_text.lower())
    total_words = len(words)
    score = 40  # Baseline score

    strengths = []
    improvements = []

    # 1. Contact information check (+15 pts)
    has_email = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", clean_text))
    has_phone = bool(re.search(r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}|\b\d{10}\b", clean_text))
    has_linkedin_or_github = bool(re.search(r"\b(linkedin|github)\.com\b", clean_text, re.I))

    contact_pts = 0
    if has_email:
        contact_pts += 5
    if has_phone:
        contact_pts += 5
    if has_linkedin_or_github:
        contact_pts += 5

    score += contact_pts
    if contact_pts >= 10:
        strengths.append("Clear contact coordinates identified (email/phone/professional profile).")
    else:
        improvements.append("Ensure your professional email, phone number, and LinkedIn/GitHub links are clearly visible at the top.")

    # 2. Section Headings (+20 pts)
    found_sections = []
    for sec_name, sec_patterns in STANDARD_SECTIONS:
        if any(re.search(p, clean_text, re.I) for p in sec_patterns):
            found_sections.append(sec_name)

    section_pts = len(found_sections) * 5
    score += section_pts
    if len(found_sections) >= 3:
        strengths.append(f"Standard core resume sections detected ({len(found_sections)} of 4 recommended headings).")
    else:
        improvements.append("Organize your resume with distinct headings: Education, Projects/Experience, Technical Skills, and Achievements.")

    # 3. Action Verbs (+15 pts)
    found_verbs = [v for v in ACTION_VERBS if v in words]
    verb_count = len(found_verbs)
    if verb_count >= 5:
        score += 15
        strengths.append(f"Strong action-oriented language utilized ({verb_count} distinct action verbs detected).")
    elif verb_count >= 2:
        score += 8
        improvements.append("Start your bullet points with strong past-tense action verbs (e.g., Developed, Optimized, Engineered, Delivered).")
    else:
        improvements.append("Replace passive descriptions with direct action verbs to emphasize your personal contributions.")

    # 4. Quantifiable Metrics & Numbers (+10 pts)
    numbers_and_metrics = re.findall(r"\b\d+(?:%|\+?|\s*(?:ms|users|clients|stars|x|k|lpa))\b", clean_text, re.I)
    if len(numbers_and_metrics) >= 3:
        score += 10
        strengths.append(f"Measurable achievements included ({len(numbers_and_metrics)} quantifiable metrics found).")
    elif len(numbers_and_metrics) >= 1:
        score += 5
        improvements.append("Add more numbers to quantify your impact (for example, percentage speedups, user counts, or test scores).")
    else:
        improvements.append("Include numerical metrics to substantiate your claims (e.g., 'reduced load time by 30%', 'served 500+ users').")

    # Final score clamping
    score = min(100, max(15, score))

    if score >= 75:
        level = "Strong Placement Profile"
    elif score >= 50:
        level = "Solid Foundation"
    else:
        level = "Needs Refinement"

    # Limit to top 3
    final_strengths = strengths[:3]
    final_improvements = improvements[:3]

    return {
        "score": score,
        "level": level,
        "word_count": total_words,
        "strengths": final_strengths,
        "improvements": final_improvements,
        "cta_id": "job_resume",
        "bridge": "Upload your resume to CJN Resume Lab to make it visible to recruiters and access interview preparation tools."
    }
