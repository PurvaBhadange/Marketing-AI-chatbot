from typing import Any
from backend.app.core.config import settings

def generate_personal_plan(profile: dict[str, Any]) -> dict[str, Any]:
    """
    Personal Guide: Generates a 3-step action plan, 2 personalized CTAs,
    and a copyable share text based on the user's role and immediate goal.
    Plain-text output without raw markdown symbols.
    """
    role = profile.get("role", "student").lower()
    goal = profile.get("goal", "career").lower()
    year = profile.get("year", "final year").lower()

    if "teacher" in role or "faculty" in role:
        plan_title = "Teacher Recognition and Mentorship Plan"
        step1 = "Register your faculty account at smartcookie.in to view your school's teacher dashboard."
        step2 = "Distribute Green Points to acknowledge student excellence in academics, sports, and class participation."
        step3 = "Receive ThankQ Blue Points from students and parents for your mentorship."
        cta1_title = "Explore Smart Cookie for Teachers"
        cta1_url = settings.SMARTCOOKIE_URL
        cta2_title = "Learn About CJN Career Tools"
        cta2_url = settings.CJNNOW_URL
    elif "admin" in role or "college" in role or "principal" in role:
        plan_title = "Institutional Rollout Plan for Colleges"
        step1 = "Explore Smart Cookie's campus structure at smartcookie.in for student-teacher reward workflows."
        step2 = "Schedule an onboarding discussion to upload student and faculty rosters via Excel upload."
        step3 = "Connect with Continuous Job Network to explore campus recruitment showcases and workshops."
        cta1_title = "Explore Smart Cookie for Colleges"
        cta1_url = settings.SMARTCOOKIE_URL
        cta2_title = "Explore CJN for Employers"
        cta2_url = settings.CJNNOW_URL
    elif "rewards" in goal or "points" in goal or "cookie" in goal:
        plan_title = "Student Rewards and Motivation Plan"
        step1 = "Visit smartcookie.in to log in with your student ID provided by your school or college."
        step2 = "Earn Green Points from teachers for academic effort and send ThankQ Blue Points to thank your mentors."
        step3 = "Redeem points for vendor discounts or digital soft rewards to build your achievement record."
        cta1_title = "Visit Smart Cookie Web Portal"
        cta1_url = settings.SMARTCOOKIE_URL
        cta2_title = "Prepare for Jobs on CJN"
        cta2_url = settings.CJNNOW_URL
    else:
        # Default: Placement / Job Seeker / Student
        plan_title = f"Placement Readiness Plan for {year.title()} Students"
        step1 = "Take our 2-minute Placement Readiness Assessment to identify your strengths and improvement areas."
        step2 = "Upload your resume to CJN Resume Lab at cjnnow.com/candidate-login to make it accessible to recruiters."
        step3 = "Practice behavioral interview questions using the STAR method and attend CJN employability workshops."
        cta1_title = "Start Placement Assessment"
        cta1_url = "path_job_skills"
        cta2_title = "Register on CJN Candidate Portal"
        cta2_url = f"{settings.CJNNOW_URL.rstrip('/')}/candidate-login"

    share_text = f"My Plan: {plan_title}\n1. {step1}\n2. {step2}\n3. {step3}\nPrepared by Marketing AI Assistant"

    return {
        "title": plan_title,
        "steps": [step1, step2, step3],
        "primary_cta": {
            "title": cta1_title,
            "url": cta1_url
        },
        "secondary_cta": {
            "title": cta2_title,
            "url": cta2_url
        },
        "share_text": share_text,
        "bridge": "Follow this personalized plan step-by-step to achieve your campus and career milestones."
    }
