from typing import Any
from backend.app.core.normalizer import normalize_text

ACHIEVEMENT_CATEGORIES = {
    "academics": {
        "label": "Academic Excellence",
        "description": "High grades, class test honors, hackathons, or subject-level distinctions.",
        "base_points": 100,
        "badge": "Academic Scholar Badge"
    },
    "sports": {
        "label": "Sports & Athletics",
        "description": "College sports teams, inter-university tournaments, or fitness events.",
        "base_points": 100,
        "badge": "Athletic Excellence Trophy"
    },
    "arts": {
        "label": "Arts & Creative Design",
        "description": "Graphic design, painting, drama, music, debate, or cultural festivals.",
        "base_points": 75,
        "badge": "Creative Talent Medal"
    },
    "community": {
        "label": "Community Service & Social Impact",
        "description": "NSS drives, volunteering, blood donation, environmental initiatives.",
        "base_points": 125,
        "badge": "Community Leadership Crown"
    },
    "projects": {
        "label": "Technical Projects & Internships",
        "description": "Software applications, capstone projects, research publications, or internships.",
        "base_points": 150,
        "badge": "Innovator & Builder Pin"
    },
    "leadership": {
        "label": "Student Leadership & Club Roles",
        "description": "Club lead, student council representative, or conference coordinator.",
        "base_points": 125,
        "badge": "Campus Leader Star"
    }
}

VALIDATION_DISCLAIMER = (
    "Disclaimer: This is an exploratory simulation. The chatbot does not award real points. "
    "According to Smart Cookie's company materials, reward points are officially awarded by registered "
    "school and college teachers on https://smartcookie.in/."
)


def evaluate_achievements(achievements: list[dict[str, str]]) -> dict[str, Any]:
    """
    Evaluates up to 3 achievements submitted by a student.
    Returns:
    - Estimated Green Points / Reward Points
    - Soft Rewards (digital trophies/badges from company write-up)
    - Achievement Profile Summary
    - Non-negotiable grounding disclaimer
    """
    cleaned_items = achievements[:3]
    total_estimated_points = 0
    earned_badges = []
    category_summary = []

    for item in cleaned_items:
        cat_key = item.get("category", "projects").lower()
        cfg = ACHIEVEMENT_CATEGORIES.get(cat_key, ACHIEVEMENT_CATEGORIES["projects"])
        title = item.get("title", "Achievement")

        points = cfg["base_points"]
        total_estimated_points += points
        earned_badges.append(cfg["badge"])
        category_summary.append({
            "title": title,
            "category": cfg["label"],
            "estimated_green_points": points,
            "soft_reward": cfg["badge"]
        })

    if not category_summary:
        total_estimated_points = 50
        earned_badges = ["Participation Star"]
        category_summary.append({
            "title": "Initial Campus Participation",
            "category": "General Participation",
            "estimated_green_points": 50,
            "soft_reward": "Participation Star"
        })

    profile_summary = normalize_text(
        f"Based on your {len(category_summary)} shared achievement(s), you have an estimated recognition "
        f"potential of {total_estimated_points} Green Points (Reward Points) and qualification for "
        f"{len(earned_badges)} Soft Rewards on Smart Cookie."
    )

    return {
        "total_estimated_points": total_estimated_points,
        "point_type": "Green Points (Reward Points)",
        "soft_rewards": earned_badges,
        "achievements_breakdown": category_summary,
        "profile_summary": profile_summary,
        "disclaimer": normalize_text(VALIDATION_DISCLAIMER)
    }
