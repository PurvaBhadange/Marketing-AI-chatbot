# ROADMAP.md: Implementation Roadmap & Milestones

Following the successful completion of **Phase 0 (Governance & Environment)**, the remainder of the core build is consolidated into **exactly TWO focused phases**: **Phase 1 (The Brain)** and **Phase 2 (Engagement)**.

---

## High-Level Phase Summary

| Phase | Milestone Name | Primary Focus | Status |
|---|---|---|:---:|
| **Phase 0** | **Governance, Skills & Environment** | Scaffold, governance files, skills install, local models, source PDFs. | **DONE** |
| **Phase 1** | **The Brain (Backend + RAG + Minimal Chat)** | Config, PostgreSQL database, Ollama client, Chroma RAG over curated knowledge, guardrails, API, pytest & eval set, minimal chat UI. | **DONE** |
| **Phase 2** | **The Marketing Engine (Funnel, Quizzes, Playbook, Leads, Cards & Polish)** | 4 conversational paths, Answer+Bridge+CTA reply contract, editable marketing playbook, general career tips, tracked redirects with UTMs, consented DPDP lead capture, Pillow share cards, daily retention challenges, funnel report, and unslop UI. | **IN PROGRESS** |

---

## Phase 1: The Brain (Backend + RAG + Minimal Chat)
*Status: 100% Complete & Hardened (Approved by Management).*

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

## Phase 2: The Marketing Engine (Dual-Goal Conversion & Value-First Engine)
*Goal: Maximize CJN candidate sign-ups and Smart Cookie engagement through measurable, value-first interactive funnels.*

- **4.1 Editable Marketing Playbook (`marketing/playbook.yaml` & `docs/MARKETING_PLAYBOOK.md`)**:
  - Personas: Final-year student, fresher/job seeker, active student, teacher, college admin.
  - Opening prompts, path hooks, CTA variants A/B, objection handlers, cross-sell lines, and forbidden claims list.
- **4.2 Four Directed Conversation Paths (LangGraph / State Engine)**:
  - **Job Path** (CJN sign-ups): Placement Readiness Assessment (8-10 questions, 0-100 score, 2 strengths, 3 improvements, matched next-step CTA to weakest area) + 2 skill challenges (aptitude quiz & interview question with rubric feedback).
  - **Recognition Path** (Smart Cookie): Achievement Check (up to 3 achievements, achievement profile, points/soft rewards preview, clear disclaimer that bot does not award real points).
  - **Teacher & College Path** (Institution leads): 3 diagnostic questions, institutional pitch, consented enquiry form.
  - **Exploring Path**: 30-second taste of both products, followed by intent-based routing.
- **4.3 Reply Contract & Response Composer**:
  - Every bot reply = `Answer + Bridge + ONE CTA Button`.
  - Non-dead-ending low-confidence handling with `knowledge/career_tips/` library for near-domain advice.
- **4.4 Tracked Links, Redirects & Event Analytics**:
  - Allow-listed destination redirects via `GET /r/{cta_id}` with UTM parameters (`utm_source=chatbot&utm_medium=widget&utm_campaign=<path>&utm_content=<variant>`).
  - Granular lifecycle event logging: `session_started`, `path_selected`, `assessment_started`, `assessment_completed`, `cta_shown`, `cta_clicked`, `lead_submitted`, etc.
- **4.5 Consented Leads & Temperature Scoring**:
  - `POST /api/lead` enforcing `consent=true` and version tracking; `DELETE /api/data` for deletion.
  - Lead scoring: Hot (>=60), Warm (30-59), Cold (<30).
  - Export CLI: `python -m app.reports.leads_export`.
- **4.6 Pillow Share Cards & Retention**:
  - High-res 1200x630 branded score cards (zero rank/percentiles, pure user score/badge, invite link).
  - Daily challenge with streaks and badges.
- **4.7 Funnel Reporting CLI**:
  - `python -m app.reports.funnel` generating markdown and JSON metrics, plus `--demo-seed` for synthetic demo data.
- **4.8 Frontend Craft (Unslop) & Testing**:
  - Opening quick-reply buttons, quiz cards, progress bar, result screen, consent modal, and thumbs feedback.
  - Comprehensive unit and behavioral evaluations (`tests/marketing_eval.json`).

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
