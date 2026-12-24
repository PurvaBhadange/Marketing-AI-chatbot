"""Automated regression tests for Defects D1-D10 and runtime sentence support checking."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from backend.app.rag.answer_engine import answer_engine

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.asyncio
async def test_d1_what_is_cjn_is_detailed_not_one_sentence():
    res = await answer_engine.answer("What is CJN?", session_id="reg_d1")
    assert res["tier"] == "tier_1_flagship"
    words = res["answer"].split()
    assert len(words) >= 60, f"D1 regression: too short ({len(words)} words)"
    assert "- " in res["answer"]


@pytest.mark.asyncio
async def test_d2_shark_tank_clean_no_raw_markers_or_leakage():
    res = await answer_engine.answer("What is Shark Tank for Placement?", session_id="reg_d2")
    ans = res["answer"]
    assert "A:" not in ans and "Q:" not in ans
    assert "Project Showcase" not in ans


@pytest.mark.asyncio
async def test_d3_hinglish_cgn_kya_hai_clean():
    res = await answer_engine.answer("cgn kya hai", session_id="reg_d3")
    ans = res["answer"]
    assert res["card_id"] == "cjn_what_is"
    assert not ans.lstrip().startswith("What is CJN?")
    assert not re.search(r"\bCGN\b", ans, re.IGNORECASE)


@pytest.mark.asyncio
async def test_d4_no_invented_watch_actions_and_support_filter_strips_hallucinations():
    for q in ("What is Project Showcase on CJN?", "What is the AI Interview on CJN?"):
        res = await answer_engine.answer(q, session_id="reg_d4")
        low = res["answer"].lower()
        assert "watch your project showcase" not in low
        assert "watch the ai interview" not in low
        assert "next step:" not in low

    # Synthetic LLM draft with one invented unsupported sentence
    draft = (
        "Shark Tank for Placement lets candidates pitch live to employers.\n"
        "- Watch the AI Interview on CJN to earn free cash bonuses.\n"
        "- Shortlisted candidates can appear before decision-makers directly."
    )
    ctx_lines = [
        "Shark Tank for Placement lets candidates pitch live to employers.",
        "Shortlisted candidates can appear before decision-makers directly.",
    ]
    filtered, score = answer_engine.filter_supported_sentences(
        draft, ctx_lines, user_query="What is Shark Tank for Placement?"
    )
    assert "free cash bonuses" not in filtered
    assert "watch the ai interview" not in filtered.lower()
    assert "pitch live to employers" in filtered
    assert 0.0 < score < 1.0


@pytest.mark.asyncio
async def test_d5_no_repeated_closing_or_cta_label_across_turns():
    sid = "reg_d5_session"
    qs = [
        "What is CJN?",
        "What is Talent Parade?",
        "What is Shark Tank for Placement?",
    ]
    closings = []
    cta_labels = []
    for q in qs:
        res = await answer_engine.answer(q, session_id=sid)
        closing = (res.get("bridge") or "").strip()
        assert closing, f"Missing closing for '{q}'"
        assert "explore cjn on cjnnow.com or connect with the cjn team for next steps" not in closing.lower()
        closings.append(closing)
        cta_labels.append(res.get("cta_label"))

    # No two consecutive closings or CTA labels match
    assert closings[0] != closings[1]
    assert closings[1] != closings[2]
    assert cta_labels[0] != cta_labels[1]
    assert cta_labels[1] != cta_labels[2]


@pytest.mark.asyncio
async def test_d6_contextual_followup_chips_and_deduplication():
    r1 = await answer_engine.answer("How will CJN help our college placements?", session_id="reg_d6")
    r2 = await answer_engine.answer("What is Talent Parade?", session_id="reg_d6")
    chips1 = r1.get("follow_up_chips", [])
    chips2 = r2.get("follow_up_chips", [])
    assert len(chips1) == 3 and len(chips2) == 3
    assert set(chips1) != set(chips2), "D6 regression: unrelated answers share identical chip sets"
    # None of r2's chips should duplicate r1's chips or r1's question
    assert not (set(chips1) & set(chips2))


@pytest.mark.asyncio
async def test_d7_ai_interview_both_parts_no_captured_and_compound_merge():
    res = await answer_engine.answer("What is the AI Interview and how much does it cost?", session_id="reg_d7")
    ans = res["answer"].lower()
    assert "captured" not in ans
    assert "ai interview" in ans
    assert ("listed on the cjn portal at the moment" in ans) or ("prices can change" in ans)

    combo = await answer_engine.answer(
        "Tell me about Shark Tank for Placement and Project Showcase",
        session_id="reg_d7_combo",
    )
    combo_low = combo["answer"].lower()
    assert "shark tank" in combo_low
    assert "project showcase" in combo_low
    assert "+" in (combo.get("card_id") or "")


def test_d8_college_intro_structured_not_single_runon_sentence():
    # The role menu now reads its copy from trails.json in both widgets.
    import json
    trails = json.loads((REPO_ROOT / "frontend/src/trails.json").read_text(encoding="utf-8"))
    intro = trails["campus"]["answers"][0][0]
    assert intro.count("\n- ") >= 2
    assert "drive" in intro and "offer" in intro

    pb = yaml.safe_load((REPO_ROOT / "marketing" / "playbook.yaml").read_text(encoding="utf-8"))
    col_btn = next(b for b in pb["opening"]["buttons"] if b["path"] == "college")
    assert "\n- " in col_btn["intro"]


@pytest.mark.asyncio
async def test_d9_no_filler_openers():
    banned_starts = (
        "i can provide that information",
        "great question",
        "sure,",
        "certainly,",
        "of course,",
        "here is what i found",
    )
    for q in ("What is CJN?", "How does Job News Network work?", "How do colleges use CJN?"):
        res = await answer_engine.answer(q, session_id="reg_d9")
        low = res["answer"].strip().lower()
        assert not any(low.startswith(b) for b in banned_starts), f"D9 filler opener in: {low[:60]}"


def test_d10_footer_disclaimer_updated():
    chat_input = (REPO_ROOT / "frontend" / "src" / "components" / "ChatInput.jsx").read_text(encoding="utf-8")
    assert "AI assistant for CJN. Answers are based on CJN information." in chat_input
    assert "Confidential & safe • Verified partner facts" not in chat_input


@pytest.mark.asyncio
async def test_cjn_focus_no_unprompted_jnn():
    queries = [
        "What is CJN?",
        "How does CJN work?",
        "Give me a 30-second tour of CJN",
        "How can an employer reach students on CJN?",
        "Which CJN feature should an employer use first?",
        "How should recruiters turn job descriptions into videos on CJN?",
    ]
    for q in queries:
        res = await answer_engine.answer(q, session_id="reg_cjn_focus")
        combined = " ".join([
            res.get("answer", ""),
            res.get("bridge") or "",
            " ".join(res.get("follow_up_chips") or []),
        ])
        assert not re.search(r"\bJNN\b", combined), f"Unexpected JNN mention for '{q}': {combined}"

    for rel_path in (
        "frontend/src/App.jsx",
        "frontend/src/components/OpeningButtons.jsx",
        "marketing/playbook.yaml",
        "backend/app/marketing/personal_guide.py",
    ):
        txt = (REPO_ROOT / rel_path).read_text(encoding="utf-8")
        assert not re.search(r"\bJNN\b", txt), f"Unexpected JNN mention in UI/playbook file: {rel_path}"
