# STATUS.md: Current Project Status & Execution Log

**Last Updated**: 2026-11-28  
**Current Phase**: **Phase 1 — The Brain (Backend + RAG + Minimal Chat)**  
**Phase 1 Progress**: **Paused at Step 3.2 — PostgreSQL Service Not Reachable**  

---

## 1. Phase-by-Phase Dashboard

| Phase | Description | Status | Progress |
|---|---|---|---|
| **Phase 0** | Governance, skills, scaffold, Ollama check, source docs | **Done** | 100% |
| **Phase 1** | The Brain (FastAPI, PostgreSQL DB, Ollama client, Chroma RAG, minimal chat) | **In Progress (Action Required)** | 20% |
| **Phase 2** | Engagement (LangGraph flows, code-scored quizzes, cards, UI polish) | Pending Phase 1 Approval | 0% |

---

## 2. What Was Accomplished for Phase 1 Setup
- [x] **Read-First Protocol Check**: Completed.
- [x] **Roadmap Reorganization**: Updated `ROADMAP.md` to reflect the two consolidated phases (Phase 1: The Brain, Phase 2: Engagement) with explicit non-goals in "Later".
- [x] **Architectural Decisions**: Added `DEC-007` (two build phases), `DEC-008` (contacts isolation & confidential PDFs open question), `DEC-009` (evaluation-tuned threshold), and `DEC-010` (safe `URL.create` for special characters in passwords) to `DECISIONS.md`.
- [x] **Required Source PDFs**: Verified and named in `knowledge/source_docs/`:
  - `CJN_AI_WriteUp_20251209_RK2-1.pdf` (678 KB)
  - `SmartCookie_Writeup_20251209_RK1.pdf` (334 KB)
- [x] **Contact Details Sanitization**: Created `knowledge/restricted/contacts.md` and added to `.gitignore`. No personal phone numbers or emails will be ingested into Chroma.
- [x] **Knowledge Conflict Log**: Created `docs/knowledge-conflicts.md` tracking vision vs. live site discrepancies.
- [x] **Updated `.env.example`**: Granular database parameters (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`), rate limits, and Ollama timeout.
- [x] **Local `.env` Initialized**: Created `.env` with safe defaults, random 32-byte `APP_SECRET_KEY`, and empty `DB_PASSWORD`. Verified git-ignore.
- [x] **PostgreSQL Connectivity Check**: Attempted connection to `localhost:5432`. Server is not running. Attempted start revealed an orphaned lock file `C:\Program Files\PostgreSQL\18\data\postmaster.pid` and stopped Windows service `postgresql-x64-18`.

---

## 3. Active Blocker: PostgreSQL Server Stopped
- **Issue**: `localhost:5432 - no response`. Starting via standard shell returned `Permission denied` on `postmaster.pid` and Windows Service Control Manager denied access without elevation.
- **Action Required from Purva**:
  1. Open PowerShell **as Administrator**.
  2. Remove leftover lock file:
     ```powershell
     Remove-Item "C:\Program Files\PostgreSQL\18\data\postmaster.pid" -Force -ErrorAction SilentlyContinue
     ```
  3. Start the PostgreSQL service:
     ```powershell
     net start postgresql-x64-18
     ```
  4. Ensure `chatbot_db` and `chatbot_user` exist, and provide/set the password in `.env`.

---

## 4. Next Steps Once PostgreSQL is Running
1. Verify database connectivity using SQLAlchemy 2 async engine with `chatbot_user` and `chatbot_db`.
2. Run Alembic migration to create `sessions`, `messages`, `events`, and `feedback` tables.
3. Ingest curated Markdown files into persistent Chroma vectorstore (`python -m app.rag.ingest`).
4. Implement Ollama client with fallback, retry, and JSON mode.
5. Build FastAPI endpoints (`/api/session`, `/api/chat`, `/api/feedback`, `/api/health`).
6. Run pytest suite and RAG evaluation set (40 questions).
7. Generate interactive Archify diagrams and minimal Vite chat UI.
