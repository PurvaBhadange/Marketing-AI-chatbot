"""CJN Personal Guide ('How can CJN help me?') built strictly from confirmed CJN document features."""

from typing import Any
from backend.app.core.config import settings


def generate_personal_plan(profile: dict[str, Any]) -> dict[str, Any]:
    """
    Generate a 3-step CJN action plan using only features documented in cjn_master_knowledge.md:
    - Candidates: training shows, weekly aptitude test, Talent Parade, Project Showcase,
      Shark Tank for Placement, alumni mentoring, Offer Room, QR codes under shows,
      AI Interview (paid; prices are a snapshot).
    - Colleges: College Infomercial, TPO Showcase, custom shows, student data in one place, drives.
    - Employers: Company Infomercial, CJN video job shows with QR codes, video resumes,
      remote GD viewing, Shark Tank for Placement, and offers.
    """
    role = str(profile.get("role", "candidate")).lower()
    goal = str(profile.get("goal", "placement")).lower()
    year = str(profile.get("year", "final year")).lower()

    if any(k in role for k in ("college", "tpo", "admin", "principal", "faculty")):
        plan_title = "CJN College & TPO Showcase Plan"
        step1 = "Introduce your departments, labs, students, and technologies to employers through a College Infomercial."
        step2 = "Highlight your aptitude classes, training, and placement efforts in the TPO Showcase and upload custom shows."
        step3 = "Keep student data in one place, run campus drives end to end, and connect alumni mentors with students."
        cta1_title = "Talk to the CJN team"
        cta1_url = settings.CJN_COLLEGE_URL or settings.CJN_URL
        cta2_title = "Watch live on CJN"
        cta2_url = settings.CJN_URL
    elif any(k in role for k in ("employer", "recruiter", "hr", "company")):
        plan_title = "CJN Employer Hiring & Show Plan"
        step1 = "Introduce your company, vacancies, vision, and mission in a Company Infomercial."
        step2 = "Publish job descriptions as CJN video shows with QR codes so candidates can scan to interview or take an assessment."
        step3 = "Watch student video resumes and proctored group discussions remotely from your cabin, judge Shark Tank for Placement pitches, and make offers."
        cta1_title = "Talk to the CJN team"
        cta1_url = settings.CJN_EMPLOYER_URL or settings.CJN_URL
        cta2_title = "Watch live on CJN"
        cta2_url = settings.CJN_URL
    else:
        plan_title = f"How CJN Helps You ({year.title()} Candidate)"
        step1 = "Prepare for aptitude, interview, and technical rounds through CJN training shows and the weekly aptitude test, or practice with AI Interview (paid; prices are a snapshot and may change)."
        step2 = "Present yourself in Talent Parade, explain what you built in Project Showcase, or pitch remotely to employers in Shark Tank for Placement."
        step3 = "Get guidance from alumni mentors, scan QR codes under shows to reach interviews or assessments, and use the Offer Room to understand and negotiate offers."
        cta1_title = "Join as a candidate"
        cta1_url = settings.CJN_SIGNUP_URL or settings.CJN_URL
        cta2_title = "Watch live on CJN"
        cta2_url = settings.CJN_URL

    share_text = f"My CJN Plan: {plan_title}\n1. {step1}\n2. {step2}\n3. {step3}"

    return {
        "title": plan_title,
        "steps": [step1, step2, step3],
        "primary_cta": {"title": cta1_title, "url": cta1_url},
        "secondary_cta": {"title": cta2_title, "url": cta2_url},
        "share_text": share_text,
        "bridge": "Follow these steps on CJN or talk to the CJN team if you have questions.",
    }
