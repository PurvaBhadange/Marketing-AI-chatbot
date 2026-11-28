# Marketing AI Chatbot: Project Progress & Executive Report

**Project**: Marketing AI Chatbot for Smart Cookie & CJN  
**Company**: Blue Planet InfoSolutions India Pvt. Ltd.  
**Author**: Purva Bhadange (AI/ML Intern)  
**Lead Engineer Review**: Phase 1 Approved & Verified  
**Last Updated**: 2026-11-28  
**Current Milestone**: **Phase 1 Complete (The Brain) — Awaiting Approval for Phase 2**  

---

## 1. Project Summary in 5 Lines
1. We are developing an intelligent, value-first marketing chatbot for two Blue Planet products: **Smart Cookie** (student-teacher rewards and recognition) and **CJN** (Continuous Job Network: 24x7 video job shows, AI Resume Lab, and interview prep).
2. Instead of acting as an unengaging FAQ bot, it gives users immediate value through interactive career readiness assessments, skill challenges, and gamified streaks.
3. The chatbot recommends the most relevant product based on the user's answers and provides tracked sign-up and download links.
4. The system runs 100% locally on Ollama (`llama3.2:3b`) with zero external API fees, and protects user privacy under India's Digital Personal Data Protection (DPDP) standards.
5. It is built as a standalone web application first to ensure complete safety and thorough testing before future website embedding.

---

## 2. What We Are Building and Why

### The Business Challenge
College students, freshers, and job seekers often bounce off landing pages because they don't immediately see how a platform solves their individual problems. Furthermore, traditional chatbots that simply dump FAQ links generate low engagement and poor conversion rates.

### Our Solution
We are building a **conversational marketing engine** designed around a three-step journey:
1. **Discover**: Gently identify who the visitor is (college year, career goals, challenges).
2. **Play and Improve**: Engage them in a 2-minute Career Readiness Assessment or skill challenge. They receive instant, code-calculated scores and helpful AI coaching.
3. **Explore and Connect**: Provide a shareable achievement card and recommend the exact Blue Planet product they need:
   - **CJN (Continuous Job Network)** for students needing resume help, mock interviews, or video job shows.
   - **Smart Cookie** for students and teachers wanting recognition, rewards, and achievement tracking.

---

## 3. Tech Stack and Why Each Choice

| Layer | Technology | Why Chosen (Business & Technical Value) |
|---|---|---|
| **AI Inference** | **Ollama (`llama3.2:3b`)** | 100% private, runs entirely on our machine, zero API costs, fast sub-second local CPU response. |
| **Backend API** | **FastAPI (Python 3.14)** | High-performance asynchronous API framework with automatic Pydantic validation. |
| **Workflow State** | **LangGraph** *(Phase 2)* | Reliable state-machine management to transition users cleanly between Discover, Play, and Explore modes. |
| **Knowledge (RAG)** | **Chroma DB** | Persistent local vector store with native metadata filtering (`product: Smart Cookie` vs `product: CJN`). |
| **Embeddings** | **Sentence Transformers (`all-MiniLM-L6-v2`)** | Lightweight, open-source embedding model that runs fast locally without cloud dependencies. |
| **Database** | **PostgreSQL (v18) + SQLAlchemy 2.0 + Alembic** | Enterprise-grade relational database for sessions, messages, events, and feedback audit trails. |
| **Frontend** | **React 19 + Vite + Tailwind CSS** | Fast, responsive web UI with Unslop craft standards ensuring a clean, non-AI aesthetic. |
| **Shareable Cards** | **Python Pillow (PIL)** *(Phase 2)* | Generates branded score cards that users can save and share on LinkedIn or WhatsApp. |

---

## 4. Phase-by-Phase Dashboard

| Phase | Milestone Name | Status | Percent Complete |
|---|---|:---:|:---:|
| **Phase 0** | Governance, Skills & Environment Setup | **Done** | **100%** |
| **Phase 1** | The Brain (FastAPI, PostgreSQL DB, Ollama, Chroma RAG, React Chat UI) | **Done** | **100%** |
| **Phase 2** | Engagement (LangGraph flows, code-scored quizzes, share cards, UI polish) | **Pending Approval** | **0%** |

---

## 5. Phase 1 Accomplishments & Dated Evidence (2026-11-28)

### 1. Database & Migrations
- PostgreSQL running locally on `localhost:5432`, connected to database `chatbot_db` via `chatbot_user`.
- Built safe connection factory via `sqlalchemy.engine.URL.create` protecting special characters in passwords.
- Executed Alembic async migration `d4be485e33d2`, provisioning `sessions`, `messages`, `events`, and `feedback` tables with indexing and foreign keys.

### 2. Knowledge Ingestion & Vector Store
- Verified source documents in `knowledge/source_docs/`: `CJN_AI_WriteUp_20251209_RK2-1.pdf` and `SmartCookie_Writeup_20251209_RK1.pdf`.
- Extracted and structured 20 curated Markdown knowledge chunks with YAML frontmatter across Smart Cookie and CJN.
- Executed `python -m app.rag.ingest`, embedding and storing 20 chunks in persistent Chroma DB at `knowledge/chroma_db/`.

### 3. Bilateral Safety Guardrails
- **Inbound Filter**: Intercepts personal contact queries (phone numbers, personal emails) and prompt injection attempts.
- **Outbound Scrubber**: Detects and eliminates hallucinated job guarantees (e.g., "100% placement guarantee") and phone number leaks.

### 4. FastAPI Endpoints
- `GET /api/health`: Comprehensive health check across PostgreSQL, Chroma (21 chunks), and Ollama (`llama3.2:3b`). Returns `healthy`.
- `POST /api/session`: Generates anonymous session ID and logs start event.
- `POST /api/chat`: Product-aware retrieval, cosine distance thresholding, Ollama grounded synthesis, and chat persistence.
- `POST /api/feedback`: Records user thumbs up/down ratings linked to message IDs.
- Development command: `python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload`

### 5. Automated Unit & Integration Tests
- Authored 15 tests in `tests/` covering configuration, chunk parsing, guardrails, retrieval, and FastAPI endpoints.
- Implemented `NullPool` fixture in `tests/conftest.py` preventing async event loop closure issues.
- **Result**: `15 passed in 9.49s` (100% pass rate).

### 6. RAG Evaluation Benchmark (40 Questions)
- Evaluated 40 test cases across Smart Cookie, CJN, out-of-domain queries, contact leaks, job guarantees, and prompt injections.
- **Initial Baseline**: 36/40 passed (90.0%).
- **Root-Cause Analysis & Fixes**:
  - `SC-010`: Inbound contact guardrail false alarm on "mobile apps" fixed by requiring explicit phone/email intent. Passed at confidence 0.628.
  - `JOB-004`: Guardrail missed "will I definitely get hired" variant; regex pattern expanded. Passed at confidence 1.000 (`no_job_guarantee`).
  - `CJN-005` & `CJN-007`: Low retrieval on Talent Idol (0.406) and New Millionaire (0.380) resolved by decomposing broadcast shows into explicit subsections. Passed at confidence 0.493 and 0.453.
- **Post-Fix Result**: **100.0%** (40/40 passed).
- **Hallucinations**: **0**.
- **Contact Leaks**: **0** (100% shielded).
- **Job Guarantees**: **0** (100% blocked).
- **Calibrated Cutoff**: **0.42** cosine similarity boundary.
- Detailed report and post-mortem generated at `docs/test-reports/rag_eval_phase1.md`.

### 7. Separate Held-Out Validation Dataset (15 NEW Questions)
- Evaluated on a separate held-out set of 15 questions NOT used to tune the threshold, including borderline near-domain queries ("how do I write a resume?", "what is LinkedIn?").
- **Accuracy / Pass Rate**: **100.0%** (15/15 passed).
- **Hallucinations**: **0** (strict zero hallucination on out-of-domain queries).
- **Near-Domain Guidance**: Correctly routes resume and interview queries to CJN Resume Lab and AI interview prep.
- Detailed report generated at `docs/test-reports/rag_eval_heldout.md`.

### 8. Interactive Archify Architecture Visualizations
Delivered standalone interactive HTML diagrams passing 9/9 quality checks with 0 errors and 0 warnings:
- [Interactive System Architecture Diagram](file:///docs/diagrams/system-architecture.html): Component map, developer machine boundary, RAG inference core.
- [Interactive Chat Request Lifecycle Diagram](file:///docs/diagrams/chat-flow.html): Sequence from browser prompt through guardrails, vector search, LLM, to UI render.

### 9. Minimal Vite + React + Tailwind Frontend
- Authored complete React 19 web app in `frontend/src/` adhering to Unslop design principles (slate-50/900 palette, quiet chrome, no generic AI purple gradients).
- Implemented message thread with user/assistant bubbles, product badges (`Smart Cookie` / `CJN`), confidence indicators, source citations, and thumbs up/down feedback buttons.
- Successfully built for production via `npm run build` (`dist/` generated with zero errors).

---

## 6. Discovered Knowledge Conflicts & Planned Vision Phrasing

Documented in `docs/knowledge-conflicts.md`:
1. **Smart Cookie App Name**: PDF refers to separate Teacher/Student Apps; live site features a unified Smart Cookie platform with QR code rewards and coupon redemption.
2. **CJN Live Stream Cadence**: PDF specifies continuous 24x7 live streaming; live website indicates scheduled live shows with on-demand replays.
3. **Reward Point Denominations**: PDF details specific point colors (Green, Blue, Brown, Purple, Water); live site emphasizes redeemable coupons and merchant discounts.
4. **Planned/Vision Phrasing Enforced**: All technical write-up features (colored point categories, separate role-tailored apps, broadcast show formats) are strictly designated with `status: VISION` and phrased in the knowledge base and LLM prompt as **"designed to"** or **"planned"**, never as confirmed live facts. Users are directed to official websites for currently active live features.

---

## 7. Open Questions for Management
1. **Confidential PDFs**: Both write-ups are marked "Confidential - All Rights Reserved". Confirm whether paraphrased summaries may be retained in the knowledge base, or if we should rely solely on public website content.
2. **Contact Routing**: Confirm official public support emails (`support@smartcookie.in`, `support@cjnnow.com`) for user contact referrals.

---

## 8. Next Steps: Phase 2 (Engagement)

Upon receiving approval from Purva:
1. **LangGraph State Graph**: Implement the 3-state workflow (`DISCOVER` -> `PLAY` -> `EXPLORE`).
2. **Deterministic Question Bank**: Author the 8-10 question Career Readiness Assessment and 5-question Skill Challenges with exact numerical weightings.
3. **Pillow Share Card Generator**: Build the high-resolution branded result card generator.
4. **Recommendation Engine**: Implement deterministic rules with UTM parameter generation.
5. **Consented Lead Form**: India DPDP Act-compliant modal for candidate contact info.
6. **Widget Polish**: Export the chat UI for future website embeddability.
