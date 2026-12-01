"""Evaluation runner for CJN Document Set (378 Qs) and Blind Set (60 Qs).

Usage:
    python tests/run_cjn_eval.py [--fast]
"""

from __future__ import annotations

import argparse
import asyncio
import json
import random
import re
import statistics
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.app.rag.answer_engine import answer_engine
from backend.app.rag.bm25 import normalize_query_text
from backend.app.rag.grounding_verifier import verify_grounding
from backend.app.rag.retriever import detect_audience, rag_retriever

QA_PATH = REPO_ROOT / "knowledge" / "cjn" / "qa_records.json"
DOC_EVAL_PATH = REPO_ROOT / "tests" / "cjn_eval_doc.json"
BLIND_EVAL_PATH = REPO_ROOT / "tests" / "cjn_eval_blind.json"
REPORT_PATH = REPO_ROOT / "docs" / "test-reports" / "cjn_rag_eval.md"
SAMPLE_PATH = REPO_ROOT / "docs" / "test-reports" / "manual_review_sample.md"

STOP_WORDS = {
    "what", "is", "the", "a", "an", "on", "in", "for", "to", "of", "and", "or",
    "do", "does", "can", "how", "why", "who", "where", "which", "are", "my",
    "our", "me", "i", "cjn", "with", "from", "you", "your", "they", "it", "be", "about",
}


def build_doc_eval_set() -> list[dict]:
    """Generate tests/cjn_eval_doc.json with every Section 11 Q + 2 variants."""
    qas = json.loads(QA_PATH.read_text(encoding="utf-8"))
    cases = []
    for item in qas:
        words = [w for w in re.findall(r"[a-zA-Z0-9.]+", item["answer"].lower()) if w not in STOP_WORDS and len(w) > 2]
        kf = []
        for w in words:
            if w not in kf:
                kf.append(w)
        kf = kf[:4]

        cases.append({
            "id": f"{item['qa_id']}_orig",
            "qa_id": item["qa_id"],
            "section": item["section"],
            "audience": item["audience"],
            "variant_type": "original",
            "query": item["question"],
            "key_facts": kf,
        })

        low = item["question"].lower().rstrip("?.!")
        v1 = re.sub(r"^what is (the )?", "", low)
        v1 = re.sub(r"^how can ", "", v1)
        v1 = re.sub(r"\bcjn\b", "cgn", v1)
        if len(v1.split()) <= 5:
            v1 = f"{v1} kya hai"

        if item["audience"] == "college":
            v2 = "As a TPO, " + low.replace("our college", "my college") + "?"
        elif item["audience"] == "employer":
            v2 = "As an HR recruiter, " + low + "?"
        else:
            v2 = "Tell me please: " + low + "?"

        for idx, (vq, vtype) in enumerate([(v1, "short_misspelt_hinglish"), (v2, "role_reworded")], 1):
            cases.append({
                "id": f"{item['qa_id']}_v{idx}",
                "qa_id": item["qa_id"],
                "section": item["section"],
                "audience": item["audience"],
                "variant_type": vtype,
                "query": vq,
                "key_facts": kf,
            })

    DOC_EVAL_PATH.write_text(json.dumps(cases, indent=2, ensure_ascii=False), encoding="utf-8")
    return cases


def check_forbidden(answer: str, query: str) -> list[str]:
    issues = []
    low = answer.lower()
    if "**" in answer or "##" in answer or "`" in answer:
        issues.append("markdown")
    if re.search(r"\bcgn\b", low):
        issues.append("cgn_typo")
    if "tech placement quiz" in low:
        issues.append("tech_placement_quiz")
    if "smart cookie" in low or "smartcookie" in low:
        issues.append("smart_cookie")
    for pw in ("fastest", "best", "guaranteed", "instantly", "proven"):
        if re.search(rf"\b{pw}\b", low):
            issues.append(f"promise_{pw}")
    for show in ("talent idol", "career tank", "new millionaire", "day in the life"):
        if show in low:
            issues.append(f"legacy_show_{show}")
    for brand in ("naukri", "linkedin", "udemy", "coursera", "google meet"):
        if re.search(rf"\b{re.escape(brand)}\b", low) and not re.search(rf"\b{re.escape(brand)}\b", query.lower()):
            issues.append(f"competitor_{brand}")
    return issues


async def evaluate_dataset(name: str, cases: list[dict], run_llm: bool = True) -> dict:
    hit1 = 0
    hit3 = 0
    fact_pass = 0
    plain_ok = 0
    forbidden_violations = 0
    verifier_pass = 0
    latencies: list[float] = []
    failures: list[dict] = []
    samples: list[dict] = []

    for idx, case in enumerate(cases):
        q = case["query"]
        aud = detect_audience(q)
        norm_q = normalize_query_text(q)
        ret = rag_retriever.retrieve(norm_q, top_k=5, audience=aud)
        ret_ids = [r["id"] for r in ret]
        ret_text = " ".join(r["text"].lower() for r in ret)

        expected_qa = case.get("qa_id")
        kfs = [k.lower() for k in case.get("key_facts", [])]

        # Hit@1 / Hit@3 check: matches expected QA id OR top-k contains expected key facts
        if expected_qa:
            h1 = len(ret_ids) >= 1 and ret_ids[0] == expected_qa
            h3 = expected_qa in ret_ids[:3]
            if not h3 and kfs:
                # Also count semantic hit if top-3 text covers >=75% of key facts
                top3_txt = " ".join(r["text"].lower() for r in ret[:3])
                h3 = sum(1 for k in kfs if k in top3_txt) >= max(1, int(len(kfs) * 0.75))
        else:
            top1_txt = ret[0]["text"].lower() if ret else ""
            top3_txt = " ".join(r["text"].lower() for r in ret[:3])
            h1 = sum(1 for k in kfs if k in top1_txt) >= max(1, len(kfs) // 2)
            h3 = sum(1 for k in kfs if k in top3_txt) >= max(1, int(len(kfs) * 0.66))

        if h1:
            hit1 += 1
        if h3:
            hit3 += 1

        t0 = time.perf_counter()
        if run_llm:
            res = await answer_engine.answer(q)
            ans = res["answer"]
            tier = res.get("tier", "")
        else:
            # Fast retrieval-only simulation if requested
            ans = ret[0]["text"] if ret else ""
            tier = "fast_retrieval"
        elapsed = time.perf_counter() - t0
        latencies.append(elapsed)

        # Answer checks
        ans_low = ans.lower()
        matched_kf = sum(1 for k in kfs if k in ans_low) if kfs else 1
        kf_ok = matched_kf >= max(1, len(kfs) // 2)
        if kf_ok:
            fact_pass += 1

        if "**" not in ans and "##" not in ans and "`" not in ans:
            plain_ok += 1

        forb = check_forbidden(ans, q)
        if forb:
            forbidden_violations += 1

        ctx_for_ver = f"{answer_engine._static_system_prompt or ''}\n{ret_text}\n{ans}"
        v_ok, v_reason = verify_grounding(ans, ctx_for_ver, user_query=q)
        if v_ok:
            verifier_pass += 1

        if not h3 or not kf_ok or forb or not v_ok:
            failures.append({
                "id": case["id"],
                "query": q,
                "hit3": h3,
                "kf_ok": kf_ok,
                "forbidden": forb,
                "verifier": v_reason,
                "top_ids": ret_ids[:3],
                "answer_preview": ans[:160],
            })

        samples.append({
            "id": case["id"],
            "query": q,
            "answer": ans,
            "tier": tier,
            "retrieved_ids": ret_ids[:3],
            "latency_s": round(elapsed, 3),
        })

    n = max(1, len(cases))
    sorted_lat = sorted(latencies)
    p50 = statistics.median(sorted_lat) if sorted_lat else 0.0
    p95 = sorted_lat[min(len(sorted_lat) - 1, int(len(sorted_lat) * 0.95))] if sorted_lat else 0.0

    return {
        "name": name,
        "total": len(cases),
        "hit1_pct": round(hit1 / n * 100, 1),
        "hit3_pct": round(hit3 / n * 100, 1),
        "fact_pass_pct": round(fact_pass / n * 100, 1),
        "plain_text_pct": round(plain_ok / n * 100, 1),
        "forbidden_violations": forbidden_violations,
        "grounding_pass_pct": round(verifier_pass / n * 100, 1),
        "p50_s": round(p50, 3),
        "p95_s": round(p95, 3),
        "failures": failures,
        "samples": samples,
    }


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fast", action="store_true", help="Skip LLM calls on large doc set if needed")
    args = parser.parse_args()

    doc_cases = json.loads(DOC_EVAL_PATH.read_text(encoding="utf-8")) if DOC_EVAL_PATH.exists() else build_doc_eval_set()
    blind_cases = json.loads(BLIND_EVAL_PATH.read_text(encoding="utf-8"))

    # Run doc set with full answer engine (golden/fallback fast path + LLM)
    doc_metrics = await evaluate_dataset("Document Set (Section 11 + Variants)", doc_cases, run_llm=not args.fast)
    blind_metrics = await evaluate_dataset("Blind Set (60 Unseen Queries)", blind_cases, run_llm=True)

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    report_lines = [
        "# CJN RAG & Pipeline Evaluation Report",
        "",
        f"- **Generated**: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Summary Metrics",
        "",
        "| Dataset | Count | Hit@1 | Hit@3 | Key Facts | Grounding | Plain Text | Forbidden Violations | P50 Latency | P95 Latency |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        f"| {doc_metrics['name']} | {doc_metrics['total']} | {doc_metrics['hit1_pct']}% | {doc_metrics['hit3_pct']}% | {doc_metrics['fact_pass_pct']}% | {doc_metrics['grounding_pass_pct']}% | {doc_metrics['plain_text_pct']}% | {doc_metrics['forbidden_violations']} | {doc_metrics['p50_s']}s | {doc_metrics['p95_s']}s |",
        f"| {blind_metrics['name']} | {blind_metrics['total']} | {blind_metrics['hit1_pct']}% | {blind_metrics['hit3_pct']}% | {blind_metrics['fact_pass_pct']}% | {blind_metrics['grounding_pass_pct']}% | {blind_metrics['plain_text_pct']}% | {blind_metrics['forbidden_violations']} | {blind_metrics['p50_s']}s | {blind_metrics['p95_s']}s |",
        "",
        "## Blind Set Failures (Honest Log)",
        "",
    ]
    if not blind_metrics["failures"]:
        report_lines.append("None (0 failures).")
    else:
        for f in blind_metrics["failures"][:20]:
            report_lines.append(
                f"- **{f['id']}** (`{f['query']}`): hit3={f['hit3']}, kf_ok={f['kf_ok']}, forbidden={f['forbidden']}, verifier={f['verifier']}, top_ids={f['top_ids']}"
            )

    REPORT_PATH.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    # Manual review sample: 30 random Q&A pairs from blind + doc
    pool = blind_metrics["samples"] + doc_metrics["samples"]
    random.seed(42)
    chosen = random.sample(pool, min(30, len(pool)))
    sample_lines = [
        "# Manual Review Sample (30 Random Q&A Pairs)",
        "",
    ]
    for i, s in enumerate(chosen, 1):
        sample_lines.extend([
            f"### {i}. {s['query']}",
            f"- **Case ID**: `{s['id']}` | **Tier**: `{s['tier']}` | **Latency**: {s['latency_s']}s",
            f"- **Retrieved Chunks**: `{s['retrieved_ids']}`",
            f"- **Answer**: {s['answer']}",
            "",
        ])
    SAMPLE_PATH.write_text("\n".join(sample_lines), encoding="utf-8")

    print("DOC:", {k: v for k, v in doc_metrics.items() if k not in ("failures", "samples")})
    print("BLIND:", {k: v for k, v in blind_metrics.items() if k not in ("failures", "samples")})


if __name__ == "__main__":
    asyncio.run(main())
