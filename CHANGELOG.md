# Changelog

All notable changes to the Marketing AI Chatbot project are documented in this file in accordance with Semantic Versioning (SemVer).

## [1.0.0] - 2026-11-29

### Added
- **Final Production Engine**: 4-Tier Answer Engine (`AnswerEngineV2`) with Tier 1 instant cards (<30 ms), Tier 1.5 Ollama grounded synthesis, Tier 2 vector RAG, Tier 3 career advice, and Tier 4 safe unknown with Ask the Team integration.
- **Grounding Guard**: `GroundingVerifier` enforcing zero raw markdown (`**`, `##`, ```` `, `<u>`), 120-word maximum, number verification against ground-truth context, authorized domain validation (`smartcookie.in`, `cjnnow.com`), and forbidden promotional claim scrubbing.
- **SSE Token Streaming**: Server-Sent Events endpoint `POST /api/chat/stream` supporting real-time token delivery and typing animation in the frontend.
- **Card Suite**: 75 verified answer cards (100% verified against source PDFs and production websites via `verify_cards.py`).
- **Live Site Sync**: Grounded live data for Smart Cookie's 3 mobile apps (Smart Student, Smart Teacher, Smart Corporate) and Continuous Job Network's live stream channel and Scan-to-Apply workflows.
- **Automated Evaluations**: 40-question live API smoke test (`tests/smoke_test_40q.py`, 100% pass) and 120-question evaluation (`tests/run_real_user_eval.py`, 100% pass).
- **Security Hardening**: Administrative authentication using `ADMIN_USER` and `ADMIN_PASSWORD` from `.env` with complete disabling when unconfigured; zero storage of resume texts; strict DPDP data minimization.

## [0.3.0] - 2026-11-28

### Added
- Conversion upgrade modules: Module M-A (Unanswered Questions triage CLI), Module M-B (Resume Quick Check), Module M-C (Insights Admin Dashboard).
- Personal Guide generator providing personalized 3-step action plans and dual CTAs.
- In-memory 10-minute caching for recurring inquiries.
- Comprehensive 120-question real-user evaluation framework.

### Changed
- Standardized fact status labels (`LIVE_SITE`, `PDF_STATED`, `NEEDS_PRODUCT_TEAM_VALIDATION`, `VISION`, `BOT_POLICY`).
- Benchmarked local Ollama models (`llama3.2:1b`, `qwen2.5:3b`, `llama3.2:3b`).

## [0.2.0] - 2026-11-25

### Added
- Marketing engine with Reply Contract (Answer + Bridge + ONE primary CTA button).
- Two-declines stop rule to respect user privacy and avoid repetitive prompting.
- Interactive user journeys: Placement Readiness Assessment, Aptitude & Mock Interview Challenges, Achievement Point Estimator, and Institutional Teacher Flow.
- High-resolution 1200x630 share card generation using Pillow.
- DPDP data deletion endpoint (`DELETE /api/data`).

## [0.1.0] - 2026-11-20

### Added
- Core backend framework with FastAPI and async PostgreSQL storage.
- Vector retrieval pipeline using Chroma DB and SentenceTransformers (`all-MiniLM-L6-v2`).
- Asynchronous Ollama client integration for local inference.
- Input guardrails protecting against prompt injection, direct contact harvesting, and job placement promises.

## [0.0.1] - 2026-11-15

### Added
- Initial project architecture and specifications.
- Knowledge base extraction from primary company write-ups.
