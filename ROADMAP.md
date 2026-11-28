# ROADMAP.md: Implementation Roadmap & Milestones

Following the successful completion of **Phase 0 (Governance & Environment)**, **Phase 1 (The Brain)**, and **Phase 2 (The Marketing Engine)**, we conclude the system build with **Phase 3 (Quality and Conversion Upgrade)**, resolving real-world browser testing feedback, rectifying factual claims, and introducing Answer Engine v2 with enterprise conversion modules.

---

## High-Level Phase Summary

| Phase | Milestone Name | Primary Focus | Status |
|---|---|---|:---:|
| **Phase 0** | **Governance, Skills & Environment** | Scaffold, governance files, skills install, local models, source PDFs. | **DONE** |
| **Phase 1** | **The Brain (Backend + RAG + Minimal Chat)** | Config, PostgreSQL database, Ollama client, Chroma RAG over curated knowledge, guardrails, API, pytest & eval set, minimal chat UI. | **DONE** |
| **Phase 2** | **The Marketing Engine (Funnel, Quizzes, Playbook, Leads, Cards & Polish)** | 4 conversational paths, Answer+Bridge+CTA reply contract, editable marketing playbook, general career tips, tracked redirects with UTMs, consented DPDP lead capture, Pillow share cards, daily retention challenges, funnel report, and unslop UI. | **DONE** |
| **Phase 3** | **Quality and Conversion Upgrade (Final Build Phase)** | Smart Cookie mobile app fact removal (web-only platform), B1-B10 browser fixes, Answer Engine v2 (4 tiers with 66 verified cards), Intent Router + 6-turn memory, Model Benchmark CLI, Personal Guide, Ask the Team, Resume Quick Check, Insights Admin page, 120-Q real-user evaluation. | **DONE** |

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

## Phase 3: Quality and Conversion Upgrade (Final Build Phase)
*Goal: Fix real-world browser testing bugs (B1–B10), incorporate definitive fact corrections, implement Answer Engine v2 (4 tiers with >=60 answer cards), Intent Router + 6-turn memory, Model Benchmark CLI, Personal Guide, Ask the Team, Resume Quick Check, Insights Admin page, and evaluate against a 120-question real-user evaluation set.*

- **5.1 Fact Rectification & Browser Bug Resolution (B1–B10)**:
  - **Fact Corrections**: Smart Cookie has NO mobile app (confirmed by Purva). Remove all claims about a mobile app from `knowledge/`, playbook, cards, UI text, and tests. Mark `SC-19` as `CONTRADICTED_BY_INTERN`. Conversion goal updated to website visits, registrations, and institutional enquiries. Add `CJN_APP_URL=` placeholder to `.env.example` and `.env`.
  - **B1 (No Raw Markdown)**: Implement backend text normalizer (`backend/app/core/normalizer.py`) stripping markdown asterisks, hashes, backticks, converting markdown links to clean plain text. Zero raw markdown in user-facing responses.
  - **B2 (Tidy UI)**: Confidence %, guardrails, debug badges hidden behind `VITE_SHOW_DEBUG === 'true'`. Header badge changed from "Grounded RAG" to clean "AI assistant". Modal subtitle: "Scored with a fixed rubric. A guide, not an official evaluation."
  - **B3 (Cross-Sell Polish)**: Remove empty green cross-sell container when `cross_sell` is null or empty.
  - **B4 (Guardrail Reason Codes)**: Low-confidence answers tagged as `low_confidence`, not `policy_guardrail`.
  - **B5 (Confidential PDF Source Masking)**: Hide internal PDF titles; render only official domains (`cjnnow.com`, `smartcookie.in`, `smartrewardsinc.com`) under "Learn more".
  - **B6 (Modest Topic-Matched Bridges & CTAs)**: Add explicit `topic_to_cta` routing in `marketing/playbook.yaml`. Ban hype words ("fastest", "best", "guaranteed", "instantly", "proven").
  - **B7 (Point Mechanics Grounding)**: Correct point issuance flow: School Admin issues Green to teachers and Blue to students; teachers give Green to students; students give Blue (ThankQ) to teachers. Never claim lists are exhaustive.
  - **B8 (Answerable Chips)**: Quick context chips sourced exclusively from verified answer cards, guaranteed Tier 1 or Tier 2.
  - **B10 (Test Data Segregation)**: Add `is_test` flag on database tables and provide `cleanup_test_data.py`.
- **5.2 Answer Engine v2 & Knowledge Expansion**:
  - **Tier 1 (Answer Cards)**: >=60 structured YAML cards in `knowledge/answer_cards/` with 5+ natural phrasing variants each (short queries, misspellings, Hinglish). Sentence Transformers matching with keyword boost.
  - **Tier 2 (RAG)**: Hybrid dense/BM25 retrieval, query rewriter using conversation history, top 6 chunks, max 80 words.
  - **Tier 3 (Career Advice)**: Generic career advice from `knowledge/career_tips/` without unvalidated product claims in the advice body.
  - **Tier 4 (Honest Unknown)**: "I don't have confirmed details on that yet", with prefilled `[Ask the team]` action, official link, and related suggestions.
- **5.3 Intent Router & Memory**:
  - Intent classification across 12 intents with rule-first regex priority and LLM fallback.
  - 6-turn sliding conversation memory and persistent user profile extraction (role, graduation year, target field, interest).
- **5.4 Model Benchmark CLI**:
  - Test candidate models (`llama3.2:3b`, cloud candidates) across 30 standard evaluation questions in `backend/app/llm/benchmark.py`.
  - Document strict privacy boundary: chat metadata only, zero user contact data transmitted.
- **5.5 New Conversion Modules**:
  - **Module M-A (Ask the Team)**: Prefilled lead modal for unanswered questions, CLI report for product team.
  - **Module M-B (Resume Quick Check)**: Client-side paste up to 4000 characters, deterministic code rubric evaluating sections, action verbs, and impact metrics. Zero text storage.
  - **Module M-C (Insights Admin Page `/admin`)**: Localhost HTTP Basic auth dashboard tracking path volume, CTA conversions, A/B performance, lead scores (zero PII), top queries, response latency.
  - **Module M-D (Context Follow-Up Chips)**: Dynamic follow-up chips derived from active answer cards.
  - **Personal Guide Module**: Guided path recommendation generator producing customized 3-step action plans.
- **5.6 Real-User Evaluation & Verification**:
  - 120-question real-user evaluation suite (`tests/real_user_eval.json`) testing accuracy, tier selection, zero markdown symbols, latency, and absence of forbidden claims.
  - `docs/test-reports/manual_review_sample.md` (30 random Q&A pairs).
  - Top 20 Product Fact Sheet in `knowledge/product_fact_sheet.md`.
  - Archify Answer-Tier architecture diagram in `docs/diagrams/answer-tiers.html`.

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
