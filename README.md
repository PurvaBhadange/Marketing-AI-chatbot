# Marketing AI Chatbot

Value-first conversational marketing platform for **Smart Cookie** (student-teacher rewards) and **CJN** (Continuous Job Network career platform), developed at Blue Planet InfoSolutions India Pvt. Ltd.

---

## How to set up .env
1. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Fill in `DB_PASSWORD` manually in `.env` (it is deliberately left empty for security).
3. **Never commit `.env`** to Git — it is strictly git-ignored and contains private credentials.

---

## Quick Start

### 1. Prerequisites
- Python 3.11+ / 3.14
- Node.js 18+ (verified with v24.14)
- PostgreSQL 18
- Ollama (running locally with `llama3.2:3b`)

### 2. Run Backend
```powershell
# From repository root
$env:PYTHONPATH = (Get-Location).Path
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Run Frontend
```powershell
cd frontend
npm install
npm run dev
```

### 4. Run Tests
```powershell
pytest tests/ -v
```
