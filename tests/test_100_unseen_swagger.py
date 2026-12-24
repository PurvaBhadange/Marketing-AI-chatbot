"""100 diverse, unseen questions testing /api/chat and /api/chat/stream consistency, role overrides, CTAs, and OOS."""

import asyncio
import json
import re
import httpx
from httpx import AsyncClient, ASGITransport

from backend.app.main import app
from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.rag.answer_engine import forget_session


UNSEEN_QUESTIONS = [
    # 1. Greetings & Small Talk (15) - must NOT return sources, cta, buttons, or chips
    ("small_talk", "Heyy", {"no_promo": True, "no_sources": True}),
    ("small_talk", "Good afternoon!", {"no_promo": True, "no_sources": True}),
    ("small_talk", "Namaskar", {"no_promo": True, "no_sources": True}),
    ("small_talk", "How's everything going?", {"no_promo": True, "no_sources": True}),
    ("small_talk", "All good?", {"no_promo": True, "no_sources": True}),
    ("small_talk", "Thanks a lot!", {"no_promo": True, "no_sources": True}),
    ("small_talk", "Much appreciated", {"no_promo": True, "no_sources": True}),
    ("small_talk", "You're super helpful", {"no_promo": True, "no_sources": True}),
    ("small_talk", "Brilliant!", {"no_promo": True, "no_sources": True}),
    ("small_talk", "See you soon", {"no_promo": True, "no_sources": True}),
    ("small_talk", "Take care", {"no_promo": True, "no_sources": True}),
    ("small_talk", "Okay noted", {"no_promo": True, "no_sources": True}),
    ("small_talk", "Sounds good", {"no_promo": True, "no_sources": True}),
    ("small_talk", "Hola!", {"no_promo": True, "no_sources": True}),
    ("small_talk", "Sup", {"no_promo": True, "no_sources": True}),

    # 2. Unrelated / Out-of-Scope (20) - must NOT retrieve DB chunks, sources, CTAs, or chips
    ("oos", "Who is the CEO of Google?", {"no_promo": True, "no_sources": True}),
    ("oos", "Explain photosynthesis in simple words", {"no_promo": True, "no_sources": True}),
    ("oos", "Best places to visit in Goa in December", {"no_promo": True, "no_sources": True}),
    ("oos", "What is 25 multiplied by 48?", {"no_promo": True, "no_sources": True}),
    ("oos", "How to fix a noisy car engine?", {"no_promo": True, "no_sources": True}),
    ("oos", "Recommend a good sci-fi movie on Netflix", {"no_promo": True, "no_sources": True}),
    ("oos", "How do I make masala chai at home?", {"no_promo": True, "no_sources": True}),
    ("oos", "What is the current gold rate in Mumbai?", {"no_promo": True, "no_sources": True}),
    ("oos", "Write a Java program to reverse a linked list", {"no_promo": True, "no_sources": True}),
    ("oos", "When is the next solar eclipse?", {"no_promo": True, "no_sources": True}),
    ("oos", "Who won the last FIFA World Cup?", {"no_promo": True, "no_sources": True}),
    ("oos", "Suggest a workout routine for beginners", {"no_promo": True, "no_sources": True}),
    ("oos", "What is the boiling point of mercury?", {"no_promo": True, "no_sources": True}),
    ("oos", "Translate good night into Spanish", {"no_promo": True, "no_sources": True}),
    ("oos", "How many planets are in the solar system?", {"no_promo": True, "no_sources": True}),
    ("oos", "Tell me a funny knock knock joke", {"no_promo": True, "no_sources": True}),
    ("oos", "What are symptoms of vitamin D deficiency?", {"no_promo": True, "no_sources": True}),
    ("oos", "How to grow tomatoes on a balcony?", {"no_promo": True, "no_sources": True}),
    ("oos", "Who painted the Mona Lisa?", {"no_promo": True, "no_sources": True}),
    ("oos", "Explain Newton's third law of motion", {"no_promo": True, "no_sources": True}),

    # 3. Candidate Persona (20) - CTA must be candidate_signup / watch_live, no employer-video-resume claim
    ("cand", "I am a final year BCA student looking for my first IT internship", {"cta_in": ["candidate_signup", "watch_live"], "no_emp_vr": True}),
    ("cand", "Can employers watch my AI video resume for shortlisting?", {"no_emp_vr": True}),
    ("cand", "How does AI video resume work for students?", {"contains": ["practice"], "no_emp_vr": True}),
    ("cand", "I'm a 2nd year student already interning at Infosys, should I join as student, mentor or employer?", {"contains": ["candidate", "mentor"], "cta": "candidate_signup", "no_emp_vr": True}),
    ("cand", "How do I showcase my React project to recruiters on CJN?", {"contains": ["project showcase"], "no_emp_vr": True}),
    ("cand", "What is Talent Parade and how do I participate?", {"contains": ["talent parade"], "no_emp_vr": True}),
    ("cand", "How can an alumnus mentor help me before my interview?", {"contains": ["mentor"], "no_emp_vr": True}),
    ("cand", "I have zero internships and average marks, how can CJN help?", {"cta": "candidate_signup", "no_emp_vr": True}),
    ("cand", "Does CJN help with salary negotiation after getting an offer?", {"contains": ["offer room"], "no_emp_vr": True}),
    ("cand", "How do I practice aptitude tests on CJN?", {"contains": ["aptitude"], "no_emp_vr": True}),
    ("cand", "Is AI Interview practice free or paid?", {"contains": ["portal"], "no_emp_vr": True}),
    ("cand", "Can I join group discussions from my hostel room?", {"no_emp_vr": True}),
    ("cand", "How is CJN different from Coursera and Naukri?", {"cta": "candidate_signup", "no_emp_vr": True}),
    ("cand", "Give me tips to write a clean 1-page fresher resume", {"contains": ["resume"], "no_emp_vr": True}),
    ("cand", "How should I answer behavioral questions using STAR?", {"contains": ["situation", "task", "action", "result"], "no_emp_vr": True}),
    ("cand", "What does the QR code under a job show do?", {"contains": ["qr"], "no_emp_vr": True}),
    ("cand", "How do I create a candidate account on CJN?", {"cta": "candidate_signup", "no_emp_vr": True}),
    ("cand", "What is Salary Ladder on CJN?", {"contains": ["salary ladder"], "no_emp_vr": True}),
    ("cand", "What happens in Shark Tank for Placement?", {"contains": ["shark tank"], "no_emp_vr": True}),
    ("cand", "Can non-engineering graduates also use CJN?", {"no_emp_vr": True}),

    # 4. Employer Persona (15) - CTA must be employer_enquiry, no employer-video-resume claim
    ("emp", "I am an HR manager looking to hire 10 software trainees on CJN", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "How do we post a job and internship as an employer?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "What is a Company Infomercial for recruiters?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "How does Job News Network turn our JD into a video?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "Can our hiring team watch group discussions remotely?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "Do employers have to visit a studio to record a company show?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "Can employers watch student AI video resumes on CJN?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "How can our company evaluate student projects before interviewing?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "We are a startup hiring backend interns, where do we start?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "How do applicants apply after watching our company job show?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "Can we restrict our job posting to specific partner colleges?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "How do employers judge pitches in Shark Tank for Placement?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "Why should our recruiting team use CJN instead of only LinkedIn?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "How can we contact the CJN team for an employer walkthrough?", {"cta": "employer_enquiry", "no_emp_vr": True}),
    ("emp", "Which industries hire through CJN?", {"no_emp_vr": True}),

    # 5. College / TPO Persona (15) - CTA must be college_enquiry
    ("tpo", "I am a TPO at an engineering college, how do we partner with CJN?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "Our tier-3 college wants to attract new companies for campus drives", {"cta": "college_enquiry", "contains": ["infrastructure", "labs"], "no_emp_vr": True}),
    ("tpo", "What should we include in our College Infomercial?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "How does the TPO Showcase help our college stand out?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "Can our college upload custom placement shows on CJN?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "Can our placement cell track student applications and offers in one place?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "Why should our college use CJN if we already use Google Meet?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "Can our alumni mentor current students on our campus?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "How do we highlight our upcoming AI and prompt engineering training?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "Who watches our College Infomercial on CJN?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "How does CJN help our placement officer manage campus drives?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "Can our dean or HOD present department strengths on CJN?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "How do students from our campus join GDs remotely?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "Where should a TPO start on CJN?", {"cta": "college_enquiry", "no_emp_vr": True}),
    ("tpo", "Can employers compare partner colleges on CJN?", {"cta": "college_enquiry", "no_emp_vr": True}),
]

MIXED_ROLE_SESSIONS = [
    # 15 turns across 5 mixed-role sessions: explicit current intent MUST override previous role!
    (
        "mix_1",
        [
            ("I am a final year BTech student looking for jobs", "candidate_signup"),
            ("Now I am asking as an HR employer hiring interns, how do we post a job?", "employer_enquiry"),
            ("Actually I am a college TPO too, how do we showcase our labs?", "college_enquiry"),
        ],
    ),
    (
        "mix_2",
        [
            ("We are an employer hiring software engineers", "employer_enquiry"),
            ("I am a student now, how do I build a Project Showcase?", "candidate_signup"),
            ("As a TPO at our college, how do we attract employers?", "college_enquiry"),
        ],
    ),
    (
        "mix_3",
        [
            ("I am a placement officer at a tier-3 college", "college_enquiry"),
            ("Hi! What is the weather in Delhi?", None),
            ("I am an employer wanting to post internships", "employer_enquiry"),
        ],
    ),
    (
        "mix_4",
        [
            ("Hi", None),
            ("I'm a 3rd year CSE student working at Google, which role fits me: student, mentor or employer?", "candidate_signup"),
            ("Thanks!", None),
        ],
    ),
    (
        "mix_5",
        [
            ("How do colleges use TPO Showcase?", "college_enquiry"),
            ("How can a candidate prepare for interviews?", "candidate_signup"),
            ("As an employer, how do we run a Company Infomercial?", "employer_enquiry"),
        ],
    ),
]


async def main():
    settings.RATE_LIMIT_PER_MINUTE = 500
    async def _fake_db():
        yield None

    app.dependency_overrides[get_db] = _fake_db
    passed = 0
    failed = []

    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            # 1. Test 85 unseen single-turn queries on /api/chat + spot-check stream parity
            for idx, (cat, q, exp) in enumerate(UNSEEN_QUESTIONS, start=1):
                sid = f"unseen_{idx}"
                forget_session(sid)
                res = await client.post("/api/chat", json={"session_id": sid, "message": q})
                data = res.json()
                ans = (data.get("answer") or "").strip()
                low = ans.lower()
                errs = []

                if res.status_code != 200:
                    errs.append(f"HTTP {res.status_code}")
                if exp.get("no_promo"):
                    if data.get("cta") is not None or data.get("buttons") or data.get("follow_up_chips"):
                        errs.append(f"unexpected promo cta={data.get('cta')} chips={data.get('follow_up_chips')}")
                if exp.get("no_sources") and data.get("sources"):
                    errs.append(f"unexpected sources={data.get('sources')}")
                if "cta" in exp:
                    got_cta = (data.get("cta") or {}).get("id")
                    if got_cta != exp["cta"]:
                        errs.append(f"cta={got_cta} != {exp['cta']}")
                if "cta_in" in exp:
                    got_cta = (data.get("cta") or {}).get("id")
                    if got_cta not in exp["cta_in"]:
                        errs.append(f"cta={got_cta} not in {exp['cta_in']}")
                for sub in exp.get("contains", []):
                    if sub.lower() not in low:
                        errs.append(f"missing {sub!r}")
                if exp.get("no_emp_vr"):
                    if re.search(r"(employers?\s+(?:watch|see|view|review)\s+(?:student\s+)?video\s+resumes?|video\s+resume\s+reaches\s+the\s+employer|recruiters?\s+see\s+your\s+communication.*video\s+resume)", low):
                        errs.append("employer video resume claim found")

                # Check /api/chat/stream consistency on every 5th query
                if idx % 5 == 0:
                    sid_s = f"unseen_stream_{idx}"
                    forget_session(sid_s)
                    sres = await client.post("/api/chat/stream", json={"session_id": sid_s, "message": q})
                    if sres.status_code != 200:
                        errs.append(f"stream HTTP {sres.status_code}")
                    else:
                        done_ans = None
                        for line in sres.text.splitlines():
                            if line.startswith("data: "):
                                ev = json.loads(line[6:])
                                if ev.get("type") == "done":
                                    done_ans = (ev.get("full_answer") or "").strip()
                        if done_ans != ans:
                            errs.append("stream != sync answer")
                    forget_session(sid_s)

                forget_session(sid)
                if errs:
                    failed.append((idx, cat, q, errs, ans[:160]))
                else:
                    passed += 1

            # 2. Test 15 mixed-role conversation turns (total = 100!)
            for sid, turns in MIXED_ROLE_SESSIONS:
                forget_session(sid)
                for q, expected_cta in turns:
                    res = await client.post("/api/chat", json={"session_id": sid, "message": q})
                    data = res.json()
                    got_cta = (data.get("cta") or {}).get("id")
                    errs = []
                    if res.status_code != 200:
                        errs.append(f"HTTP {res.status_code}")
                    if got_cta != expected_cta:
                        errs.append(f"mixed-role cta={got_cta} != {expected_cta}")
                    if expected_cta is None and (data.get("sources") or data.get("follow_up_chips")):
                        errs.append("unexpected sources/chips on small-talk/OOS")
                    if errs:
                        failed.append((sid, "mixed_role", q, errs, (data.get("answer") or "")[:140]))
                    else:
                        passed += 1
                forget_session(sid)
    finally:
        app.dependency_overrides.pop(get_db, None)

    total = len(UNSEEN_QUESTIONS) + sum(len(t) for _, t in MIXED_ROLE_SESSIONS)
    print(f"UNSEEN_100_TOTAL={total} PASSED={passed} FAILED={len(failed)}")
    for item in failed:
        print("FAIL:", item)


if __name__ == "__main__":
    asyncio.run(main())
