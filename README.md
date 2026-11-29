# Marketing AI Chatbot

Value-first conversational marketing platform for **Smart Cookie** (student-teacher rewards) and **Continuous Job Network (CJN)**, developed at Blue Planet InfoSolutions India Pvt. Ltd.

---

## 1. How to Set Up .env
1. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Fill in `DB_PASSWORD` manually in `.env` (it is deliberately left empty in templates for security).
3. **Never commit `.env`** to Git — it is strictly git-ignored and contains private credentials.

---

## 2. Quick Start

### Prerequisites
- Python 3.11+ / 3.14 (with Pillow, SQLAlchemy, FastAPI, Pydantic)
- Node.js 18+ (verified with v24.14)
- PostgreSQL 18 (`chatbot_db` via `chatbot_user`)
- Ollama (running locally with `llama3.2:3b` on `http://localhost:11434`)

### Run Backend (FastAPI :8000)
```powershell
# From repository root
$env:PYTHONPATH = (Get-Location).Path
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Run Frontend (React + Vite :5173)
```powershell
cd frontend
npm install
npm run dev
```

### Run Full Test Suite
```powershell
python -m pytest tests/ -v
```

---

## 3. Marketing Reports & CLI Tools

### Generate Funnel Conversion Report
```powershell
# Generates Markdown and JSON analytics in docs/test-reports/
python -m backend.app.reports.funnel --demo-seed
```

### Export Consented Leads (DPDP Compliant)
```powershell
python -m backend.app.reports.leads_export --output docs/test-reports/leads_export.csv
```

---

## 4. Key Documentation & Artifacts
- **5-Minute Manager Demo Script**: [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md)
- **Marketing Strategy & Progress Report**: [docs/PROJECT_PROGRESS_REPORT.md](docs/PROJECT_PROGRESS_REPORT.md)
- **Editable Marketing Playbook**: [marketing/playbook.yaml](marketing/playbook.yaml) & [docs/MARKETING_PLAYBOOK.md](docs/MARKETING_PLAYBOOK.md)
- **Product Content Validation Matrix**: [docs/content-validation.md](docs/content-validation.md)
- **Interactive Archify Diagrams**:
  - Full Marketing Funnel & Attribution: [docs/diagrams/marketing-funnel.html](docs/diagrams/marketing-funnel.html)
  - Four Directed Conversation Paths: [docs/diagrams/conversation-paths.html](docs/diagrams/conversation-paths.html)
  - Database ERD: [docs/diagrams/database-erd.html](docs/diagrams/database-erd.html)
  - Chat Request Lifecycle: [docs/diagrams/chat-flow.html](docs/diagrams/chat-flow.html)
  - System Architecture: [docs/diagrams/system-architecture.html](docs/diagrams/system-architecture.html)
