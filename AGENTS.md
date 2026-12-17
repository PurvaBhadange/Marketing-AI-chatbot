# Agent Build & Test Guide

This document summarizes the environment setup, build instructions, and test commands for the Marketing AI Chatbot repository.

## 1. Prerequisites
- **Python**: 3.11+
- **Node.js**: 18+
- **PostgreSQL**: Running locally on port 5432
- **Ollama**: Running locally on port 11434 with models `llama3.2:1b` (primary) and `llama3.2:3b` (fallback)

## 2. Environment Configuration
Copy `.env.example` to `.env` and fill in local database credentials:
```powershell
Copy-Item .env.example .env
```

Follow README.md to install requirements, apply migrations, cache MiniLM and build Chroma first. Use a dedicated PostgreSQL test database. The live smoke suite requires a test-only RATE_LIMIT_PER_MINUTE of at least 60.

## 3. Running the Application

### Backend (FastAPI)
```powershell
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```
Health check endpoint: `GET http://127.0.0.1:8000/api/health`

### Frontend (React + Vite)
```powershell
cd frontend
npm install
npm run dev -- --host 127.0.0.1
```
Application interface: `http://127.0.0.1:5173/`

## 4. Test & Evaluation Commands

### Unit and Integration Tests
```powershell
python -m pytest tests/
```

### Live Smoke Test (30 Questions and 10 SSE probes)
```powershell
python tests/smoke_test_30q.py
```

### CJN Evaluation
```powershell
python tests/run_cjn_eval.py
```

### Flagship Audit
```powershell
python -m backend.app.rag.verify_flagship
```
