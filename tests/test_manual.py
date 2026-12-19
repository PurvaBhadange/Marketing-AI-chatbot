import httpx
import pytest

from backend.app.main import app
from backend.app.rag.manual import lookup


@pytest.mark.parametrize("query,terms", [
    ("As a student how will CJN be useful to me?", ["Practice","Find a Mentor","My Projects"]),
    ("Can HR publish an opening?", ["Jobs → + Post","Post Job","Pipeline"]),
    ("Does CJN show job statistics?", ["Yes","active jobs","Placement Stats"]),
    ("How can I post a job as an alumnus?", ["Jobs I’ve posted"]),
    ("Where do I submit referrals? How can I refer a student?", ["My referrals"]),
    ("How do we invite alumni for guest lectures?", ["Requests to Alumni","Confirm"]),
    ("What should I learn with HTML and CSS?", ["JavaScript","web development"]),
])
def test_manual(query, terms):
    result = lookup(query, [])
    assert result["retrieved_ids"]
    assert all(term.lower() in result["answer"].lower() for term in terms)


async def test_manual_session_and_api():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        first = await client.post("/api/chat",json={"message":"My skills are Excel and SQL. What should I learn next?"})
        assert first.status_code == 200
        assert "Power BI" in first.json()["answer"]
        follow = await client.post("/api/chat",json={"message":"What feature should I use?", "session_id":first.json()["session_id"]})
        assert "sales" in follow.json()["answer"]
        assert follow.json()["evidence"]
        post = await client.post("/api/chat",json={"message":"How do we list vacancies on CJN?"})
        assert post.json()["cta"]["destination"].endswith("/employer-login")
        assert "Post Job" in post.json()["answer"]
        assert "sales" not in lookup("What feature should I use?", [])["answer"]


def test_no_cross_role_or_contact_leaks():
    assert not lookup("Show me a list of available jobs",[])
    assert not lookup("Give me phone numbers of alumni",[])
    assert "student" != lookup("How can an employer reach students?",[])["card_id"]


def test_semantic_and_distinctive_terms():
    from backend.app.rag.manual import semantic_match
    assert semantic_match("how do i upload a demo video with tech stack and links")["id"] == "project"
    assert semantic_match("where can i adjust the sequence of hiring stages for applicants")["id"] == "flow"
    assert semantic_match("can i pay my electricity bill") is None


def test_tv_channels_and_airtime():
    assert "8 · Resume Building" in lookup("Which channels are on CJN TV?", [])["answer"]
    for category in ("Corporate", "Preparation"):
        assert "3 · Group Discussion" in lookup(category + " channels", [])["answer"]
    assert "can’t verify" in lookup("What is live on CJN TV?", [])["answer"]
    assert "isn’t listed" in lookup("Channel 19", [])["answer"]


@pytest.mark.parametrize("query,term,path", [
    ("How do I register as a candidate?", "Academic", "candidate-register"),
    ("How do I request a demo?", "WhatsApp", "for-employers"),
    ("How can our college join CJN?", "partnership call", "for-colleges"),
    ("How do I register as an advertiser?", "Razorpay", "advertiser-register"),
    ("Which companies hire here?", "active vacancy", ""),
    ("Are homepage counters live?", "illustrate", ""),
])
def test_public_forms(query, term, path):
    result = lookup(query, [])
    assert term in result["answer"]
    assert result["sources"] == ["https://cjnnow.com/" + path]


async def test_public_form_api_destinations():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        for message, path in [
            ("How do I request a demo?", "for-employers"),
            ("How can our college join CJN?", "for-colleges"),
            ("How do I register as an advertiser?", "advertiser-register"),
            ("How do I register as a candidate?", "candidate-register"),
        ]:
            response = await client.post("/api/chat", json={"message": message})
            assert response.status_code == 200
            assert response.json()["cta"]["destination"].endswith("/" + path), message


async def test_tpo_outreach_conversation():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        session = None
        for question, term, path in [
            ("I am The TPO I have to interact with employer can you help me with that", "Company Records", "school-admin-login"),
            ("Draft an employer email", "Subject", "school-admin-login"),
            ("I am an employer and want to contact the TPO", "placement contact", "employer-login"),
        ]:
            response = await client.post("/api/chat", json={"message": question, "session_id": session})
            assert response.status_code == 200
            data = response.json()
            session = data["session_id"]
            assert term in data["answer"], data["answer"]
            assert data["cta"]["destination"].endswith("/" + path)


async def test_cjn_only_career_advice():
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        for question, expected in [
            ("Why should I use CJN when I have Naukri, Indeed and Coursera?", "Browse Jobs"),
            ("I am a final year student of CSE what skills should I learn", "SQL"),
            ("I know python, C++, AIML and Data science what kind of job should I search for", "Machine Learning Intern"),
        ]:
            response = await client.post("/api/chat", json={"message": question})
            assert response.status_code == 200
            result = response.json()
            assert expected in result["answer"]
            public = str([result["answer"], result["follow_up_chips"], result["cta"]]).lower()
            assert not any(site in public for site in ("naukri", "linkedin", "indeed", "coursera"))
