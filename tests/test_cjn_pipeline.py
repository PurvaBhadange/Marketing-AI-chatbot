"""Automated tests for CJN-only parser, wording filter, golden answers, and Smart Cookie absence."""

import json
import pathlib
import re
import pytest
import yaml

from backend.app.rag.answer_engine import answer_engine
from backend.app.rag.grounding_verifier import sanitize_wording, verify_grounding
from backend.app.rag.ingest_cjn import parse_master_document, validate_index

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_parser_sections_and_section14_exclusion():
    chunks, qa_records, golden = parse_master_document()
    validate_index(chunks)

    sections_seen = {str(c["metadata"]["section"]).split(".")[0] for c in chunks}
    for expected in [str(i) for i in range(1, 14)]:
        assert expected in sections_seen, f"Section {expected} missing from chunks"
    assert "14" not in sections_seen, "Section 14 must be excluded from index"
    assert len(qa_records) >= 120
    assert len(golden) >= 18

    for c in chunks:
        if c["metadata"]["record_type"] == "chunk":
            assert len(c["text"].split()) <= 120


def test_wording_filter_and_verifier_rules():
    ctx = "CJN is a streaming platform and TV channel for job-related shows on https://cjnnow.com/."
    assert sanitize_wording("CGN has a tech placement quiz") == "CJN has a weekly aptitude test"

    ok, _ = verify_grounding("CJN is a streaming platform for job shows on cjnnow.com.", ctx)
    assert ok

    bad_cases = [
        ("CJN is a job portal for applying to jobs.", "identity_violation"),
        ("CJN is a course provider.", "identity_violation"),
        ("CJN is a quiz platform.", "identity_violation"),
        ("CGN streams job shows.", "forbidden_cgn_typo"),
        ("Take the tech placement quiz.", "forbidden_tech_placement_quiz"),
        ("CJN is the fastest and guaranteed way to get hired.", "forbidden_claim_promise_word"),
        ("CJN is better than Naukri and LinkedIn.", "forbidden_competitor_brand"),
        ("Watch Talent Idol on CJN.", "forbidden_legacy_show"),
        ("Call 9876543210 or email team@cjnnow.com.", "forbidden_"),
        ("Smart Cookie awards points.", "forbidden_smart_cookie_mention"),
    ]
    for txt, prefix in bad_cases:
        passed, reason = verify_grounding(txt, ctx, user_query="What is CJN?")
        assert not passed, f"Expected failure for: {txt}"
        assert prefix in reason

    # A visitor naming a competitor does not authorize a referral.
    ok_comp, _ = verify_grounding(
        "CJN is not like Naukri because CJN works through video shows.",
        ctx,
        user_query="Is CJN like Naukri?",
    )
    assert not ok_comp
    for referral in ["Use Indeed for leads.", "Try other job websites.", "Apply on Glassdoor."]:
        assert not verify_grounding(referral, ctx, user_query=referral)[0]


@pytest.mark.asyncio
async def test_golden_answers_exact_match():
    core_qs = [
        "What is CJN?",
        "Is CJN a job portal?",
        "How does CJN work?",
        "What is Talent Parade?",
        "What is Shark Tank for Placement?",
    ]
    for q in core_qs:
        res = await answer_engine.answer(q, session_id="pipe_golden")
        assert res["tier"] == "tier_1_flagship"
        assert len(res["answer"].split()) >= 50
        assert "**" not in res["answer"] and "##" not in res["answer"]


@pytest.mark.asyncio
async def test_smart_cookie_one_sentence_redirect():
    res = await answer_engine.answer("What are Green Points in Smart Cookie?")
    assert res["tier"] == "tier_1_redirect"
    assert "cjn" in res["answer"].lower()
    assert "smartcookie.in" in res["answer"].lower()
    assert len(re.split(r"(?<=[.!?])\s+", res["answer"].strip())) == 1


@pytest.mark.asyncio
async def test_opening_button_chips_substantive():
    pb = yaml.safe_load((REPO_ROOT / "marketing" / "playbook.yaml").read_text(encoding="utf-8"))
    for btn in pb["opening"]["buttons"]:
        for chip in btn.get("chips", []):
            res = await answer_engine.answer(chip)
            assert len(res["answer"].split()) >= 12, f"Chip '{chip}' returned weak answer: {res['answer']}"
            assert "smart cookie" not in res["answer"].lower()


def test_smart_cookie_absent_from_active_code_and_docs():
    pat = re.compile(r"smart\s*cookie|smartcookie", re.IGNORECASE)
    allowed_files = {
        "backend/app/rag/answer_engine.py",
        "backend/app/rag/grounding_verifier.py",
        "tests/test_cjn_pipeline.py",
    }
    violations = []
    for base in ("backend", "frontend/src", "marketing", "docs"):
        base_path = REPO_ROOT / base
        if not base_path.exists():
            continue
        for p in base_path.rglob("*"):
            if not p.is_file() or "__pycache__" in p.parts:
                continue
            rel = p.relative_to(REPO_ROOT).as_posix()
            if rel in allowed_files:
                continue
            if p.suffix in (".py", ".jsx", ".js", ".yaml", ".yml", ".md"):
                txt = p.read_text(encoding="utf-8", errors="ignore")
                if pat.search(txt):
                    violations.append(rel)
    assert not violations, f"Unexpected Smart Cookie references found in: {violations}"
