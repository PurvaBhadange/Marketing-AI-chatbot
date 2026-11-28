from typing import Any
from backend.app.core.normalizer import normalize_text

ASSESSMENT_QUESTIONS = [
    {
        "id": "q1_skills",
        "category": "skills",
        "question": "How comfortable are you solving problems in your core technical domain?",
        "options": [
            {"value": 0, "label": "Beginner, still learning basics"},
            {"value": 1, "label": "Familiar with coursework fundamentals"},
            {"value": 2, "label": "Can independently build functional projects"},
            {"value": 3, "label": "Highly confident solving complex challenges"}
        ]
    },
    {
        "id": "q2_projects",
        "category": "skills",
        "question": "How many hands-on academic or personal projects have you built?",
        "options": [
            {"value": 0, "label": "No practical projects yet"},
            {"value": 1, "label": "One standard academic project"},
            {"value": 2, "label": "2-3 solid end-to-end projects"},
            {"value": 3, "label": "Multiple deployed or open-source projects"}
        ]
    },
    {
        "id": "q3_resume_status",
        "category": "resume",
        "question": "What is the current status of your resume?",
        "options": [
            {"value": 0, "label": "No formal resume created yet"},
            {"value": 1, "label": "Rough draft with coursework listed"},
            {"value": 2, "label": "Structured single-page resume with project highlights"},
            {"value": 3, "label": "Professionally formatted and reviewed by industry mentors"}
        ]
    },
    {
        "id": "q4_resume_ats",
        "category": "resume",
        "question": "Have you tested your resume for ATS keyword alignment and readability?",
        "options": [
            {"value": 0, "label": "Not familiar with ATS scanners"},
            {"value": 1, "label": "Know what it is, but have not tested"},
            {"value": 2, "label": "Used basic online checkers to optimize format"},
            {"value": 3, "label": "Fully aligned with target job descriptions and keywords"}
        ]
    },
    {
        "id": "q5_mock_interviews",
        "category": "interview",
        "question": "How many mock interviews (technical or HR) have you practiced?",
        "options": [
            {"value": 0, "label": "Zero mock interviews so far"},
            {"value": 1, "label": "Practiced once or twice informally"},
            {"value": 2, "label": "3 to 5 structured practice sessions"},
            {"value": 3, "label": "Extensive practice with regular feedback"}
        ]
    },
    {
        "id": "q6_star_method",
        "category": "interview",
        "question": "How confident are you answering behavioral questions using the STAR method?",
        "options": [
            {"value": 0, "label": "Not sure how to structure behavioral answers"},
            {"value": 1, "label": "Familiar with the concept, but freeze during questions"},
            {"value": 2, "label": "Have 2-3 prepared stories structured around STAR"},
            {"value": 3, "label": "Comfortable articulating impact and leadership naturally"}
        ]
    },
    {
        "id": "q7_company_research",
        "category": "placement",
        "question": "How thoroughly do you research target companies and employer culture?",
        "options": [
            {"value": 0, "label": "Apply broadly without company-specific research"},
            {"value": 1, "label": "Quick glance at website before the interview"},
            {"value": 2, "label": "Research business models and required competencies"},
            {"value": 3, "label": "Analyze team culture, recent launches, and technology stack"}
        ]
    },
    {
        "id": "q8_group_discussion",
        "category": "placement",
        "question": "How comfortable are you in group discussions or articulate presentations?",
        "options": [
            {"value": 0, "label": "Very hesitant to speak in groups"},
            {"value": 1, "label": "Speak only when prompted by evaluators"},
            {"value": 2, "label": "Contribute logical points and listen actively"},
            {"value": 3, "label": "Lead group consensus and structure discussions constructively"}
        ]
    },
    {
        "id": "q9_timeline",
        "category": "placement",
        "question": "What is your placement or hiring timeline?",
        "options": [
            {"value": 0, "label": "Just exploring, not active currently"},
            {"value": 1, "label": "Targeting drives in the next 6-12 months"},
            {"value": 2, "label": "Actively preparing for drives in 1-3 months"},
            {"value": 3, "label": "Actively attending hiring drives right now"}
        ]
    }
]

def score_placement_assessment(answers: dict[str, int]) -> dict[str, Any]:
    """
    Pure Python deterministic scoring engine.
    Computes 0-100 score, category breakdowns, weakest area, 2 strengths, 3 improvements.
    """
    total_raw = 0
    max_raw = len(ASSESSMENT_QUESTIONS) * 3  # 27 points

    categories: dict[str, dict[str, int]] = {
        "skills": {"score": 0, "max": 6},
        "resume": {"score": 0, "max": 6},
        "interview": {"score": 0, "max": 6},
        "placement": {"score": 0, "max": 9}
    }

    for q in ASSESSMENT_QUESTIONS:
        qid = q["id"]
        cat = q["category"]
        val = int(answers.get(qid, 0))
        val = max(0, min(3, val))
        total_raw += val
        categories[cat]["score"] += val

    # Overall normalized score (0 - 100)
    final_score = int(round((total_raw / max_raw) * 100.0))

    # Calculate percentage per category
    pcts = {}
    for cat, data in categories.items():
        pcts[cat] = data["score"] / data["max"]

    # Weakest area
    weakest_area = min(pcts.keys(), key=lambda k: pcts[k])

    # Strengths (top 2 scoring areas)
    sorted_areas = sorted(pcts.keys(), key=lambda k: pcts[k], reverse=True)
    strengths_map = {
        "skills": "Demonstrates solid technical foundations and practical project initiative.",
        "resume": "Maintains an organized resume draft with clear project descriptions.",
        "interview": "Possesses clear conversational clarity and familiarity with behavioral frameworks.",
        "placement": "Proactive job market awareness and disciplined corporate research."
    }
    strengths = [strengths_map[sorted_areas[0]], strengths_map[sorted_areas[1]]]

    # Improvements (3 targeted recommendations)
    improvement_catalog = {
        "interview": [
            "Practice simulated mock interview questions with instant AI feedback to boost confidence.",
            "Structure your college and project examples using the STAR method (Situation, Task, Action, Result).",
            "Refine concise 60-second introductions tailored to hiring panels."
        ],
        "resume": [
            "Upload your draft to CJN's Resume Lab to check ATS keyword alignment.",
            "Quantify project outcomes with measurable metrics (e.g. users served, latency reduced).",
            "Ensure technical skills are categorized cleanly by languages, frameworks, and developer tools."
        ],
        "skills": [
            "Build at least one end-to-end full stack or domain-specific project showcasing system design.",
            "Participate in employability workshops to learn in-demand industry workflows.",
            "Document your problem-solving approaches clearly on GitHub or in project portfolios."
        ],
        "placement": [
            "Watch candidate screening formats like CJN's Talent Idol and Career Tank to understand employer expectations.",
            "Engage in structured peer group discussions to practice articulating complex opinions constructively.",
            "Research target company cultures and technology stacks before submitting applications."
        ]
    }
    improvements = improvement_catalog.get(weakest_area, improvement_catalog["interview"])

    # Next step guidance
    next_step_map = {
        "interview": "Focus on interactive mock interview sessions to build articulation confidence.",
        "resume": "Optimize your resume format in CJN's Resume Lab before submitting applications.",
        "skills": "Explore CJN career workshops to build in-demand domain competencies.",
        "placement": "Explore CJN video job shows and employer talent showcases to connect with hiring teams."
    }
    next_step = next_step_map.get(weakest_area, next_step_map["interview"])

    coaching_summary = normalize_text(
        f"You scored {final_score}/100 on the Placement Readiness Assessment. "
        f"Your strongest area is {sorted_areas[0].title()}, while your greatest opportunity for quick improvement is {weakest_area.title()}. "
        f"{next_step}"
    )

    return {
        "score": final_score,
        "weakest_area": weakest_area,
        "strengths": [normalize_text(s) for s in strengths],
        "improvements": [normalize_text(i) for i in improvements],
        "next_step": normalize_text(next_step),
        "coaching_summary": coaching_summary
    }
