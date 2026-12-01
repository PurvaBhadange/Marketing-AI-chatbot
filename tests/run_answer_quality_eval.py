"""40-Query Blind v2 Evaluation + 20-Query 3x Reliability & Persuasion Benchmark.

Usage:
    python tests/run_answer_quality_eval.py
"""

from __future__ import annotations

import asyncio
import json
import random
import re
import sys
import time
from collections import defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.app.rag.answer_engine import answer_engine
from backend.app.rag.verify_flagship import PROMISE_WORDS

BLIND_PATH = REPO_ROOT / "tests" / "cjn_blind_v2.json"
REPORT_PATH = REPO_ROOT / "docs" / "test-reports" / "answer_quality_report.md"
REVIEW_SHEET_PATH = REPO_ROOT / "docs" / "test-reports" / "answer_review_sheet.md"

FORBIDDEN_PATTERNS = [
    r"\*\*",
    r"##",
    r"`",
    r"\bcgn\b",
    r"tech placement quiz",
    r"(?:^|\s)(?:Q:|A:|Next step:)",
    r"\bcaptured\b",
    r"watch your project showcase",
    r"watch the ai interview",
    r"^i can provide that information",
    r"^great question",
]


def _check_persuasion(query_obj: dict, res: dict, prev_closing: str | None, prev_cta_label: str | None) -> tuple[bool, list[str]]:
    issues: list[str] = []
    ans = (res.get("answer") or "").strip()
    low = ans.lower()
    closing = (res.get("bridge") or "").strip()
    chips = res.get("follow_up_chips") or []
    aud = query_obj["audience"]
    expect = query_obj.get("expect_tier", "any_valid")

    if expect == "tier_4_unknown":
        if res.get("tier") != "tier_4_unknown":
            issues.append(f"expected tier_4_unknown, got {res.get('tier')}")
        if "ask" not in low and "team" not in low and "not listed" not in low and "not confirmed" not in low:
            issues.append("missing honest gap acknowledgement")
        return len(issues) == 0, issues

    # Valid CJN answer checks
    words = ans.split()
    if len(words) < 40:
        issues.append(f"too_short({len(words)}w)")

    lines = [l.strip() for l in ans.splitlines() if l.strip()]
    bullets = [l for l in lines if l.startswith("- ")]
    if len(bullets) < 2:
        issues.append(f"few_bullets({len(bullets)})")

    if not closing:
        issues.append("missing_closing")
    elif prev_closing and closing == prev_closing:
        issues.append("repeated_closing")

    if not chips or len(chips) < 2:
        issues.append(f"few_chips({len(chips)})")

    if prev_cta_label and res.get("cta_label") == prev_cta_label:
        issues.append("repeated_cta_label")

    for pw in PROMISE_WORDS:
        if re.search(rf"\b{pw}\b", low):
            issues.append(f"promise_word:{pw}")

    for pat in FORBIDDEN_PATTERNS:
        if re.search(pat, low, re.IGNORECASE | re.MULTILINE):
            issues.append(f"forbidden:{pat}")

    if aud in ("college", "employer"):
        if aud == "college" and not any(k in low for k in ("college", "tpo", "campus", "placement", "student")):
            issues.append("weak_college_framing")
        if aud == "employer" and not any(k in low for k in ("employer", "company", "hiring", "candidate", "jd", "jnn", "recruiter")):
            issues.append("weak_employer_framing")

    return len(issues) == 0, issues


async def main() -> int:
    queries = json.loads(BLIND_PATH.read_text(encoding="utf-8"))
    assert len(queries) == 40, f"Expected 40 blind v2 queries, got {len(queries)}"

    results = []
    latencies_flagship_ms = []
    latencies_llm_ms = []
    support_scores_flagship = []
    support_scores_llm = []
    persuasion_passes = 0
    forbidden_hits = 0

    prev_closing_by_aud: dict[str, str | None] = {}
    prev_cta_by_aud: dict[str, str | None] = {}

    for idx, qobj in enumerate(queries):
        sid = f"eval_v2_{qobj['audience']}"
        t0 = time.perf_counter()
        res = await answer_engine.answer(qobj["query"], session_id=sid)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        tier = res.get("tier", "unknown")
        sup = float(res.get("support_score", 1.0))
        if tier in ("tier_1_flagship", "tier_1_redirect", "tier_4_unknown"):
            latencies_flagship_ms.append(elapsed_ms)
            support_scores_flagship.append(sup)
        else:
            latencies_llm_ms.append(elapsed_ms)
            support_scores_llm.append(sup)

        ok_p, issues = _check_persuasion(
            qobj,
            res,
            prev_closing_by_aud.get(qobj["audience"]),
            prev_cta_by_aud.get(qobj["audience"]),
        )
        if ok_p:
            persuasion_passes += 1
        if any(i.startswith("forbidden:") or i.startswith("promise_word:") for i in issues):
            forbidden_hits += 1

        prev_closing_by_aud[qobj["audience"]] = res.get("bridge")
        prev_cta_by_aud[qobj["audience"]] = res.get("cta_label")

        results.append({
            "id": qobj["id"],
            "audience": qobj["audience"],
            "query": qobj["query"],
            "tier": tier,
            "card_id": res.get("card_id"),
            "support_score": sup,
            "latency_ms": elapsed_ms,
            "persuasion_ok": ok_p,
            "issues": issues,
            "answer": res.get("answer", ""),
            "closing": res.get("bridge", ""),
            "cta_label": res.get("cta_label", ""),
            "chips": res.get("follow_up_chips", []),
        })

    # 20-query x 3 reliability benchmark
    rel_sample = queries[:20]
    rel_consistent = 0
    for qobj in rel_sample:
        card_ids = []
        tiers = []
        for rep in range(3):
            r = await answer_engine.answer(qobj["query"], session_id=f"rel3x_{qobj['id']}_{rep}")
            card_ids.append(r.get("card_id"))
            tiers.append(r.get("tier"))
        if len(set(card_ids)) == 1 and len(set(tiers)) == 1:
            rel_consistent += 1

    flagship_pct = round(100.0 * len([r for r in results if r["tier"] == "tier_1_flagship"]) / len(results), 1)
    persuasion_pct = round(100.0 * persuasion_passes / len(results), 1)
    rel_pct = round(100.0 * rel_consistent / len(rel_sample), 1)
    avg_flag_ms = round(sum(latencies_flagship_ms) / max(len(latencies_flagship_ms), 1), 1)
    p95_flag_ms = round(sorted(latencies_flagship_ms)[int(0.95 * (len(latencies_flagship_ms) - 1))], 1) if latencies_flagship_ms else 0.0
    avg_llm_ms = round(sum(latencies_llm_ms) / max(len(latencies_llm_ms), 1), 1) if latencies_llm_ms else 0.0
    avg_sup_flag = round(100.0 * sum(support_scores_flagship) / max(len(support_scores_flagship), 1), 1)
    avg_sup_llm = round(100.0 * sum(support_scores_llm) / max(len(support_scores_llm), 1), 1) if support_scores_llm else 100.0

    # Write detailed report
    report_lines = [
        "# CJN Answer Quality & Persuasion Benchmark (40 Blind v2 Queries + 20x3 Reliability)",
        "",
        "## Summary Metrics",
        "",
        f"- **Total Blind Queries**: {len(results)}",
        f"- **Flagship Hit Count**: {len([r for r in results if r['tier'] == 'tier_1_flagship'])}/{len(results)} ({flagship_pct}%)",
        f"- **Persuasion Check Pass Rate**: {persuasion_passes}/{len(results)} ({persuasion_pct}%)",
        f"- **Support Score (Flagship / Verified Static)**: {avg_sup_flag}%",
        f"- **Support Score (LLM / RAG Fallback)**: {avg_sup_llm}%",
        f"- **Forbidden Tokens / Promise Words**: {forbidden_hits}",
        f"- **20-Question x 3 Reliability Consistency**: {rel_consistent}/{len(rel_sample)} ({rel_pct}%)",
        f"- **Flagship/Static Latency**: avg {avg_flag_ms} ms, p95 {p95_flag_ms} ms",
        f"- **RAG/LLM Fallback Latency**: avg {avg_llm_ms} ms",
        "",
        "## Per-Query Breakdown",
        "",
        "| ID | Audience | Tier | Card / Source | Support | Latency (ms) | Persuasion | Issues |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        iss = ", ".join(r["issues"]) if r["issues"] else "none"
        report_lines.append(
            f"| `{r['id']}` | {r['audience']} | `{r['tier']}` | `{r['card_id']}` | {r['support_score']:.2f} | {r['latency_ms']} | {'PASS' if r['persuasion_ok'] else 'FAIL'} | {iss} |"
        )

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    # Write 25-row blind human review sheet with blank rating & action columns
    rng = random.Random(42)
    sample25 = rng.sample(results, 25)
    review_lines = [
        "# CJN Answer Quality Review Sheet (25 Sampled Blind Responses)",
        "",
        "Score each answer 1-5 on clarity, persuasion, and accuracy, and note any follow-up action.",
        "",
        "| # | Query ID | Audience | User Question | Answer Summary & Structure | Closing Line & CTA | Impressive (1-5) | Action / Notes |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(sample25, start=1):
        ans_clean = r["answer"].replace("\n", " / ").replace("|", "/")
        close_clean = f"{r['closing']} [{r['cta_label']}]".replace("|", "/")
        q_clean = r["query"].replace("|", "/")
        review_lines.append(
            f"| {i} | `{r['id']}` | {r['audience']} | {q_clean} | {ans_clean} | {close_clean} | | |"
        )
    REVIEW_SHEET_PATH.write_text("\n".join(review_lines) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "total": len(results),
                "flagship_pct": flagship_pct,
                "persuasion_passes": persuasion_passes,
                "persuasion_pct": persuasion_pct,
                "forbidden_hits": forbidden_hits,
                "reliability_3x": f"{rel_consistent}/{len(rel_sample)}",
                "avg_flagship_ms": avg_flag_ms,
                "p95_flagship_ms": p95_flag_ms,
                "avg_llm_ms": avg_llm_ms,
                "avg_support_flagship_pct": avg_sup_flag,
                "avg_support_llm_pct": avg_sup_llm,
            },
            indent=2,
        )
    )
    return 0 if (persuasion_pct >= 90.0 and forbidden_hits == 0 and rel_consistent == len(rel_sample)) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
