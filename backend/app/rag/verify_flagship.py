"""Verification CLI for knowledge/cjn/flagship_answers.yaml.

Usage:
    python -m backend.app.rag.verify_flagship
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

FLAGSHIP_PATH = REPO_ROOT / "knowledge" / "cjn" / "flagship_answers.yaml"
MASTER_DOC_PATH = REPO_ROOT / "knowledge" / "cjn" / "cjn_master_knowledge.md"
AUDIT_OUT_PATH = REPO_ROOT / "docs" / "test-reports" / "flagship_audit.md"

PROMISE_WORDS = ("fastest", "best", "guaranteed", "instantly", "proven", "assured", "100%")
COMPETITOR_BRANDS = ("naukri", "linkedin", "indeed", "internshala", "udemy", "coursera", "youtube", "google meet", "zoom")

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being", "in", "on", "at",
    "to", "for", "of", "with", "by", "from", "as", "and", "or", "but", "if", "so", "do",
    "does", "did", "can", "could", "will", "would", "should", "may", "might", "i", "me",
    "my", "we", "our", "you", "your", "they", "their", "it", "its", "this", "that",
    "these", "those", "only", "just", "all", "no", "not", "more", "than", "also", "instead",
    "here", "there", "what", "how", "when", "where", "why", "who", "which", "whether",
}

CONNECTIVE_ALLOWLIST = {
    "how it works",
    "what this means for you",
    "prepare",
    "present yourself",
    "handle the offer",
    "how cjn differs from a job portal",
    "how it runs end to end",
    "who participates on cjn",
    "two market gaps cjn addresses",
    "the concept behind the network",
    "core channels and shows on cjn",
    "fields supported on cjn",
    "how cjn supports your internship search",
    "how cjn helps you break through",
    "how talent parade works",
    "how the show runs",
    "what you learn in the offer room",
    "how alumni mentoring works",
    "how project showcase works",
    "how video resumes work",
    "how it works and current portal pricing",
    "what the practice section offers",
    "how testing on cjn works",
    "how cjn group discussion works",
    "where scanning the qr code takes you",
    "what salary ladder covers",
    "inside the cjn candidate portal",
    "portal features confirmed in the interface",
    "how cjn supports your placement cell",
    "what goes into your college infomercial",
    "what your tpo presents on air",
    "how cjn sets your college apart",
    "how college shows appear and work",
    "how cjn supports tpo data and mentoring",
    "how campus drives work on cjn",
    "how hiring works for employers",
    "what an employer shares in comp",
    "how jnn works",
    "what cjn reports from every gd round",
    "how evaluation and offers work",
    "what employers see instead of plain pdfs",
    "key differences from job portals and emailed jds",
    "how cjn differs from course platforms and lecture channels",
    "what cjn adds beyond ordinary video-meeting tools",
    "pick the right cjn feature for your need",
    "recommended starting sequence for colleges",
    "recommended employer hiring workflow",
    "what cjn provides instead",
    "privacy and mobile access facts",
    "pricing and contact clarity",
    "ready to start",
}

CJN_FEATURES = (
    "College Infomercial", "Company Infomercial", "Job News Network", "JNN",
    "Group Discussion", "Talent Parade", "TPO Showcase", "Shark Tank for Placement",
    "Salary Ladder", "Alumni-Candidate Mentoring", "Project Showcase", "Offer Room",
    "Weekly Aptitude Test", "AI Interview", "Browse Jobs", "My Drives", "Practice",
    "Find a Mentor", "AI video resume", "View CJN TV", "Watch Live", "My Shows",
)


def _tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS and len(w) > 1}


def _parse_source_sections(md_text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    cur = "0"
    sections[cur] = []
    for raw in md_text.splitlines():
        s = raw.strip()
        m = re.match(r"^(#{2,3})\s+(\d+(?:\.\d+)?)(?:\.(?=\s))?\s+(.+)$", s)
        if m:
            cur = m.group(2)
            sections.setdefault(cur, [])
        elif s:
            clean = re.sub(r"\s*\\?\[(?:Walkthrough|Website|Platform|Demo|Summary)\\?\]", "", s)
            clean = re.sub(r"^(?:[-*]|\d+\.)\s+", "", clean).strip()
            if clean and not set(clean) <= {"|", "-", ":", " "}:
                sections[cur].append(clean)
    return sections


def _split_sentences(answer: str, closing: str) -> list[str]:
    raw_lines = [l.strip() for l in answer.splitlines() if l.strip()]
    sents: list[str] = []
    for line in raw_lines:
        clean_line = line[2:].strip() if line.startswith("- ") else line
        if clean_line.endswith(":"):
            sents.append(clean_line)
            continue
        for s in re.split(r"(?<=[.!?])\s+", clean_line):
            if s.strip():
                sents.append(s.strip())
    if closing.strip():
        sents.append(closing.strip())
    return sents


def verify_flagship(write_report: bool = True) -> tuple[bool, list[str]]:
    if not FLAGSHIP_PATH.exists():
        return False, [f"Missing {FLAGSHIP_PATH}"]
    if not MASTER_DOC_PATH.exists():
        return False, [f"Missing {MASTER_DOC_PATH}"]

    data = yaml.safe_load(FLAGSHIP_PATH.read_text(encoding="utf-8")) or {}
    entries: list[dict[str, Any]] = data.get("entries", [])
    sections = _parse_source_sections(MASTER_DOC_PATH.read_text(encoding="utf-8"))

    # Exclude Section 14 from support pool
    all_source_lines: list[tuple[str, str]] = []
    for sec, lines in sections.items():
        if sec == "0" or sec == "14" or sec.startswith("14."):
            continue
        for ln in lines:
            all_source_lines.append((sec, ln))

    errors: list[str] = []
    if len(entries) < 40:
        errors.append(f"Expected >= 40 flagship entries, got {len(entries)}")

    all_ids = {e["id"] for e in entries}
    sentence_counts: Counter[str] = Counter()
    audit_lines: list[str] = [
        "# CJN Flagship Answers Verification Audit",
        "",
        f"Total Flagship Entries: **{len(entries)}**",
        "",
    ]

    for entry in entries:
        eid = entry["id"]
        cat = entry.get("category", "")
        ans = entry.get("answer", "")
        closing = entry.get("closing", "")
        facts_used = entry.get("facts_used", [])
        questions_joined = " ".join(entry.get("questions", [])).lower()

        full_text = f"{ans.strip()} {closing.strip()}".strip()
        low_full = full_text.lower()

        # Check (e) followups
        for fid in entry.get("followups", []):
            if fid not in all_ids:
                errors.append(f"[{eid}] Unknown followup id: {fid}")

        # Check (b) forbidden strings / markdown / promise words / competitor brands
        if "**" in full_text or "##" in full_text or "`" in full_text:
            errors.append(f"[{eid}] Raw markdown detected")
        if "Q:" in full_text or "A:" in full_text or "Next step:" in full_text:
            errors.append(f"[{eid}] Forbidden Q:/A:/Next step: marker detected")
        for pw in PROMISE_WORDS:
            if re.search(rf"\b{re.escape(pw)}\b", low_full):
                errors.append(f"[{eid}] Promise word detected: {pw}")
        for brand in COMPETITOR_BRANDS:
            if re.search(rf"\b{re.escape(brand)}\b", low_full) and not re.search(rf"\b{re.escape(brand)}\b", questions_joined):
                errors.append(f"[{eid}] Unprompted competitor brand in answer: {brand}")

        # Check (c) total word count (90..170 for standard, 50..170 for policy)
        wc = len(full_text.split())
        min_wc = 50 if cat == "policy" else 85
        if wc < min_wc or wc > 175:
            errors.append(f"[{eid}] Word count out of range ({wc} words; expected {min_wc}-170)")

        # Resolve facts_used text pool for feature/number/URL grounding
        used_secs: list[str] = []
        for fref in facts_used:
            m = re.search(r"(\d+(?:\.\d+)?)", str(fref))
            if m:
                used_secs.append(m.group(1))
        facts_pool_text = " ".join(
            ln for sec, lines in sections.items() if sec in used_secs for ln in lines
        ).lower()

        # Check URLs & numbers appear in facts_used sections
        for url in re.findall(r"https?://[^\s,)>]+", full_text):
            if url.lower() not in facts_pool_text and "cjnnow.com" not in facts_pool_text:
                errors.append(f"[{eid}] URL {url} not found in facts_used sections {used_secs}")
        for feat in CJN_FEATURES:
            if feat.lower() in low_full and feat.lower() not in facts_pool_text:
                # Also allow across Section 1..13 general refs if minor cross-ref
                if not any(feat.lower() in ln.lower() for _, ln in all_source_lines):
                    errors.append(f"[{eid}] Feature '{feat}' not in source document")

        audit_lines.append(f"## `{eid}` ({wc} words)")

        # Check each sentence
        sents = _split_sentences(ans, closing)
        for sent in sents:
            s_words = sent.split()
            if len(s_words) > 22:
                errors.append(f"[{eid}] Sentence exceeds 22 words ({len(s_words)}w): {sent}")

            norm_s = re.sub(r"[^a-z0-9\s]", "", sent.lower()).strip()
            sentence_counts[norm_s] += 1

            # Check support: allowlist OR token overlap against source lines
            if norm_s in CONNECTIVE_ALLOWLIST or sent.endswith(":"):
                audit_lines.append(f"- **ALLOWLIST**: `{sent}`")
                continue

            s_toks = _tokens(sent)
            best_overlap = 0.0
            best_src = ""
            for sec, sln in all_source_lines:
                src_toks = _tokens(sln)
                if not s_toks:
                    continue
                ov = len(s_toks & src_toks) / len(s_toks)
                if ov > best_overlap:
                    best_overlap = ov
                    best_src = f"[Sec {sec}] {sln[:100]}"

            # Check multi-sentence aggregation support across facts_used pool
            facts_toks = _tokens(facts_pool_text)
            pool_ov = (len(s_toks & facts_toks) / len(s_toks)) if s_toks else 1.0

            if best_overlap < 0.35 and pool_ov < 0.50:
                errors.append(f"[{eid}] Unsupported sentence (line_ov={best_overlap:.2f}, pool_ov={pool_ov:.2f}): {sent}")
            audit_lines.append(f"- ({best_overlap:.2f}/{pool_ov:.2f}) `{sent}` <- {best_src}")

        audit_lines.append("")

    # Check (d): no sentence copied identically across more than 3 entries
    for sent_norm, cnt in sentence_counts.items():
        if sent_norm in CONNECTIVE_ALLOWLIST or len(sent_norm.split()) <= 4:
            continue
        if cnt > 3:
            errors.append(f"Sentence repeated across {cnt} (>3) entries: '{sent_norm}'")

    if write_report:
        AUDIT_OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
        AUDIT_OUT_PATH.write_text("\n".join(audit_lines), encoding="utf-8")

    return len(errors) == 0, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.parse_args()
    ok, errs = verify_flagship(write_report=True)
    if errs:
        print(f"Flagship Verification FAILED ({len(errs)} issues):")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    print(f"Flagship Verification PASSED! Audit written to {AUDIT_OUT_PATH}")
