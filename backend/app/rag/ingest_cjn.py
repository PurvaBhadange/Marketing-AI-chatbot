"""CJN-only knowledge parser, chunker, and hybrid index builder.

Usage:
    python -m backend.app.rag.ingest_cjn --rebuild
"""

from __future__ import annotations

import argparse
import json
import pickle
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.app.rag.bm25 import BM25Index
from backend.app.rag.build_brief import build_brief
from backend.app.rag.store import COLLECTION_NAME, get_chroma_client, get_or_create_collection

MASTER_DOC_PATH = REPO_ROOT / "knowledge" / "cjn" / "cjn_master_knowledge.md"
QA_RECORDS_PATH = REPO_ROOT / "knowledge" / "cjn" / "qa_records.json"
GOLDEN_ANSWERS_PATH = REPO_ROOT / "knowledge" / "cjn" / "golden_answers.json"
CHUNKS_CACHE_PATH = REPO_ROOT / "knowledge" / "cjn" / "chunks.json"
BM25_INDEX_PATH = REPO_ROOT / "knowledge" / "cjn" / "bm25_index.pkl"
VALUE_PROPS_PATH = REPO_ROOT / "marketing" / "value_props.yaml"

REQUIRED_METADATA_KEYS = ("section", "topic", "audience", "source_type", "show_name", "record_type")

GOLDEN_QUESTION_PATTERNS = (
    "what is cjn",
    "what does cjn stand for",
    "is cjn a job portal",
    "where did the idea for cjn come from",
    "is cjn only for it or tech people",
    "does cjn offer courses",
    "is cjn a quiz platform",
    "who uses cjn",
    "why does cjn exist",
    "where can i watch cjn",
    "is cjn live all day",
    "what is cjn in simple words",
    "is cjn a tv channel or a website",
    "what is jnn",
    "why not use a video-meeting tool for group discussions",
    "will cjn guarantee me a job",
    "does cjn guarantee a salary",
    "is my data safe on cjn",
    "can i trust the numbers on the cjn home page",
    "is cjn like a lecture channel",
    "is cjn like naukri or linkedin",
    "is cjn like udemy or coursera",
    "does cjn have a mobile app",
)


def _strip_source_tags(text: str) -> str:
    return re.sub(r"\s*\\?\[(?:Walkthrough|Website|Platform|Demo|Summary)\\?\]", "", text).strip()


def _detect_source_type(text: str, section_num: str, section_title: str) -> str:
    if section_num in {"1.1", "4.7", "6.15", "9.1", "10.1"} or "[Summary]" in section_title or "\\[Summary\\]" in section_title:
        return "summary"
    if "[Demo]" in text or "\\[Demo\\]" in text or section_num.startswith("7"):
        return "sample"
    if "[Platform]" in text or "\\[Platform\\]" in text:
        return "snapshot"
    if "[Walkthrough]" in text or "\\[Walkthrough\\]" in text or "[Website]" in text or "\\[Website\\]" in text:
        return "confirmed"
    if section_num.startswith("13"):
        return "glossary"
    return "confirmed"


def _infer_audience(section_num: str, text: str = "") -> str:
    if section_num in {"4.1", "4.4", "4.5", "6.9", "8.2", "9", "11.2", "11.5", "11.7"}:
        return "candidate"
    if section_num in {"4.2", "6.1", "6.6", "11.3"}:
        return "college"
    if section_num in {"4.3", "4.6", "6.2", "6.3", "11.4"}:
        return "employer"
    low = text.lower()
    if "for a candidate" in low or "for candidates" in low:
        return "candidate"
    if "for a college" in low or "for colleges" in low or "tpo" in low:
        return "college"
    if "for an employer" in low or "for employers" in low:
        return "employer"
    return "all"


def _infer_topic(section_num: str, title: str, text: str = "") -> str:
    low = f"{title} {text}".lower()
    if section_num.startswith("10") and not section_num.startswith("10.1"):
        return "comparison"
    if "price" in low or "razorpay" in low or "free" in low or "rs." in low:
        return "pricing"
    if "guarantee" in low or "dpdp" in low or "privacy" in low or section_num.startswith("12"):
        return "policy"
    if section_num.startswith("6") or section_num.startswith("7"):
        return "shows"
    if section_num.startswith("8"):
        return "portal"
    if section_num in {"4.1", "9", "9.1", "11.2", "11.5", "11.7"}:
        return "candidates"
    if section_num in {"4.2", "11.3"}:
        return "colleges"
    if section_num in {"4.3", "4.6", "11.4"}:
        return "employers"
    if section_num.startswith("11.6"):
        return "comparison"
    return "identity"


def _extract_show_name(section_num: str, title: str, text: str = "") -> str:
    if section_num.startswith("6.") and section_num not in {"6.14", "6.15"}:
        return re.sub(r"\s*\([^)]*\)\s*", "", title).strip()
    for name in (
        "College Infomercial",
        "Company Infomercial",
        "JNN",
        "Group Discussion",
        "Talent Parade",
        "TPO Showcase",
        "Shark Tank for Placement",
        "Salary Ladder",
        "Alumni-Candidate Mentoring",
        "Project Showcase",
        "Offer Room",
        "Weekly Aptitude Test",
        "AI Interview",
    ):
        if name.lower() in text.lower():
            return name
    return ""


def _split_to_max_words(prefix: str, body: str, max_words: int = 80) -> list[str]:
    """Split body into sentence-based chunks each <= max_words including prefix."""
    full = f"{prefix} {body}".strip()
    if len(full.split()) <= max_words:
        return [full]

    sentences = re.split(r"(?<=[.!?])\s+", body.strip())
    chunks: list[str] = []
    cur: list[str] = []
    prefix_len = len(prefix.split())

    for sent in sentences:
        sent = sent.strip()
        if not sent:
            continue
        cur_words = sum(len(s.split()) for s in cur)
        sent_words = len(sent.split())
        if cur and prefix_len + cur_words + sent_words > max_words:
            chunks.append(f"{prefix} {' '.join(cur)}".strip())
            cur = [sent]
        else:
            cur.append(sent)

    if cur:
        joined = f"{prefix} {' '.join(cur)}".strip()
        if len(joined.split()) <= 115:
            chunks.append(joined)
        else:
            # Word-level fallback split if single sentence is unusually long
            words = " ".join(cur).split()
            step = max(20, max_words - prefix_len)
            for i in range(0, len(words), step):
                chunks.append(f"{prefix} {' '.join(words[i : i + step])}".strip())
    return chunks


def _sync_value_props_from_10_1(lines: list[str]) -> None:
    """Populate marketing/value_props.yaml from Section 10.1 [Summary]."""
    buckets: dict[str, list[str]] = {"candidate": [], "college": [], "employer": []}
    cur_bucket: str | None = None
    ctas: list[str] = []

    for line in lines:
        s = line.strip()
        if not s:
            continue
        if "**For candidates**" in s:
            cur_bucket = "candidate"
        elif "**For colleges**" in s:
            cur_bucket = "college"
        elif "**For employers**" in s:
            cur_bucket = "employer"
        elif s.startswith("**Calls to action:**"):
            cur_bucket = None
            ctas = [c.strip().rstrip(".") for c in s.replace("**Calls to action:**", "").split(".") if c.strip()]
        elif s.startswith("- ") and cur_bucket:
            buckets[cur_bucket].append(_strip_source_tags(s[2:].strip()))

    vp_data = {
        "source_section": "10.1 Approved Marketing Messages",
        "audiences": {
            "candidate": {
                "value_statements": [
                    {"id": f"vp_cand_{i+1}", "text": txt}
                    for i, txt in enumerate(buckets["candidate"])
                ],
                "cta_text": ctas[0] if len(ctas) > 0 else "Join as a candidate",
            },
            "college": {
                "value_statements": [
                    {"id": f"vp_col_{i+1}", "text": txt}
                    for i, txt in enumerate(buckets["college"])
                ],
                "cta_text": ctas[2] if len(ctas) > 2 else "Talk to the CJN team about your college",
            },
            "employer": {
                "value_statements": [
                    {"id": f"vp_emp_{i+1}", "text": txt}
                    for i, txt in enumerate(buckets["employer"])
                ],
                "cta_text": ctas[3] if len(ctas) > 3 else "Talk to the CJN team about hiring",
            },
        },
        "forbidden_promise_words": ["fastest", "best", "guaranteed", "instantly", "proven"],
    }
    VALUE_PROPS_PATH.parent.mkdir(parents=True, exist_ok=True)
    VALUE_PROPS_PATH.write_text(yaml.safe_dump(vp_data, sort_keys=False, allow_unicode=True), encoding="utf-8")


def parse_master_document(md_path: Path = MASTER_DOC_PATH) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Parse master knowledge markdown into chunks, QA records, and golden answers."""
    if not md_path.exists():
        raise FileNotFoundError(f"Master knowledge document missing: {md_path}")

    lines = md_path.read_text(encoding="utf-8").splitlines()

    sections: list[tuple[str, str, list[str]]] = []
    cur_num = "0"
    cur_title = "How This Document Is Organised"
    cur_lines: list[str] = []

    for line in lines:
        m = re.match(r"^(#{2,3})\s+(\d+(?:\.\d+)?)(?:\.(?=\s))?\s+(.+)$", line.strip())
        if m:
            sections.append((cur_num, cur_title, cur_lines))
            cur_num = m.group(2)
            cur_title = m.group(3).strip()
            cur_lines = []
        else:
            cur_lines.append(line)
    sections.append((cur_num, cur_title, cur_lines))

    chunks: list[dict[str, Any]] = []
    qa_records: list[dict[str, Any]] = []
    golden_answers: list[dict[str, Any]] = []

    chunk_counter = 0
    qa_counter = 0

    for sec_num, sec_title, sec_lines in sections:
        # Exclude Section 0 (meta) and Section 14 (Internal Notes) strictly
        if sec_num == "0" or sec_num == "14" or sec_num.startswith("14.") or "internal notes" in sec_title.lower():
            continue

        if sec_num == "10.1":
            _sync_value_props_from_10_1(sec_lines)

        clean_title = _strip_source_tags(sec_title)

        # Section 11: Anticipated Q and A pairs
        if sec_num.startswith("11."):
            audience = _infer_audience(sec_num)
            topic = _infer_topic(sec_num, clean_title)
            # Join wrapped lines tolerantly, split on Q:
            joined = "\n".join(sec_lines)
            qa_matches = re.finditer(
                r"Q:\s*(.+?)(?:\r?\n|\s+)A:\s*(.+?)(?=(?:\r?\nQ:|\Z))",
                joined,
                flags=re.DOTALL,
            )
            for qm in qa_matches:
                q_text = re.sub(r"\s+", " ", qm.group(1)).strip()
                a_text = re.sub(r"\s+", " ", qm.group(2)).strip()
                qa_counter += 1
                qa_id = f"qa_{sec_num.replace('.', '_')}_{qa_counter}"
                show_name = _extract_show_name(sec_num, clean_title, f"{q_text} {a_text}")
                qa_rec = {
                    "qa_id": qa_id,
                    "section": sec_num,
                    "section_title": clean_title,
                    "question": q_text,
                    "answer": a_text,
                    "audience": audience,
                    "topic": topic,
                    "show_name": show_name,
                }
                qa_records.append(qa_rec)

                # Golden answer selection
                q_low = q_text.lower().rstrip("?.!")
                if any(pat in q_low for pat in GOLDEN_QUESTION_PATTERNS) and sec_num in {"11.1", "11.2", "11.6"}:
                    golden_answers.append({
                        "id": qa_id,
                        "question": q_text,
                        "answer": a_text,
                        "section": sec_num,
                        "audience": audience,
                        "topic": topic,
                    })

                # Two vectors per QA record: question alone, and question+answer
                chunk_counter += 1
                chunks.append({
                    "id": f"{qa_id}_q",
                    "text": q_text,
                    "metadata": {
                        "section": sec_num,
                        "topic": topic,
                        "audience": audience,
                        "source_type": "qa",
                        "show_name": show_name,
                        "record_type": "qa_question",
                        "qa_id": qa_id,
                    },
                })
                chunk_counter += 1
                qa_full_text = f"Q: {q_text} A: {a_text}"
                chunks.append({
                    "id": f"{qa_id}_full",
                    "text": qa_full_text,
                    "metadata": {
                        "section": sec_num,
                        "topic": topic,
                        "audience": audience,
                        "source_type": "qa",
                        "show_name": show_name,
                        "record_type": "qa_full",
                        "qa_id": qa_id,
                    },
                })
            continue

        # Sections 1..10, 12, 13: bullets, numbered items, paragraphs, and tables
        table_headers: list[str] = []
        in_table = False
        sub_context = ""

        for raw_line in sec_lines:
            s = raw_line.strip()
            if not s:
                in_table = False
                table_headers = []
                continue

            if s.startswith("**") and s.endswith("**") and not s.startswith("**Calls to action"):
                sub_context = s.strip("* ").strip()
                continue

            # Markdown table handling: one chunk per row
            if s.startswith("|"):
                cols = [c.strip() for c in s.strip("|").split("|")]
                if all(set(c) <= {"-", ":"} for c in cols if c):
                    continue
                if not in_table:
                    table_headers = cols
                    in_table = True
                    continue
                row_pairs = [f"{h}: {v}" for h, v in zip(table_headers, cols) if v]
                row_text = "; ".join(row_pairs)
                src_type = _detect_source_type(row_text, sec_num, sec_title)
                clean_row = _strip_source_tags(row_text)
                show_name = _extract_show_name(sec_num, clean_title, clean_row)
                prefix = f"[Section {sec_num} - {clean_title}" + (f" | {show_name}]" if show_name else "]")
                for c_txt in _split_to_max_words(prefix, clean_row, max_words=80):
                    chunk_counter += 1
                    chunks.append({
                        "id": f"cjn_sec{sec_num.replace('.', '_')}_{chunk_counter}",
                        "text": c_txt,
                        "metadata": {
                            "section": sec_num,
                            "topic": _infer_topic(sec_num, clean_title, clean_row),
                            "audience": _infer_audience(sec_num, clean_row),
                            "source_type": src_type,
                            "show_name": show_name,
                            "record_type": "chunk",
                            "qa_id": "",
                        },
                    })
                continue

            in_table = False
            table_headers = []

            src_type = _detect_source_type(s, sec_num, sec_title)
            clean_body = _strip_source_tags(re.sub(r"^(?:[-*]|\d+\.)\s+", "", s))
            if not clean_body:
                continue

            show_name = _extract_show_name(sec_num, clean_title, clean_body)
            ctx_parts = [f"Section {sec_num} - {clean_title}"]
            if show_name and show_name.lower() not in clean_title.lower():
                ctx_parts.append(show_name)
            if sub_context:
                ctx_parts.append(_strip_source_tags(sub_context))
            prefix = "[" + " | ".join(ctx_parts) + "]"

            aud = _infer_audience(sec_num, f"{sub_context} {clean_body}")
            top = _infer_topic(sec_num, clean_title, clean_body)

            for c_txt in _split_to_max_words(prefix, clean_body, max_words=80):
                chunk_counter += 1
                chunks.append({
                    "id": f"cjn_sec{sec_num.replace('.', '_')}_{chunk_counter}",
                    "text": c_txt,
                    "metadata": {
                        "section": sec_num,
                        "topic": top,
                        "audience": aud,
                        "source_type": src_type,
                        "show_name": show_name,
                        "record_type": "chunk",
                        "qa_id": "",
                    },
                })

    return chunks, qa_records, golden_answers


def validate_index(chunks: list[dict[str, Any]]) -> None:
    """Validate chunk word lengths, metadata completeness, and Section 14 exclusion."""
    if not chunks:
        raise ValueError("No chunks produced during ingestion.")

    for ch in chunks:
        meta = ch.get("metadata") or {}
        for key in REQUIRED_METADATA_KEYS:
            if key not in meta:
                raise ValueError(f"Chunk {ch.get('id')} missing required metadata key: {key}")

        sec = str(meta["section"])
        if sec == "14" or sec.startswith("14."):
            raise AssertionError(f"Section 14 content leaked into index: {ch.get('id')}")

        txt = ch.get("text", "")
        if "points to confirm" in txt.lower() or "internal notes" in txt.lower():
            raise AssertionError(f"Section 14 wording leaked into chunk {ch.get('id')}")

        wc = len(txt.split())
        if meta["record_type"] == "chunk" and wc > 120:
            raise ValueError(f"Chunk {ch.get('id')} exceeds 120 words ({wc} words): {txt[:80]}")


def rebuild_index(verbose: bool = True) -> dict[str, Any]:
    """Rebuild Chroma cjn_knowledge collection, BM25 index, QA records, golden set, and brief."""
    chunks, qa_records, golden_answers = parse_master_document()
    validate_index(chunks)

    # Save JSON artifacts & brief
    QA_RECORDS_PATH.write_text(json.dumps(qa_records, indent=2, ensure_ascii=False), encoding="utf-8")
    GOLDEN_ANSWERS_PATH.write_text(json.dumps(golden_answers, indent=2, ensure_ascii=False), encoding="utf-8")
    CHUNKS_CACHE_PATH.write_text(json.dumps(chunks, indent=2, ensure_ascii=False), encoding="utf-8")
    build_brief()

    # Build BM25 over chunks (excluding duplicate qa_question-only docs or keeping all with qa_id)
    bm25_docs = [c for c in chunks if c["metadata"]["record_type"] != "qa_question"]
    bm25 = BM25Index(bm25_docs)
    with open(BM25_INDEX_PATH, "wb") as f:
        pickle.dump(bm25, f)

    # Rebuild Chroma collection cleanly
    client = get_chroma_client()
    for old_name in ("marketing_knowledge", COLLECTION_NAME):
        try:
            client.delete_collection(old_name)
        except Exception:
            pass

    collection = get_or_create_collection(client)
    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        collection.add(
            ids=[c["id"] for c in batch],
            documents=[c["text"] for c in batch],
            metadatas=[c["metadata"] for c in batch],
        )

    sec_counts = Counter(c["metadata"]["section"] for c in chunks)
    aud_counts = Counter(c["metadata"]["audience"] for c in chunks)

    summary = {
        "total_vectors": len(chunks),
        "qa_records": len(qa_records),
        "golden_answers": len(golden_answers),
        "bm25_docs": len(bm25_docs),
        "by_section": dict(sorted(sec_counts.items())),
        "by_audience": dict(sorted(aud_counts.items())),
    }

    if verbose:
        print(f"Rebuilt Chroma collection '{COLLECTION_NAME}' with {len(chunks)} vectors.")
        print(f"QA records: {len(qa_records)} | Golden answers: {len(golden_answers)} | BM25 docs: {len(bm25_docs)}")
        print("Counts by section:", summary["by_section"])
        print("Counts by audience:", summary["by_audience"])

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CJN Knowledge Base Ingestion")
    parser.add_argument("--rebuild", action="store_true", help="Delete and rebuild cjn_knowledge from scratch")
    args = parser.parse_args()
    rebuild_index(verbose=True)
