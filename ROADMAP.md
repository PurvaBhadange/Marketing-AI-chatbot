# ROADMAP.md: Implementation Roadmap & Milestones

Following the successful completion of **Phase 0 (Governance & Environment)**, the remainder of the core build is consolidated into **exactly TWO focused phases**: **Phase 1 (The Brain)** and **Phase 2 (Engagement)**.

---

## High-Level Phase Summary

| Phase | Milestone Name | Primary Focus | Status |
|---|---|---|:---:|
| **Phase 0** | **Governance, Skills & Environment** | Scaffold, governance files, skills install, local models, source PDFs. | **DONE** |
| **Phase 1** | **The Brain (Backend + RAG + Minimal Chat)** | Config, PostgreSQL database, Ollama client, Chroma RAG over curated knowledge, guardrails, API, pytest & eval set, minimal chat UI. | **IN PROGRESS** |
| **Phase 2** | **Engagement (Flows, Quizzes & Polish)** | LangGraph 3-mode funnel, code-scored Career Readiness Assessment, skill quizzes, recommendation engine, Pillow share cards, consent/DPDP leads, unslop UI. | Pending Approval |

---

## Phase 1: The Brain (Backend + RAG + Minimal Chat)
*Goal: Establish a production-grade, grounded RAG conversational backend with guardrails and a working minimal chat UI.*

- **3.1 Configuration & Health**:
  - `pydantic-settings` configuration management.
  - Safe database URL generation via `sqlalchemy.engine.URL.create` (special characters like `@` in password handled safely).
  - `GET /api/health` reporting database, Ollama, and Chroma status.
- **3.2 Database (PostgreSQL 18 + asyncpg + Alembic)**:
  - Connect to `chatbot_db` with user `chatbot_user`.
  - Initial migration creating tables: `sessions`, `messages`, `events`, `feedback`.
- **3.3 LLM Client Interface**:
  - Abstract base interface (`BaseLLMClient`).
  - `OllamaClient` using `httpx.AsyncClient` with timeout, single retry, optional streaming, and JSON mode.
  - Easy model switching via `.env` (`OLLAMA_MODEL=llama3.2:3b`).
- **3.4 Curated Knowledge Pipeline**:
  - Curated Markdown under `knowledge/smart_cookie/` and `knowledge/cjn/` with YAML front-matter (`product`, `audience`, `topic`, `source_doc`, `source_url`, `status`, `sensitivity=public`).
  - Distinguish `status=LIVE_SITE`, `status=VISION`, and `status=NEEDS_PRODUCT_TEAM_VALIDATION`.
  - Section chunking (~300 to 500 tokens, small overlap).
  - Sentence Transformers embeddings (`all-MiniLM-L6-v2`) in persistent Chroma DB.
  - Idempotent CLI command: `python -m app.rag.ingest`.
- **3.5 Retrieval & Answer Generation with Guardrails**:
  - Product detection (Smart Cookie, CJN, or both) and metadata filtering.
  - Retrieve top 4 chunks. Answer ONLY from retrieved context in clear, concise English.
  - Distance threshold tuned via evaluation set (no arbitrary hardcoded 0.65).
  - Safe fallback: "I'm not sure about that" + official link.
  - Guardrails: Refuse job/salary promises, refuse off-topic requests, resist prompt injection, protect system instructions, never disclose personal contact info.
- **3.6 REST API**:
  - `POST /api/session`, `POST /api/chat`, `POST /api/feedback`, `GET /api/health`.
  - Rate limiting, input length validation, and environment-configured CORS.
- **3.7 Testing & RAG Evaluation**:
  - Pytest suite: config, URL builder with `@`, chunking, retrieval filters, mocked API tests.
  - `tests/rag_eval.json`: ~40 questions (product facts, unanswerable queries, personal phone requests, job guarantees, prompt injection).
  - Automated evaluation script writing to `docs/test-reports/rag_eval_phase1.md`.
- **3.8 Minimal Working Frontend**:
  - Vite + React + Tailwind chat page connected to `/api/chat` with thumbs up/down feedback.
- **3.9 Documentation & Archify Diagrams**:
  - Interactive HTML diagrams in `docs/diagrams/` (architecture & request flow) via `archify`.
  - Updated `STATUS.md`, `DECISIONS.md`, and `docs/PROJECT_PROGRESS_REPORT.md`.

**Phase 1 Exit Criteria**:
Ingestion runs cleanly; user can ask product questions in browser and receive grounded answers; unknown queries, contact requests, job guarantees, and prompt injection trigger safe guardrails; all unit and eval tests pass; docs and diagrams updated.

---

## Phase 2: Engagement (Flows, Quizzes, Cards & UI Polish)
*(Only started after explicit approval of Phase 1)*

- **4.1 LangGraph Conversational Flows**:
  - Intent router (keywords + LLM fallback) across 3 modes: Discover -> Play & Improve -> Explore & Connect.
  - Teacher/college exploratory branch with simple explanations and consented enquiry form.
- **4.2 Career Readiness Assessment**:
  - 10 structured questions scored deterministically by Python code (0-100 score, 2-3 strengths, 3 improvements, clear next step).
  - LLM formats friendly coaching explanation based on code's score.
- **4.3 Skill Challenges**:
  - Aptitude, technical, and mock interview questions with rubric-based AI evaluation.
  - Starter question banks under `question_bank/` (20 aptitude, 20 technical, 15 interview), flagged `needs_human_review`.
- **4.4 Recommendation Engine**:
  - Rule-based mapping of assessment results to validated product features.
  - Tracked attribution links with UTM parameters (`utm_source=chatbot&utm_medium=widget&utm_campaign=<flow>`).
- **4.5 Gamification & Streaks**:
  - Points per activity, daily challenge, streak tracking by local date, achievement badges.
- **4.6 Shareable Result Card**:
  - High-res 1200x630 PNG generated via Pillow (nickname only, zero PII).
- **4.7 Consented Leads & DPDP Privacy**:
  - `POST /api/lead` enforcing `consent=true` and version tracking.
  - `DELETE /api/data` for instant user data erasure.
- **4.8 Analytics & Reporting**:
  - Event logging and `python -m app.reports.metrics` CLI report.
- **4.9 Frontend Craft & Unslopping**:
  - Complete UI audit and fix passes via `unslop` skill.
  - Embed-ready widget build (without live embedding).
- **4.10 Comprehensive Testing & Manager Demo Script**:
  - End-to-end tests, manager 5-minute demo script in `docs/DEMO_SCRIPT.md`.

---

## Explicit "Later" Scope (Deferred / Non-Goals for Basic Build)
The following items are deliberately moved to "Later":
- Achievement Explorer
- Advanced multi-level daily challenges
- Admin analytics dashboard UI
- WhatsApp Cloud / Instagram messaging bot integrations
- Regional language localizations (Hindi, Marathi, etc.)
- Direct backend API integration into internal Smart Cookie / CJN servers
- Live hosting, custom domains, and production website embedding
