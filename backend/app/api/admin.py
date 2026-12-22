import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text

from backend.app.core.config import settings
from backend.app.core.database import get_db, AsyncSessionLocal
from backend.app.models.models import SessionModel, EventModel, LeadModel, FeedbackModel

admin_router = APIRouter()
security = HTTPBasic()


def verify_admin_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    if not settings.ADMIN_USER or not settings.ADMIN_PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin portal is disabled. Credentials not configured."
        )
    correct_username = secrets.compare_digest(credentials.username, settings.ADMIN_USER)
    correct_password = secrets.compare_digest(credentials.password, settings.ADMIN_PASSWORD)
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

@admin_router.get("/api/admin/metrics")
async def get_admin_metrics(username: str = Depends(verify_admin_credentials), db: AsyncSession = Depends(get_db)):
    """
    Module M-C: Insights Admin Metrics API.
    Protected by HTTP Basic Auth.
    Reports path traffic, CTA conversions, A/B performance, lead scores (zero PII).
    """
    total_sessions = 0
    total_leads = 0
    lead_temps = {"hot": 0, "warm": 0, "cold": 0}
    path_traffic = {"candidate": 0, "college": 0, "employer": 0, "exploring": 0}
    cta_stats = {
        "candidate_signup": {"shown": 0, "clicked": 0},
        "watch_live": {"shown": 0, "clicked": 0},
        "college_enquiry": {"shown": 0, "clicked": 0},
        "employer_enquiry": {"shown": 0, "clicked": 0},
    }
    ab_stats = {"variant_a": {"shown": 0, "clicked": 0}, "variant_b": {"shown": 0, "clicked": 0}}

    if db is None:
        raise HTTPException(status_code=503, detail="Metrics storage unavailable")
    total_sessions = await db.scalar(select(func.count(SessionModel.id)))
    leads = await db.execute(select(LeadModel.temperature, func.count()).where(
        LeadModel.consent.is_(True)).group_by(LeadModel.temperature))
    for temp, count in leads:
        total_leads += count
        lead_temps[temp if temp in lead_temps else "warm"] += count

    workflows = dict.fromkeys(("clarify", "troubleshoot", "resolved", "referral", "guidance", "unknown"), 0)
    payload = EventModel.payload_json
    fields = [EventModel.event_type] + [payload[k].astext for k in
              ("path", "workflow", "tier", "cta_id", "variant")]
    rows = await db.execute(select(*fields, func.count()).where(
        EventModel.event_type.in_(("query_answered", "cta_clicked", "cta_shown"))
    ).group_by(*fields))
    for event, path, flow, tier, cid, variant, count in rows:
        if event == "query_answered":
            if path in path_traffic:
                path_traffic[path] += count
            if tier == "tier_4_unknown":
                workflows["unknown"] += count
            elif flow in workflows:
                workflows[flow] += count
        if not cid:
            continue
        key = "clicked" if event == "cta_clicked" else "shown"
        if cid in cta_stats:
            cta_stats[cid][key] += count
        group = {"A": "variant_a", "B": "variant_b"}.get(variant, variant)
        if group in ab_stats:
            ab_stats[group][key] += count

    # Compute CTRs
    for cid, s in cta_stats.items():
        s["ctr"] = f"{(s['clicked'] / s['shown'] * 100):.1f}%" if s["shown"] > 0 else "0.0%"
    for v, s in ab_stats.items():
        s["ctr"] = f"{(s['clicked'] / s['shown'] * 100):.1f}%" if s["shown"] > 0 else "0.0%"

    return {
        "total_sessions": total_sessions,
        "total_leads": total_leads,
        "lead_temperatures": lead_temps,
        "path_traffic": path_traffic,
        "cta_performance": cta_stats,
        "ab_variant_performance": ab_stats,
        "assistance": workflows,
    }


@admin_router.get("/admin", response_class=HTMLResponse)
async def admin_dashboard_page(username: str = Depends(verify_admin_credentials)):
    """Module M-C: Insights Admin Web Dashboard."""
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Marketing Chatbot Insights Admin</title>
  <style>
    :root {
      --bg: #0f172a;
      --card-bg: #1e293b;
      --text: #f8fafc;
      --text-muted: #94a3b8;
      --primary: #3b82f6;
      --success: #10b981;
      --warning: #f59e0b;
      --border: #334155;
    }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      margin: 0;
      padding: 24px;
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 24px;
      padding-bottom: 16px;
      border-bottom: 1px solid var(--border);
    }
    h1 { margin: 0; font-size: 24px; font-weight: 600; }
    .badge {
      background: #0284c7;
      color: #fff;
      padding: 4px 10px;
      border-radius: 9999px;
      font-size: 12px;
      font-weight: 500;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }
    .card {
      background: var(--card-bg);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
    }
    .card-title {
      font-size: 13px;
      font-weight: 500;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 8px;
    }
    .card-val {
      font-size: 32px;
      font-weight: 700;
      color: var(--text);
    }
    .subtext {
      font-size: 13px;
      color: var(--text-muted);
      margin-top: 6px;
    }
    .table-container {
      background: var(--card-bg);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 24px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }
    th, td {
      padding: 12px 14px;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }
    th { color: var(--text-muted); font-weight: 500; }
    tr:last-child td { border-bottom: none; }
    .progress-bar {
      height: 8px;
      background: #334155;
      border-radius: 4px;
      overflow: hidden;
      margin-top: 6px;
    }
    .progress-fill {
      height: 100%;
      background: var(--primary);
    }
  </style>
</head>
<body>
  <div class="header">
    <div>
      <h1>Marketing AI Chatbot Insights</h1>
      <div class="subtext">Stored API activity only. Private browser conversations are excluded.</div>
    </div>
    <span class="badge">Authenticated (Admin)</span>
  </div>

  <div class="grid" id="stats-grid">
    <div class="card">
      <div class="card-title">Total Interactive Sessions</div>
      <div class="card-val" id="val-sessions">--</div>
      <div class="subtext">Anonymous sessions</div>
    </div>
    <div class="card">
      <div class="card-title">Consented Leads (DPDP)</div>
      <div class="card-val" id="val-leads">--</div>
      <div class="subtext">Explicit opt-in with contact info</div>
    </div>
    <div class="card">
      <div class="card-title">Leads per 100 sessions</div>
      <div class="card-val" id="val-conv">--</div>
      <div class="subtext">Consented leads divided by API sessions</div>
    </div>
    <div class="card">
      <div class="card-title">Unconfirmed answers</div>
      <div class="card-val" id="val-gaps">--</div>
      <div class="subtext">API questions with insufficient evidence</div>
    </div>
  </div>
  <div class="grid">
    <div class="table-container"><h3>API questions by path</h3><table><tbody id="paths"></tbody></table></div>
    <div class="table-container"><h3>Assistance steps</h3><table><tbody id="steps"></tbody></table>
      <div class="subtext">Resolved counts user confirmations. Referrals are suggestions to contact support.</div>
    </div>
    <div class="table-container"><h3>Consented leads</h3><table><tbody id="leads"></tbody></table></div>
    <div class="table-container"><h3>Tracked actions</h3><table><thead><tr><th>Action</th><th>Offered</th><th>Clicks</th></tr></thead><tbody id="actions"></tbody></table></div>
  </div>
  <div id="status" role="status"></div>
  <script>
    async function loadMetrics() {
      try {
        const res = await fetch('/api/admin/metrics');
        if (!res.ok) throw new Error('Unavailable');
        {
          const data = await res.json();
          document.getElementById('val-sessions').innerText = data.total_sessions;
          document.getElementById('val-leads').innerText = data.total_leads;
          const render = (id,values) => {
            for (const [key,value] of Object.entries(values)) {
              const row=document.getElementById(id).insertRow();
              row.insertCell().textContent=key.replaceAll('_',' ');
              for (const v of typeof value==='number'?[value]:[value.shown,value.clicked])
                row.insertCell().textContent=v;
            }
          };
          document.getElementById('val-gaps').textContent=data.assistance.unknown;
          render('paths',data.path_traffic);
          render('steps',data.assistance);
          render('leads',data.lead_temperatures);
          render('actions',data.cta_performance);
          const conv = ((data.total_leads / (data.total_sessions || 1)) * 100).toFixed(1);
          document.getElementById('val-conv').innerText = data.total_sessions ? conv : '—';
        }
      } catch (e) {
        document.getElementById('status').textContent='Metrics unavailable. Reload to retry.';
      }
    }
    loadMetrics();
  </script>
</body>
</html>"""
    return HTMLResponse(content=html_content)
