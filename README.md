# CJN Assistant (Continuous Job Network)

Conversational AI assistant for **Continuous Job Network (CJN)** (`https://cjnnow.com/`), built with FastAPI, React, PostgreSQL, Chroma DB, BM25 hybrid retrieval, and local Ollama inference. Smart Cookie is deferred to a later phase.

---

## 1. Environment Setup

1. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Set `DB_PASSWORD` (and optional `ADMIN_USER`, `ADMIN_PASSWORD`, `CJN_COLLEGE_URL`, `CJN_EMPLOYER_URL`) in `.env`.
3. Never commit `.env` to Git.

---

## 2. Quick Start

### Prerequisites
- Python 3.11+ / 3.14
- Node.js 18+
- PostgreSQL 18 (`chatbot_db`)
- Local Ollama (`http://localhost:11434`, e.g. `llama3.2:1b`)

### Rebuild Knowledge Index (`cjn_knowledge`)
```powershell
python -m backend.app.rag.ingest_cjn --rebuild
```

### Run Backend (FastAPI :8000)
```powershell
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

### Run Frontend (React + Vite :5173)
```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

### Run Tests & Evaluations
```powershell
python -m pytest
python tests/run_cjn_eval.py
```

---

## 3. Reports & CLI Tools

- **Funnel Report** (`candidate`, `college`, `employer` funnels):
  ```powershell
  python -m backend.app.reports.funnel --demo-seed
  ```
- **Consented Leads Export (DPDP Compliant)**:
  ```powershell
  python -m backend.app.reports.leads_export --output docs/test-reports/leads_export.csv
  ```

---

## 4. Key Documentation
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [ROADMAP.md](ROADMAP.md)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md)
- [docs/content-validation.md](docs/content-validation.md)
- [docs/test-reports/cjn_rag_eval.md](docs/test-reports/cjn_rag_eval.md)
