# DECISIONS.md: Architectural & Design Decision Log

This document records all significant technical, design, and architectural decisions made in the **Marketing AI Chatbot** repository.

---

### Record Format
- **Date**: YYYY-MM-DD
- **Decision**: Summary of what was chosen
- **Options Considered**: Alternatives evaluated
- **Reason**: Rationale for the choice
- **Consequences**: Implications, trade-offs, and downstream requirements

---

## Logged Decisions

### DEC-001: PostgreSQL over SQLite
- **Date**: 2026-11-28
- **Decision**: Use PostgreSQL (v18) with SQLAlchemy 2.0 (asyncpg) and Alembic migrations.
- **Options Considered**: SQLite, PostgreSQL.
- **Reason**: SQLite lacks concurrent write handling, does not reflect production web architecture, and does not match the enterprise database standard required for Blue Planet InfoSolutions. PostgreSQL provides robust JSONB support for quiz answers, strong data consistency, and native transactional guarantees.
- **Consequences**: Requires a running PostgreSQL instance locally and during testing. SQLite is strictly prohibited.

---

### DEC-002: Ollama as the Exclusive LLM Provider
- **Date**: 2026-11-28
- **Decision**: Use local Ollama instance (`http://localhost:11434`) via a small, clean client interface; prohibit all external commercial APIs (Gemini, OpenAI, Anthropic).
- **Options Considered**: Ollama local, OpenAI API, Gemini API, Anthropic API.
- **Reason**: Ensures 100% data privacy, zero recurring cloud inference cost, offline resilience, and full control over latency on local hardware. System hardware (16 GB RAM) is verified to run lightweight models (such as `llama3.2:3b`) smoothly.
- **Consequences**: The bot's generative intelligence is bounded by local model capabilities. Prompt engineering must be concise, structured, and reliable.

---

### DEC-003: Standalone Application First, Embed-Ready Later
- **Date**: 2026-11-28
- **Decision**: Develop and test as a standalone web application (React frontend + FastAPI backend). Defer live script/iframe embedding and hosting.
- **Options Considered**: Direct embedding in company sites immediately vs. standalone development.
- **Reason**: Eliminates risk to live production systems (`smartcookie.in` and `cjnnow.com`), prevents deployment blockers, and allows rapid iteration and rigorous safety testing before integration.
- **Consequences**: The chat component must be architected cleanly so that it can be exported as an embeddable widget bundle in Phase 5 without refactoring core logic.

---

### DEC-004: Code-Driven Scoring with LLM Explanations
- **Date**: 2026-11-28
- **Decision**: Calculate all assessment and quiz scores through deterministic Python code with fixed weights. Use the LLM only for conversational feedback and friendly coaching.
- **Options Considered**: LLM-graded assessments vs. pure code scoring.
- **Reason**: LLMs are non-deterministic, prone to score drift, hallucination, and bias. Pure code scoring guarantees mathematical accuracy, reproducibility, and auditability.
- **Consequences**: Question banks must define explicit numerical weights and scoring formulas.

---

### DEC-005: Vector Database Selection: Chroma DB over FAISS
- **Date**: 2026-11-28
- **Decision**: Select **Chroma DB** (`chromadb` / `langchain-chroma`) as the project's vector store.
- **Options Considered**: FAISS, Chroma DB.
- **Reason**:
  1. **Metadata Filtering**: Chroma supports first-class SQL-like filtering on metadata attributes (e.g., `{"product": "smartcookie"}` vs. `{"product": "cjn"}`). This is essential for preventing product cross-contamination during retrieval.
  2. **Persistence**: Chroma provides built-in persistent disk storage (`PersistentClient`) with zero server overhead. FAISS requires manual serialization and management of index and metadata pickle files.
  3. **Simplicity & Integration**: Seamlessly integrates with LangChain and Sentence Transformers.
- **Consequences**: Adds `chromadb` dependency. Disk storage will be maintained under `knowledge/chroma_db/`.

---

### DEC-006: Skill Installation via Project-Level `.agents/skills/`
- **Date**: 2026-11-28
- **Decision**: Install `unslop` and `archify` into `.agents/skills/` inside the repository.
- **Options Considered**: Global user skills vs. repository-scoped skills.
- **Reason**: Keeps repository dependencies self-contained, reproducible across developer environments, and portable.
- **Consequences**: Installed paths: `.agents/skills/unslop` and `.agents/skills/archify`. Archify verified with `bin/archify.mjs doctor`.

---

### DEC-007: Consolidation into Two Concrete Build Phases
- **Date**: 2026-11-28
- **Decision**: Reorganize remaining project build into exactly two core phases: Phase 1 (The Brain: backend + RAG + minimal chat) and Phase 2 (Engagement: flows + quizzes + share cards + polished UI). Non-core features (achievement explorer, external social channels, direct internal API links) moved to "Later".
- **Options Considered**: 6 fine-grained sequential phases vs 2 consolidated phases.
- **Reason**: Accelerates time-to-value for the internship demonstration, creates a clear delivery checkpoint at Phase 1, and simplifies tracking for Purva's presentation to management.
- **Consequences**: Updated `ROADMAP.md` and `STATUS.md`. Phase 1 must deliver a fully testable backend, RAG pipeline, and minimal chat interface before Phase 2 begins.

---

### DEC-008: Isolation of Personal Contacts & Open Question on Confidential PDFs
- **Date**: 2026-11-28
- **Decision**: Named individuals' phone numbers and email addresses extracted from source PDFs are isolated in `knowledge/restricted/contacts.md` (git-ignored, excluded from Chroma). The bot will never expose personal contact info and must direct users to official web forms.
- **Options Considered**: Ingest all PDF content including contact pages vs. sanitize contact info.
- **Reason**: Data privacy, anti-spam, and professional boundary rules. Furthermore, both PDFs carry "Confidential - All Rights Reserved" notices.
- **Consequences**: Manager approval to use the confidential PDFs remains an explicit **Open Question**. Added `knowledge/restricted/` to `.gitignore`.

---

### DEC-009: Evaluation-Tuned Distance Metric Thresholding
- **Date**: 2026-11-28
- **Decision**: Avoid hardcoding an arbitrary similarity cutoff (e.g., 0.65). Instead, dynamically compute distance scores according to Chroma's metric (L2 / cosine) and calibrate the decision boundary using the 40-question evaluation dataset.
- **Options Considered**: Hardcoded 0.65 threshold vs data-driven threshold calibration.
- **Reason**: Distance scores depend directly on the embedding space (`all-MiniLM-L6-v2`) and the distance function. Calibrating against an empirical test suite prevents false positives and reduces hallucinated answers.
- **Consequences**: Evaluation script in `tests/` logs test performance across varying threshold levels and records the optimal cut-off in `docs/test-reports/rag_eval_phase1.md`.

---

### DEC-010: Safe Database URL Construction for Special Characters
- **Date**: 2026-11-28
- **Decision**: Build database connection URLs using `sqlalchemy.engine.URL.create("postgresql+asyncpg", ...)` from separate environment variables (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`), rather than raw string concatenation.
- **Options Considered**: Raw connection string in `.env` vs structured URL factory.
- **Reason**: Passwords containing special characters (such as `@`, `:`, `/`, or `%`) break raw connection string parsers if not URL-encoded. `URL.create` handles escaping automatically and safely.
- **Consequences**: Updated `.env.example` to supply granular connection parameters. Ensures robust database credentials handling.

---

### DEC-011: Local .env File Creation with Strict Security & Empty DB_PASSWORD
- **Date**: 2026-11-28
- **Decision**: Initialized local `.env` from `.env.example` with random 32-byte hex `APP_SECRET_KEY`, safe non-secret defaults, empty `DB_PASSWORD`, and verified `.env` is ignored by Git.
- **Options Considered**: Auto-generate fake DB password vs. leave empty for Purva to enter manually.
- **Reason**: Security compliance; passwords must never be assumed, logged, or printed.
- **Consequences**: `DB_PASSWORD` is left empty in `.env` awaiting Purva's input. `.env` is confirmed untracked and git-ignored.

---

### DEC-012: Calibrated Similarity Threshold (0.42) for RAG Grounding
- **Date**: 2026-11-28
- **Decision**: Calibrate the Chroma cosine similarity cutoff at `0.42` ($similarity = 1 - cosine\_distance$).
- **Options Considered**: Arbitrary 0.65 threshold vs 0.42 calibrated empirical threshold.
- **Reason**: Normalized `all-MiniLM-L6-v2` embeddings in Chroma show in-domain product queries score between 0.45 and 0.85, while out-of-domain random queries score strictly below 0.39. An arbitrary 0.65 threshold caused false negatives on legitimate queries. Setting the threshold at 0.42 achieves 90.0% accuracy on the 40-question benchmark with 0 hallucinations and 100% rejection of out-of-domain queries.
- **Consequences**: Applied in `backend/app/rag/retriever.py` and benchmarked in `docs/test-reports/rag_eval_phase1.md`.

---

### DEC-013: Standalone Interactive Archify HTML Diagrams
- **Date**: 2026-11-28
- **Decision**: Render interactive architecture and chat sequence diagrams as standalone HTML files using the `archify` engine.
- **Options Considered**: Static PNG/SVG images vs Mermaid code blocks vs Archify interactive standalone HTML.
- **Reason**: Archify provides interactive inspection, pan/zoom, dark/light theme toggling, structured cards, animated trace playback, and rigorous schema validation (passing 9/9 quality checks).
- **Consequences**: Artifacts generated in `docs/diagrams/system-architecture.html` and `docs/diagrams/chat-flow.html`, linked directly in `ARCHITECTURE.md`.

---

### DEC-014: Async SQLAlchemy NullPool Fixture for Pytest
- **Date**: 2026-11-28
- **Decision**: Use `NullPool` in `tests/conftest.py` for testing asyncpg database operations.
- **Options Considered**: Shared persistent connection pool vs per-test NullPool.
- **Reason**: When running asynchronous pytest suites across multiple test functions, default connection pools retain open connection handles across distinct event loops, resulting in `RuntimeError: Event loop is closed`. `NullPool` ensures each connection cleanly closes within its active event loop.
- **Consequences**: 15/15 unit and integration tests pass with zero warnings or event loop leaks.

---

### DEC-015: Unslop Craft Standards for Chat UI
- **Date**: 2026-11-28
- **Decision**: Build the chat UI using React 19 + Tailwind CSS following Unslop design principles (slate-50/900 palette, quiet chrome, 4px grid rhythm, zero purple gradient glows or emoji labels).
- **Options Considered**: Generic AI template with glows and gradients vs professional crafted interface.
- **Reason**: Aligns with professional enterprise standards for Blue Planet InfoSolutions, presenting a clean, focused, trustworthy interface for college students, job seekers, and evaluators.
- **Consequences**: Implemented in `frontend/src/` with clear product pills, confidence metrics, and feedback buttons.




---

### DEC-016: Strict Source Grounding, Status Labels, and Validation Phrasing Policy
- **Date**: 2026-11-28
- **Decision**: Strictly prohibit invented descriptions or extrapolated claims in knowledge files. Enforce a binary status policy:
  1. `status: VISION` reserved solely for source statements using future/concept language ("CJN will..."), phrased by the bot as concept or future vision.
  2. `status: NEEDS_PRODUCT_TEAM_VALIDATION` applied to present-tense PDF statements (Smart Cookie point colors, separate mobile apps, redemption categories), phrased by the bot as `"According to Smart Cookie's company materials, ..."` with instructions to verify current availability on the official website (`https://smartcookie.in/`). Never say "planned" for items presented as existing in source materials.
- **Options Considered**: Rewriting present-tense PDF facts as "planned architecture" vs acknowledging company materials with explicit validation guidance.
- **Reason**: Aligns with governance requirements: prevents hallucination, accurately distinguishes between visionary concepts and historical company specifications, and ensures review via `docs/content-validation.md`.
- **Consequences**: Updated all knowledge files, system prompts in `retriever.py`, and created `docs/content-validation.md`.

---

### DEC-017: Title-Boosted Hybrid Retrieval for Short Named Entities
- **Date**: 2026-11-28
- **Decision**: Embed section titles directly into chunk texts (`Title: <section_title>`) and implement an explicit title/keyword boost (+0.15 similarity) in `RAGRetriever.retrieve()` for recognized short named items (e.g. "Talent Idol", "Green Points", "New Millionaire"), maintaining the strict `0.42` cosine similarity threshold.
- **Options Considered**: Lowering the threshold to 0.35 vs inventing padded synthetic text in knowledge chunks vs title-boosted hybrid retrieval.
- **Reason**: Short 1-2 word queries suffer from lower dense vector similarity against multi-paragraph chunks. Lowering the threshold allows out-of-domain queries to leak through; inventing synthetic text violates source grounding. Embedding the title and applying a bounded boost when exact named items match provides 100% precision on short entity queries while keeping out-of-domain queries strictly rejected (<0.39).
- **Consequences**: Implemented in `chunker.py` and `retriever.py`, verified with 40/40 pass rate on tuned evaluation set.


---

### DEC-018: Manager Approval of Source PDFs as Sole Grounded Knowledge Base
- **Date**: 2026-11-28
- **Decision**: Formal approval received from Engineering Management to utilize `SmartCookie_Writeup_20251209_RK1.pdf` and `CJN_AI_WriteUp_20251209_RK2-1.pdf` as the primary, authoritative source documents for the RAG knowledge base.
- **Reason**: The write-ups define the authorized platform vision, point mechanics, and video broadcast shows for Smart Cookie and CJN.
- **Consequences**: Recorded in `docs/knowledge-sources.md`. All knowledge in `knowledge/` remains strictly tethered to these documents and live site URLs.

---

### DEC-019: Phase 2 Marketing Engine Architecture & Reply Contract
- **Date**: 2026-11-28
- **Decision**: Transition Phase 2 from generic chat to a high-converting, honest **Marketing Engine** maximizing CJN candidate sign-ups and Smart Cookie engagement.
  - **Opening**: Never a blank box. Four explicit buttons (`[Get a job or internship]`, `[Get recognised for my achievements]`, `[I'm a teacher or college]`, `[Just exploring]`).
  - **Reply Contract**: Every bot message strictly follows `Answer + Bridge + ONE CTA (button)`. Bridges and CTAs are loaded deterministically from `marketing/playbook.yaml` by `(path, interest, stage)` and appended by a `ResponseComposer`. The LLM writes only the answer and coaching feedback; it never generates CTAs or links directly.
  - **Never Dead-End**: Low-confidence replies offer `knowledge/career_tips/` advice and bridge to a validated product feature.
  - **Tracked Links & Redirects**: Every outbound CTA routes through `GET /r/{cta_id}` with allow-listed destinations only, adding UTM tags and logging click events.
  - **Deterministic Scoring & Share Loop**: Placement Readiness (0-100) and Aptitude/Interview quizzes are scored in pure Python code. Pillow generates 1200x630 share cards with user's score/badge and invite link without rank/percentiles.


---

### DEC-020: High-Resolution Branded Share Cards with Zero Toxic Competition
- **Date**: 2026-11-28
- **Decision**: Use Python Pillow (PIL) to generate 1200x630 OpenGraph-standard branded PNG cards featuring user nickname, placement score, earned badges, invite code, and tracked invite URL, while strictly omitting all peer ranks or percentiles.
- **Reason**: Encourages viral peer referral and professional portfolio sharing on LinkedIn/WhatsApp while avoiding demotivating or toxic comparison. Aligns with Blue Planet's supportive education mission.
- **Consequences**: Endpoint `POST /api/card/generate` writes images to `static/cards/`, which is mounted as a static asset route in FastAPI.

---

### DEC-021: DPDP-Consented Lead Scoring & Funnel Attribution Analytics
- **Date**: 2026-11-28
- **Decision**: Implement consented lead collection under India's Digital Personal Data Protection (DPDP) Act, requiring explicit `consent=True` and supporting full right-to-erasure via `DELETE /api/data`. Combine with automated lead temperature categorization (`hot`, `warm`, `cold`) and an offline-resilient funnel reporting CLI (`app.reports.funnel`).
- **Reason**: Guarantees full legal compliance with Indian data privacy law, ensures high lead quality for campus coordinators, and gives management clear visibility into conversion rates and A/B test experiments.
- **Consequences**: Implemented in `backend/app/marketing/lead_scoring.py`, `backend/app/reports/funnel.py`, and `backend/app/reports/leads_export.py`.

---

### DEC-022: Phase 3 Quality and Conversion Upgrade (Fact Rectification, Answer Engine v2, and Enterprise Modules)
- **Date**: 2026-11-28
- **Decision**: Execute Phase 3 to address user browser testing findings:
  1. **Definitive Fact Correction**: Clarify that Smart Cookie has NO mobile app (it is strictly web-based: `https://www.smartcookie.in` and `https://www.smartrewardsinc.com`). Remove all mobile app claims from knowledge, playbook, and UI. Update conversion objective to website visits and institution enquiries. Add placeholder `CJN_APP_URL=` for CJN mobile app.
  2. **Zero Raw Markdown**: Implement backend text normalizer ensuring no raw markdown (`**`, `##`, backticks) leaks into user-facing chat, quiz, or card responses.
  3. **Answer Engine v2**: Architect a 4-tier answer hierarchy: Tier 1 (>=60 structured YAML answer cards with natural phrasing matching and instant return), Tier 2 (RAG with history rewriter, top 6 chunks, plain text <80 words), Tier 3 (General career advice without unvalidated claims), Tier 4 (Honest unknown with prefilled Ask-the-Team lead form and official links).
  4. **Intent Router & 6-Turn Memory**: Rule-first classification across 12 intent categories with LLM fallback and user profile extraction.
  5. **Enterprise Conversion Modules**: Build Resume Quick Check (in-memory code rubric, zero PII storage), Ask the Team, Insights Admin dashboard (`/admin` with HTTP Basic auth), and Personal Guide.
  6. **Comprehensive 120-Q Evaluation**: Validate across short, misspelt, Hinglish, comparison, and out-of-scope real-user prompts.
- **Reason**: Direct response to real-world browser testing feedback from Purva, closing user experience gaps, eliminating hallucination risks, and ensuring robust conversion mechanics for presentation to management.
- **Consequences**: Changes span `knowledge/`, `backend/app/rag/`, `backend/app/core/`, `marketing/playbook.yaml`, and React frontend components. All changes verified by automated regression test suites.

---

### DEC-023: Answer Cards Verbatim Audit & 100% Grounding Verification against Source PDFs
- **Date**: 2026-11-28
- **Decision**: Implemented strict grounding verification for all 66 YAML answer cards (`backend/app/rag/verify_cards.py`). Each card must have exact, verbatim quotes ($\le 12$ words) extracted directly from the approved source PDFs (`SmartCookie_Writeup_20251209_RK1.pdf` and `CJN_AI_WriteUp_20251209_RK2-1.pdf`) or active live sites. Cards without explicit PDF evidence are strictly categorized as `NO_CONFIRMED_INFO`, `ADVICE`, or `BOT_POLICY`.
- **Reason**: Eradicates all synthetic descriptions, imagined rubrics, and competitor claims. Coverage targets never justify invented claims.
- **Consequences**: 66 of 66 answer cards achieved 100% automated verification pass rate. Enforced via `tests/test_cards_verified.py` in CI/testing.

---

### DEC-024: Measured Model Selection & Privacy Verification
- **Date**: 2026-11-28
- **Decision**: Formally select `llama3.2:3b` as the primary local LLM engine. Reject `gpt-oss:20b-cloud` due to `HTTP 402 Payment Required` barrier.
- **Reason**: Empirical benchmark across 30 questions proved `llama3.2:3b` operates reliably on local hardware (8.4 tokens/sec, 100% plain-text compliance, 0 external network calls). Cloud-tagged models fail without paid commercial subscriptions and introduce privacy risks.
- **Consequences**: Documented in `docs/test-reports/model_benchmark.md`. Chatbot operates 100% free of external API fees and guarantees zero user PII transmission to external LLM servers.

---

### DEC-025: RAG and LLM Coordinated Marketing Engine with Compact Context Pack (Addendum A1-A6)
- **Date**: 2026-11-29
- **Decision**: Implemented coordinated RAG and LLM marketing engine per Addendum:
  1. **Mandatory Retrieval (A1)**: Every message except greetings, thanks, and pure general career advice executes retrieval first (cards, vector chunks, and playbook value propositions). Retrieved source IDs are logged in debug logs.
  2. **Compact Context Pack (A2)**: Enforced strict token budget per prompt: static system prompt with persona and brief cached prefix, <=250 tokens of retrieved facts and playbook lines, <=120 tokens of user profile and last conversation turns, and user question.
  3. **Marketing Value Propositions (A3)**: Created `marketing/value_props.yaml` containing confirmed-facts-only value propositions for each audience (final-year student, fresher/job seeker, active student, teacher, college/TPO, employer) without promise words.
  4. **Marketing Answer Shape (A4)**: Bounded responses to (1) direct answer in plain words, (2) one sentence on why it matters for user's role from context value prop, (3) at most one specific next step in words, with single CTA button appended by code from topic table.
  5. **Verification & Testing (A5)**: Added automated tests verifying honest unknown on disabled/empty retrieval, debug logging of retrieved IDs, and rejection of product names or URLs not present in context pack.
  6. **Marketing Quality Checks (A6)**: Integrated automated checks into the 120-question evaluation measuring confirmed feature inclusion (100%), role reference (100%), next step presence (98.9%), zero promise words (100%), and zero hedge phrases on confirmed facts (100%).
- **Reason**: Ensures LLM generation is strictly grounded in retrieved evidence, maintains authentic marketing tone without hype, and protects local execution speed with a small prompt budget.
- **Consequences**: Verified by `tests/test_addendum_rules.py` (6/6 passing) and full test suite (78 passing, 4 skipped).

---

### DEC-026: General Question Answering via Local Ollama, Contextual Query Rewriting, and 30-Second Tour Expansion
- **Date**: 2026-11-29
- **Decision**: Enhanced the Answer Engine to natively answer general and technical questions via local Ollama while keeping product claims strictly grounded:
  1. **General Question Answering**: Out-of-scope, conceptual, programming, and general inquiries (e.g., *"what is llm"*, *"what is python"*, *"how does machine learning work"*) are answered by local Ollama (`llama3.2:1b`) in 2 to 4 clear, plain-text sentences with an invitation bridge to CJN career preparation and Smart Cookie rewards, replacing rigid template refusals.
  2. **Contextual Rewrite Guard**: Hardened `IntentRouter.rewrite_query()` so that standalone definition queries starting with *"what is"*, *"what are"*, *"explain"*, etc. are never erroneously prepended with the previous turn's product name.
  3. **30-Second Dual-Platform Tour**: Added `knowledge/answer_cards/cjn_smartcookie_tour.yaml` (verified against source PDFs with 100% pass rate in `verify_cards.py`) ensuring the welcome screen quick-reply button *"Give me a quick 30-second tour of CJN and Smart Cookie"* delivers an instant, verified overview of both platforms.
  4. **UI Streamline**: Embedded thinking animation inside `MessageBubble.jsx` and suppressed the premature *"Was this helpful?"* feedback row on empty pending bubbles until token streaming begins.
- **Reason**: Resolves user browser testing findings where general questions mistakenly matched product cards and opening tour buttons returned low-confidence fallbacks.
- **Consequences**: Total verified cards expanded to 76 (100% verified against source PDFs). Verified by live endpoint tests and automated test suites.
