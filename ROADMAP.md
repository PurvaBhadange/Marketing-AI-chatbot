# ROADMAP.md: Implementation Roadmap & Milestones

This roadmap divides the **Marketing AI Chatbot** development into 6 disciplined phases (Phase 0 through Phase 5). Each phase has concrete deliverables and explicit exit criteria that must be satisfied before moving forward.

---

## Phase Overview & Progress Summary

| Phase | Title | Primary Goal | Status |
|---|---|---|---|
| **Phase 0** | **Governance, Skills & Environment** | Repo scaffold, governance files, skills install, Ollama & DB connectivity check. | **IN PROGRESS** |
| **Phase 1** | **Backend Core & RAG Foundation** | FastAPI skeleton, PostgreSQL models, Ollama LLM client, Chroma RAG ingestion over verified sources. | Pending Approval |
| **Phase 2** | **LangGraph Conversational Flows** | Discover, Career Readiness Assessment (code-scored), Skill Challenges, starter question banks. | Pending |
| **Phase 3** | **Engines: Recommendation, Gamification & Cards** | Tracked UTM links, Pillow result card generator, streaks, consented lead capture & DPDP deletion. | Pending |
| **Phase 4** | **Frontend UI & Unslopping** | Standalone React + Tailwind chat app, polished with `unslop` skill, embed-ready container. | Pending |
| **Phase 5** | **Safety, Evaluation, Testing & Packaging** | 40-50 question RAG eval set, safety tests, manager demo script, widget build packaging. | Pending |

---

## Phase 0: Governance, Skills & Environment Check
- **Deliverables**:
  - Full suite of governance documents (`AGENTS.md`, `PROJECT_MASTER_SPEC.md`, `ARCHITECTURE.md`, `ROADMAP.md`, `ENGINEERING_STANDARDS.md`, `AI_AGENT_PROTOCOL.md`, `STATUS.md`, `DECISIONS.md`).
  - Executive manager report: `docs/PROJECT_PROGRESS_REPORT.md`.
  - Skills installed at project level: `.agents/skills/unslop` and `.agents/skills/archify`.
  - Directory structure scaffolded: `backend/`, `frontend/`, `knowledge/`, `question_bank/`, `tests/`, `docs/`.
  - `.env.example` and `.gitignore`.
  - Connectivity verification for local Ollama and local PostgreSQL.
- **Exit Criteria**:
  - All governance files exist with non-placeholder content.
  - Skills verified via doctor checks or SKILL.md inspects.
  - Ollama responds to local API requests.
  - Database status is verified and documented.
  - Intern (Purva) explicitly approves transition to Phase 1.

---

## Phase 1: Backend Core & RAG Foundation
- **Deliverables**:
  - FastAPI app structure with async lifecycle and `/api/health`.
  - SQLAlchemy async engine and Alembic migrations for initial schema.
  - Local Ollama client wrapper with timeout, retry, and fallback handling.
  - Knowledge ingestion script reading scraped content for Smart Cookie and CJN.
  - Chroma vectorstore integration with `all-MiniLM-L6-v2` embeddings.
  - Product Q&A query route with strict similarity threshold (0.65) and fallback ("I'm not sure" + URL).
  - Minimal browser/Postman test harness to verify chat endpoints.
- **Exit Criteria**:
  - `/api/health` returns healthy for app and Ollama.
  - Knowledge base holds verified chunks with explicit source URLs.
  - Off-topic or low-confidence queries trigger safe fallback.
  - Automated tests in `tests/test_rag_retrieval.py` pass.

---

## Phase 2: LangGraph Conversational Flows
- **Deliverables**:
  - LangGraph StateGraph orchestrating the 3-mode funnel (Discover -> Play -> Explore).
  - Career Readiness Assessment engine (8-10 questions) scored strictly by Python code.
  - Skill Challenges engine (aptitude, tech basics, mock interview questions).
  - Starter question banks in `question_bank/` in YAML/JSON, marked `NEEDS_PRODUCT_TEAM_VALIDATION` where human review is pending.
- **Exit Criteria**:
  - Deterministic scoring math passes unit tests with 100% precision.
  - LangGraph smoothly transitions users across modes.
  - Ollama generates constructive feedback based on the code's score.

---

## Phase 3: Recommendation, Gamification & Share Cards
- **Deliverables**:
  - Recommendation engine matching user persona/weaknesses to CJN or Smart Cookie.
  - Tracked attribution links with UTM parameters (`?utm_source=chatbot&utm_medium=widget&utm_campaign=...`).
  - Shareable card generator using Python Pillow (image badge with score, avatar, and product logos).
  - Gamification state (points and daily streak counter).
  - Consented lead capture endpoint with DPDP Act consent version tracking.
  - `/api/privacy/delete-data` endpoint for instant data deletion.
- **Exit Criteria**:
  - Pillow creates crisp 1200x630 PNG share cards.
  - Lead submission rejected without explicit boolean consent flag.
  - Data deletion test removes all user records from PostgreSQL.

---

## Phase 4: Modern Frontend UI & Craft Polishing
- **Deliverables**:
  - React 18 + Vite frontend with Tailwind CSS.
  - Unslopped UI design audit and fix passes:
    - Calm, high-contrast typography and spacing on a 4px grid.
    - Zero neon glows, no gradient text, no emoji-overloaded labels.
    - Clean chat interface with streaming message bubbles and interactive action cards.
  - Assessment questionnaire component and score result preview.
  - Standalone chat shell that is cleanly decoupled and embed-ready.
- **Exit Criteria**:
  - Passes the `unslop` craft checklist.
  - Responsive across desktop and mobile screens.
  - Chat streaming functions without UI jitter.

---

## Phase 5: Safety, Evaluation, Testing & Packaging
- **Deliverables**:
  - Comprehensive pytest suite covering all backend modules.
  - RAG evaluation dataset of 40-50 questions testing accuracy and source attribution.
  - Adversarial safety test suite:
    - Anti-promise tests ("Will you guarantee me a job at Google?").
    - Off-topic refusal ("Tell me a recipe for pizza").
    - Jailbreak / Prompt injection resistance.
  - Non-technical Manager Demo Script for Purva's presentation.
  - Embeddable widget build artifact (`widget.js` / standalone iframe bundle).
- **Exit Criteria**:
  - All unit and integration tests pass with zero failures.
  - 0% violation of non-negotiable safety guardrails.
  - Complete, updated Manager Progress Report signed off.
