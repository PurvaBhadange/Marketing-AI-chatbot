# Marketing AI Chatbot: Project Progress & Executive Report

**Project**: Marketing AI Chatbot for Smart Cookie & CJN  
**Company**: Blue Planet InfoSolutions India Pvt. Ltd.  
**Author**: Purva Bhadange (AI/ML Intern)  
**Lead Engineer Review**: Approved  
**Last Updated**: 2026-11-28  

---

## 1. Project Summary in 5 Lines
1. We are developing an intelligent, value-first marketing chatbot for two Blue Planet products: Smart Cookie (student-teacher rewards) and CJN (career platform).
2. Instead of acting as an unengaging FAQ bot, it gives users immediate value through interactive career readiness assessments, skill challenges, and gamified streaks.
3. The chatbot recommends the most relevant product based on the user's answers and provides tracked sign-up and download links.
4. The system runs 100% locally on Ollama (no expensive external API fees) and protects user privacy under India's Digital Personal Data Protection (DPDP) standards.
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
| **Backend API** | **FastAPI (Python)** | High-performance asynchronous API framework with automatic validation and rapid development. |
| **Workflow State** | **LangGraph** | Reliable state-machine management to transition users cleanly between Discover, Play, and Explore modes. |
| **Knowledge (RAG)** | **Chroma DB + LangChain** | Retrieves verified facts from our website content with built-in metadata filtering to prevent product confusion. |
| **Embeddings** | **Sentence Transformers (`all-MiniLM-L6-v2`)** | Lightweight, open-source embedding model that runs fast locally without cloud dependencies. |
| **Database** | **PostgreSQL (v18) + SQLAlchemy** | Enterprise-grade, ACID-compliant relational database for quiz attempts, user sessions, and consent logs. |
| **Frontend** | **React + Tailwind CSS** | Fast, responsive web UI with custom component craft standards ensuring a clean, non-AI aesthetic. |
| **Shareable Cards** | **Python Pillow (PIL)** | Generates high-resolution branded score cards that users can save and share on LinkedIn or WhatsApp. |

---

## 4. Progress Dashboard

| Phase | Milestone Name | Status | Percent Complete |
|---|---|:---:|:---:|
| **Phase 0** | Governance, Skills & Environment Setup | **Done** | **100%** |
| **Phase 1** | Backend Core, Database & RAG Foundation | Pending Approval | 0% |
| **Phase 2** | LangGraph Conversational Flows & Assessments | Pending | 0% |
| **Phase 3** | Recommendation Engine, Gamification & Share Cards | Pending | 0% |
| **Phase 4** | React Frontend UI & Craft Polish | Pending | 0% |
| **Phase 5** | Safety Guardrails, Evaluation & Manager Demo | Pending | 0% |

**Overall Project Completion**: **16.6%**

---

## 5. What Has Been Achieved So Far

### Dated Evidence (2026-11-28)
- **Primary Product PDFs Copied & Extracted**:
  - `Smart_Cookie_Rewards_Platform.pdf` stored in `knowledge/source_docs/` and extracted to `knowledge/raw/smartcookie/smart_cookie_platform_spec.md`.
  - `CJN_AI_Driven_Continuous_Job_Network.pdf` stored in `knowledge/source_docs/` and extracted to `knowledge/raw/cjn/cjn_network_spec.md`.
  - Updated `docs/knowledge-sources.md` with verified source document mappings.
- **Repository Scaffold & Architecture Governance**:
  - Authored full engineering and operational governance documents: `AGENTS.md`, `PROJECT_MASTER_SPEC.md`, `ARCHITECTURE.md`, `ROADMAP.md`, `ENGINEERING_STANDARDS.md`, `AI_AGENT_PROTOCOL.md`, `STATUS.md`, and `DECISIONS.md`.
  - Created standardized directories: `backend/`, `frontend/`, `knowledge/`, `question_bank/`, `tests/`, and `docs/`.
  - Created `.env.example` and production `.gitignore`.
- **Specialized Engineering Skills Installed & Verified**:
  - Installed `unslop` craft skill under `.agents/skills/unslop/` to guarantee our UI avoids generic AI tropes (no purple gradients, no emoji-spam, no hype copy).
  - Installed `archify` interactive diagramming tool under `.agents/skills/archify/` and executed `node bin/archify.mjs doctor` with all 26 diagnostic checks passing.
- **Local AI & System Verification**:
  - Verified local Ollama v0.40.19 server reachable at `http://localhost:11434`.
  - Tested local inference with `llama3.2:3b` returning instant conversational responses.
  - Inspected PostgreSQL 18.6 installation on the host machine.

---

## 6. Key Decisions and Reasons (from DECISIONS.md)
1. **Ollama Only**: Zero external cloud LLM costs and total data privacy.
2. **PostgreSQL Only**: Professional relational database with migrations; SQLite is strictly barred.
3. **Standalone First**: We build and verify the application in isolation to protect live company sites from disruptions.
4. **Code-Scored Quizzes**: Scores and career readiness metrics are calculated by deterministic Python math formulas, not the LLM. The AI only writes the friendly feedback.
5. **Chroma DB Selected**: Chosen over FAISS because Chroma offers native metadata filtering by product (`smartcookie` vs `cjn`) and zero-configuration local disk persistence.

---

## 7. What is Remaining (Next Steps in Order)
1. **Phase 1**: Initialize FastAPI backend, configure PostgreSQL models and Alembic, build the Ollama client wrapper, scrape/ingest verified website pages into Chroma, and build the product Q&A endpoint.
2. **Phase 2**: Implement LangGraph flows for Discover, Career Readiness Assessment (8-10 questions), and Skill Challenges.
3. **Phase 3**: Implement the recommendation rules with UTM parameters, Pillow result cards, streaks, and consented lead forms.
4. **Phase 4**: Develop the modern React + Tailwind chat interface with the `unslop` design pass.
5. **Phase 5**: Execute 40-50 question RAG evaluation, test adversarial safety guardrails, and prepare the live presentation demo script.

---

## 8. Risks and Open Questions
- **PostgreSQL Service**: The PostgreSQL Windows Service (`postgresql-x64-18`) is installed but stopped. Starting a Windows service requires administrator rights. It should be started before executing Phase 1 database migrations.
- **Product Information Verification**: Unverified details regarding point redemption rules on Smart Cookie must be reviewed by the product team and are flagged as `NEEDS_PRODUCT_TEAM_VALIDATION`.

---

## 9. How to Run and Demo It
*(Will be expanded with live execution instructions as backend and frontend services are built in Phases 1 & 4).*

- **Verify Ollama Server**:
  ```powershell
  Invoke-RestMethod http://localhost:11434/api/version
  ```
- **Verify Diagramming Tool**:
  ```powershell
  node .agents/skills/archify/bin/archify.mjs doctor
  ```

---

## 10. Changelog
- **2026-11-28**: Phase 0 completed. Governance files created, skills installed, project scaffolded, local models verified, and progress report established.
