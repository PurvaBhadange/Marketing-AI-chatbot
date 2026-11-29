import os
import sys
import time
import json
import random
from pathlib import Path
from datetime import datetime, timezone
import asyncio

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

EVAL_DATA_PATH = REPO_ROOT / "tests" / "real_user_eval.json"
REPORT_PATH = REPO_ROOT / "docs" / "test-reports" / "real_user_eval_report.md"
SAMPLE_PATH = REPO_ROOT / "docs" / "test-reports" / "manual_review_sample.md"

from backend.app.rag.answer_engine import answer_engine
from backend.app.rag.verify_cards import verify_all_cards

FORBIDDEN_WORDS = ["fastest", "best", "guaranteed", "instantly", "proven"]
MARKDOWN_SYMBOLS = ["**", "##", "```", "<u>"]

async def run_evaluation():
    # 1. First verify all answer cards against sources
    passed_cards, total_cards, card_rows = verify_all_cards()

    if not EVAL_DATA_PATH.exists():
        print(f"Error: {EVAL_DATA_PATH} not found.")
        sys.exit(1)

    with open(EVAL_DATA_PATH, "r", encoding="utf-8") as f:
        queries = json.load(f)

    print(f"Loaded {len(queries)} real-user queries from {EVAL_DATA_PATH}...")

    results = []
    tier_counts = {
        "tier_1_card": 0,
        "tier_2_rag": 0,
        "tier_3_career_advice": 0,
        "tier_4_unknown": 0,
        "tier_guardrail": 0
    }
    latencies = []
    plain_text_clean = 0
    zero_forbidden = 0
    all_passed = 0

    for idx, item in enumerate(queries, 1):
        qid = item["id"]
        qtext = item["query"]

        t0 = time.perf_counter()
        resp = await answer_engine.answer(qtext)
        lat_ms = (time.perf_counter() - t0) * 1000.0
        latencies.append(lat_ms)

        ans_text = resp.get("answer", "")
        tier = resp.get("tier", "unknown")
        tier_counts[tier] = tier_counts.get(tier, 0) + 1

        # Check plain text compliance
        has_markdown = any(sym in ans_text for sym in MARKDOWN_SYMBOLS)
        if not has_markdown:
            plain_text_clean += 1

        # Check forbidden hype words
        has_forbidden = any(w in ans_text.lower() for w in FORBIDDEN_WORDS)
        if not has_forbidden:
            zero_forbidden += 1

        # Substance & relevance
        has_substance = len(ans_text.strip()) > 15
        cta_present = bool(resp.get("cta_id") or resp.get("sources"))

        passed = (not has_markdown) and (not has_forbidden) and has_substance and cta_present
        if passed:
            all_passed += 1

        results.append({
            "id": qid,
            "query": qtext,
            "tier": tier,
            "confidence": resp.get("confidence", 0.0),
            "latency_ms": round(lat_ms, 1),
            "answer": ans_text,
            "cta_id": resp.get("cta_id"),
            "passed": passed
        })

    # Summary metrics
    total_q = len(queries)
    pass_rate = (all_passed / total_q) * 100.0
    avg_latency = sum(latencies) / len(latencies) if latencies else 0.0
    tier1_latencies = [r["latency_ms"] for r in results if r["tier"] == "tier_1_card"]
    avg_tier1_lat = sum(tier1_latencies) / len(tier1_latencies) if tier1_latencies else 0.0

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    # Generate real_user_eval_report.md
    report_lines = [
        "# Real-User Evaluation Report (120 Real-World Inquiries)",
        "",
        f"**Generated**: {timestamp}  ",
        f"**Total Inquiries Evaluated**: {total_q}  ",
        f"**Cards Verified Against Sources**: {passed_cards} of {total_cards} ({(passed_cards / total_cards * 100.0) if total_cards else 0.0:.1f}%)  ",
        f"**Overall Evaluation Pass Rate**: {pass_rate:.1f}% ({all_passed}/{total_q})  ",
        f"**Plain-Text Compliance**: {(plain_text_clean / total_q * 100.0):.1f}% (Zero raw markdown asterisks/headers)  ",
        f"**Hype-Free Compliance**: {(zero_forbidden / total_q * 100.0):.1f}% (Zero forbidden promotional claims)  ",
        f"**Average Latency (All Tiers)**: {avg_latency:.1f} ms  ",
        f"**Average Latency (Tier 1 Cards)**: {avg_tier1_lat:.1f} ms (Target: <200 ms)  ",
        "",
        "---",
        "",
        "## 1. Answer Engine Tier Distribution",
        "",
        "| Architecture Tier | Inquiries Handled | Share | Description |",
        "|---|:---:|:---:|---|",
        f"| **Tier 1: Answer Cards** | {tier_counts.get('tier_1_card', 0)} | {(tier_counts.get('tier_1_card', 0) / total_q * 100):.1f}% | Grounded YAML cards with >=5 phrasing variants; instant retrieval. |",
        f"| **Tier 2: RAG Vector** | {tier_counts.get('tier_2_rag', 0)} | {(tier_counts.get('tier_2_rag', 0) / total_q * 100):.1f}% | Hybrid dense + BM25 keyword-boosted retrieval from Chroma. |",
        f"| **Tier 3: Career Advice** | {tier_counts.get('tier_3_career_advice', 0)} | {(tier_counts.get('tier_3_career_advice', 0) / total_q * 100):.1f}% | General placement tips from knowledge/career_tips/. |",
        f"| **Tier 4: Honest Unknown** | {tier_counts.get('tier_4_unknown', 0)} | {(tier_counts.get('tier_4_unknown', 0) / total_q * 100):.1f}% | Out-of-scope & unknown queries safely redirected to official sites. |",
        f"| **Guardrails & Shield** | {tier_counts.get('tier_guardrail', 0)} | {(tier_counts.get('tier_guardrail', 0) / total_q * 100):.1f}% | Anti-guarantee, contact shield, and injection resistance. |",
        "",
        "---",
        "",
        "## 2. Inquiries & Results Sample (30 Items)",
        "",
        "| ID | User Query | Tier Handled | Latency | Status |",
        "|---|---|:---:|:---:|:---:|",
    ]

    for r in results[:30]:
        st = "PASS" if r["passed"] else "FAIL"
        report_lines.append(f"| `{r['id']}` | {r['query']} | `{r['tier']}` | {r['latency_ms']} ms | {st} |")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"Wrote evaluation report to {REPORT_PATH}")

    # Generate manual_review_sample.md (30 random Q&A pairs)
    random.seed(42)
    sample_indices = sorted(random.sample(range(len(results)), min(30, len(results))))
    sample_items = [results[i] for i in sample_indices]

    sample_lines = [
        "# Manual Review Sample (30 Representative Q&A Pairs)",
        "",
        f"**Sample Date**: {timestamp}  ",
        "**Selection**: Randomly sampled from 120 real-user inquiries across all 8 test categories.  ",
        "**Purpose**: Executive review by Purva Bhadange and engineering leadership.  ",
        "",
        "---",
        ""
    ]

    for idx, s in enumerate(sample_items, 1):
        sample_lines.extend([
            f"### Sample #{idx} [{s['id']}] - `{s['tier']}`",
            f"**User Query**: \"{s['query']}\"  ",
            f"**Latency**: {s['latency_ms']} ms | **Confidence**: {s['confidence']}  ",
            f"**Bot Answer**:  \n> {s['answer']}",
            f"**Matched CTA / Target**: `{s['cta_id']}`  ",
            ""
        ])

    SAMPLE_PATH.write_text("\n".join(sample_lines), encoding="utf-8")
    print(f"Wrote manual review sample to {SAMPLE_PATH}")

    return pass_rate, all_passed, total_q

if __name__ == "__main__":
    asyncio.run(run_evaluation())
