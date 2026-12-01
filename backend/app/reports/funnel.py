"""CJN Funnel Reporting CLI: Candidate, College, and Employer Funnels."""

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import func, select

from backend.app.core.database import AsyncSessionLocal
from backend.app.models.models import (
    AssessmentResultModel,
    EventModel,
    LeadModel,
    RedirectClickModel,
    SessionModel,
)

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
DEFAULT_REPORT_MD = str(REPO_ROOT / "docs" / "test-reports" / "funnel_report.md")
DEFAULT_METRICS_JSON = str(REPO_ROOT / "docs" / "test-reports" / "funnel_metrics.json")


async def generate_funnel_report(
    demo_seed: bool = False,
    output_md: str = DEFAULT_REPORT_MD,
    output_json: str = DEFAULT_METRICS_JSON,
) -> dict:
    """Compute candidate, college, and employer funnel conversion metrics."""
    os.makedirs(os.path.dirname(output_md), exist_ok=True)
    os.makedirs(os.path.dirname(output_json), exist_ok=True)

    is_demo_mode = demo_seed
    try:
        async with AsyncSessionLocal() as session:
            s_res = await session.execute(select(func.count(SessionModel.id)))
            total_sessions = s_res.scalar() or 0
            if total_sessions == 0 or demo_seed:
                is_demo_mode = True
                metrics = _generate_synthetic_metrics()
            else:
                metrics = await _compute_live_metrics(session)
    except Exception as e:
        print(f"Notice: Database access unavailable ({type(e).__name__}); using synthetic metrics.")
        is_demo_mode = True
        metrics = _generate_synthetic_metrics()

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    md_content = _build_markdown_report(metrics, is_demo_mode)
    with open(output_md, "w", encoding="utf-8") as f:
        f.write(md_content)

    print(f"Funnel report generated at {output_md}")
    return metrics


def _generate_synthetic_metrics() -> dict:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "is_demo": True,
        "total_sessions": 240,
        "candidate_funnel": {
            "sessions": 165,
            "readiness_checks_completed": 102,
            "cta_clicks": 48,
            "leads_submitted": 28,
            "conversion_rate_pct": 29.1,
        },
        "college_funnel": {
            "sessions": 42,
            "plans_generated": 24,
            "leads_submitted": 14,
            "conversion_rate_pct": 33.3,
        },
        "employer_funnel": {
            "sessions": 33,
            "plans_generated": 19,
            "leads_submitted": 11,
            "conversion_rate_pct": 33.3,
        },
        "ab_testing": {
            "variant_a": {"impressions": 120, "clicks": 32, "ctr_pct": 26.7},
            "variant_b": {"impressions": 120, "clicks": 38, "ctr_pct": 31.7},
        },
    }


async def _compute_live_metrics(session) -> dict:
    total_sessions = (await session.execute(select(func.count(SessionModel.id)))).scalar() or 0
    total_assess = (await session.execute(select(func.count(AssessmentResultModel.id)))).scalar() or 0
    total_clicks = (await session.execute(select(func.count(RedirectClickModel.id)))).scalar() or 0
    leads = (await session.execute(select(LeadModel))).scalars().all()

    cand_leads = sum(1 for l in leads if (l.lead_type or "").lower() in ("candidate", "job", "student"))
    col_leads = sum(1 for l in leads if (l.lead_type or "").lower() in ("college", "teacher", "tpo"))
    emp_leads = sum(1 for l in leads if (l.lead_type or "").lower() in ("employer", "company", "hr"))

    events = (await session.execute(select(EventModel))).scalars().all()
    cand_sess = sum(1 for e in events if (e.path_name or "") in ("candidate", "job"))
    col_sess = sum(1 for e in events if (e.path_name or "") in ("college", "teacher"))
    emp_sess = sum(1 for e in events if (e.path_name or "") == "employer")

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "is_demo": False,
        "total_sessions": total_sessions,
        "candidate_funnel": {
            "sessions": cand_sess,
            "readiness_checks_completed": total_assess,
            "cta_clicks": total_clicks,
            "leads_submitted": cand_leads,
            "conversion_rate_pct": round((cand_leads / cand_sess * 100), 1) if cand_sess else 0.0,
        },
        "college_funnel": {
            "sessions": col_sess,
            "leads_submitted": col_leads,
            "conversion_rate_pct": round((col_leads / col_sess * 100), 1) if col_sess else 0.0,
        },
        "employer_funnel": {
            "sessions": emp_sess,
            "leads_submitted": emp_leads,
            "conversion_rate_pct": round((emp_leads / emp_sess * 100), 1) if emp_sess else 0.0,
        },
    }


def _build_markdown_report(m: dict, is_demo: bool) -> str:
    mode = "Demo Seed" if is_demo else "Live Database"
    return (
        f"# CJN Conversion Funnel Report ({mode})\n\n"
        f"- **Generated**: {m['timestamp']}\n"
        f"- **Total Sessions**: {m['total_sessions']}\n\n"
        f"## Candidate Funnel\n"
        f"- Sessions: {m['candidate_funnel']['sessions']}\n"
        f"- Readiness Checks: {m['candidate_funnel']['readiness_checks_completed']}\n"
        f"- CTA Clicks: {m['candidate_funnel']['cta_clicks']}\n"
        f"- Candidate Leads: {m['candidate_funnel']['leads_submitted']}\n\n"
        f"## College Funnel\n"
        f"- Sessions: {m['college_funnel']['sessions']}\n"
        f"- College Leads: {m['college_funnel']['leads_submitted']}\n\n"
        f"## Employer Funnel\n"
        f"- Sessions: {m['employer_funnel']['sessions']}\n"
        f"- Employer Leads: {m['employer_funnel']['leads_submitted']}\n"
    )


if __name__ == "__main__":
    import asyncio
    parser = argparse.ArgumentParser(description="CJN Funnel Report Generator")
    parser.add_argument("--demo-seed", action="store_true")
    args = parser.parse_args()
    asyncio.run(generate_funnel_report(demo_seed=args.demo_seed))
