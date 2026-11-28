import os
import sys
import logging
from pathlib import Path
from datetime import datetime, timezone
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
REPORT_PATH = REPO_ROOT / "docs" / "test-reports" / "unanswered_questions.md"
REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def generate_unanswered_report():
    """
    Module M-A: Unanswered Questions Report CLI.
    Extracts unanswered questions captured via 'Ask the Team' lead submissions
    and low-confidence Tier 4 fallbacks.
    Outputs docs/test-reports/unanswered_questions.md.
    """
    import socket
    from backend.app.core.config import settings

    def db_reachable(host=settings.DB_HOST, port=settings.DB_PORT, timeout=0.3):
        try:
            with socket.create_connection((host, port), timeout=timeout):
                return True
        except OSError:
            return False

    leads = []
    events = []

    if db_reachable():
        try:
            from backend.app.core.database import AsyncSessionLocal
            from sqlalchemy import select
            from backend.app.models.models import LeadModel, EventModel

            async with AsyncSessionLocal() as db:
                lead_stmt = select(LeadModel).where(LeadModel.lead_type == "question").order_by(LeadModel.created_at.desc())
                lead_res = await db.execute(lead_stmt)
                leads = lead_res.scalars().all()

                event_stmt = select(EventModel).where(
                    EventModel.event_type.in_(["unanswered_question", "ask_the_team_clicked", "low_confidence_fallback"])
                ).order_by(EventModel.created_at.desc()).limit(50)
                event_res = await db.execute(event_stmt)
                events = event_res.scalars().all()
        except Exception as e:
            logger.warning("Database query failed (%s). Using synthetic/empty audit log.", e)
    else:
        logger.info("Database not reachable in current environment. Generating report structure.")

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [
        "# Unanswered Questions & Product Team Escalations Report",
        "",
        f"**Generated**: {timestamp}  ",
        f"**Total Escalated Questions**: {len(leads)}  ",
        f"**Total Low-Confidence Events**: {len(events)}  ",
        "",
        "---",
        "",
        "## 1. Questions Escalated via 'Ask the Team' Form",
        "",
        "| Date | Session ID | Topic / Query | Contact Provided | Status |",
        "|---|---|---|:---:|:---:|",
    ]

    if leads:
        for l in leads:
            date_str = l.created_at.strftime("%Y-%m-%d %H:%M") if l.created_at else "Recent"
            meta = l.lead_metadata or {}
            q_text = meta.get("question", "Inquiry submitted")
            has_contact = "Yes (Consent)" if (l.email or l.phone) else "Anonymous"
            lines.append(f"| {date_str} | `{l.session_id[:8]}...` | {q_text} | {has_contact} | Pending Product Review |")
    else:
        lines.append("| - | - | *No unanswered user questions logged yet.* | - | Clean |")

    lines.extend([
        "",
        "---",
        "",
        "## 2. Low-Confidence Triggers (Tier 4 Fallbacks)",
        "",
        "| Date | Event Type | Query Excerpt | Path |",
        "|---|---|---|---|",
    ])

    if events:
        for ev in events:
            ev_date = ev.created_at.strftime("%Y-%m-%d %H:%M") if ev.created_at else "Recent"
            prop = ev.payload_json or {}
            query_snip = prop.get("query", prop.get("question", "N/A"))[:50]
            path_name = ev.path_name or "chat"
            lines.append(f"| {ev_date} | `{ev.event_type}` | {query_snip} | {path_name} |")
    else:
        lines.append("| - | - | *No low-confidence triggers recorded.* | - |")

    lines.extend([
        "",
        "---",
        "",
        "## 3. Product Team Action Items",
        "",
        "1. **Audit New Queries**: Review above questions weekly to identify new features or clarification needed.",
        "2. **Add Answer Cards**: For repetitive queries, create new verified answer cards in `knowledge/answer_cards/` with source citations.",
        "3. **Contact Follow-ups**: Follow up with users who explicitly opted in and consented to contact for specific platform questions."
    ])

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Unanswered report written to %s", REPORT_PATH)
    print(f"Report written to {REPORT_PATH}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(generate_unanswered_report())
