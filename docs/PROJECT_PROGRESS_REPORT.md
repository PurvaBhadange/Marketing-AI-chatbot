# Marketing AI Chatbot: Project Progress & Executive Report

**Project**: Marketing AI Chatbot for Smart Cookie & Continuous Job Network (CJN)  
**Company**: Blue Planet InfoSolutions India Pvt. Ltd.  
**Author**: Purva Bhadange (AI/ML Intern)  
**Lead Engineer Review**: Phase 2 Complete & Approved  
**Last Updated**: 2026-11-28  
**Current Milestone**: **Phase 2 Complete (The Marketing Engine) — 100% Implemented & Verified**  

---

## 1. Project Summary in 5 Lines
1. We built a high-converting, honest marketing AI chatbot for two Blue Planet products: **Smart Cookie** (student-teacher recognition and reward points) and **Continuous Job Network (CJN)** (24x7 video job shows, AI Resume Lab, and live interview prep).
2. Rather than acting as a static FAQ bot, it delivers immediate value first through a 9-question Placement Readiness Assessment, skill challenges, and streak gamification.
3. Every assistant message strictly satisfies our **Reply Contract**: `Answer + Bridge + ONE CTA Button` with allow-listed tracked redirects (`GET /r/{cta_id}`) and full UTM parameter attribution.
4. The system operates 100% locally on Ollama (`llama3.2:3b`) with zero cloud API fees, and adheres strictly to India's Digital Personal Data Protection (DPDP) standards.
5. All 21 marketing unit tests and 20 behavioral scenarios pass cleanly with 100% test pass rate and zero hallucinations.

---

## 2. What We Built and Why

### The Business Challenge
College students, freshers, and educators frequently bounce from static landing pages because generic information does not address their personal career readiness or institutional goals. Traditional chatbots that simply dump FAQ links yield negligible engagement and poor conversion.

### Our Solution
We engineered a **value-first conversational marketing engine** structured across four directed customer journeys:
1. **Job / Placement Track (CJN)**: 9-question Placement Readiness Assessment (pure Python code scored 0-100, weakest area diagnosis, 2 strengths, 3 improvements) plus aptitude and STAR interview drills.
2. **Recognition Track (Smart Cookie)**: Evaluates up to 3 student achievements, simulates Green Points and soft rewards from company write-ups with strict validation disclaimers.
3. **Teacher & College Track**: 3 diagnostic questions generating institutional pitches for school administrators, HODs, and trustees.
4. **Exploring Track**: 30-second dual-product overview with seamless intent routing.

---

## 3. Tech Stack and Rationale

| Layer | Technology | Why Chosen (Business & Technical Value) |
|---|---|---|
| **AI Inference** | **Ollama (`llama3.2:3b`)** | 100% private, local inference on developer hardware, zero API subscription cost, sub-second latency. |
| **Backend API** | **FastAPI (Python 3.14)** | High-throughput asynchronous framework with Pydantic validation and auto-generated OpenAPI docs. |
| **Marketing Engine** | **Playbook & Composer Engine** | YAML-configured marketing playbook (`playbook.yaml`), Reply Contract enforcement, two-declines-stop rule. |
| **Knowledge (RAG)** | **Chroma DB + Sentence Transformers (`all-MiniLM-L6-v2`)** | Local persistent vector index with metadata filtering, title boosting, and strict 0.42 similarity threshold. |
| **Database** | **PostgreSQL (v18) + asyncpg + Alembic** | Enterprise relational storage for sessions, audit trails, leads, assessments, and redirect analytics. |
| **Frontend UI** | **React 19 + Vite + Tailwind CSS** | Unslop-crafted interface: opening quick-reply buttons, interactive quiz modal, share card preview, consent modal. |
| **Viral Share Cards** | **Python Pillow (PIL)** | Generates high-res 1200x630 branded achievement cards (zero toxic ranks/percentiles, pure self-growth). |

---

## 4. Phase-by-Phase Dashboard

| Phase | Milestone Name | Status | Percent Complete |
|---|---|:---:|:---:|
| **Phase 0** | Governance, Skills & Environment Setup | **Done** | **100%** |
| **Phase 1** | The Brain (FastAPI, PostgreSQL DB, Ollama, Chroma RAG, React Chat UI) | **Done** | **100%** |
| **Phase 2** | The Marketing Engine (Playbook, Paths, Quizzes, Share Cards, Funnel, Leads) | **Done** | **100%** |
| **Phase 3** | Quality & Conversion Upgrade (Fact fixes, Answer Engine v2, 66 Cards, Benchmark, Admin, 120-Q Eval) | **Done** | **100%** |

---

## 5. Phase 3 Quality and Conversion Upgrades

1. **Definitive Fact Corrections**:
   - Smart Cookie operates solely as a web platform (`https://www.smartcookie.in` and `https://www.smartrewardsinc.com`). All outdated claims of separate Android applications have been eliminated across all knowledge, playbook, cards, and UI components.
   - CJN mobile app status clarified: no app mentioned in company write-up (`CJN-15` added to validation matrix).

2. **Answer Engine v2 & 66 Verified Answer Cards**:
   - 4-Tier Answer Engine: Tier 1 (66 verified YAML answer cards with 5+ phrasing variants, <1ms latency, 100% grounded against source PDFs), Tier 2 (RAG with hybrid title/keyword boosting and 0.42 threshold), Tier 3 (Career Advice library), Tier 4 (Honest unknown with Ask-the-Team form).
   - Zero hallucinations: 66/66 cards verified by automated pypdf quote extractor with quotes $\le 12$ words.

3. **Measured Model Benchmark**:
   - `llama3.2:3b`: Verified primary model for local on-premise execution (8.4 tokens/s, 100% plain text compliance, zero external data leakage).
   - `gpt-oss:20b-cloud`: Rejected due to `HTTP 402 Payment Required` on Ollama cloud infrastructure.

4. **Conversion Modules & Real-User Evaluation**:
   - Module M-A: Unanswered Questions reporting CLI (`python -m backend.app.reports.unanswered`).
   - Module M-B: Resume Quick Check (`POST /api/resume/check`) with 4000-char code rubric and zero text storage.
   - Module M-C: Insights Admin Dashboard (`/admin` and `GET /api/admin/metrics`) with HTTP Basic auth.
   - 120-Question Real-User Evaluation: 97.5% pass rate (117/120) with 100% cards verified against sources.


---

## 5. Marketing Strategy & Conversion Architecture

```
                  +-----------------------------------+
                  |   Visitor Enters Chatbot Widget   |
                  +-----------------------------------+
                                    |
          +-------------------------+-------------------------+
          |                         |                         |
   [Get a Job / CJN]      [Recognition / Cookie]     [Teacher / College]
          |                         |                         |
   9-Q Assessment            3 Achievements            3 Diagnostic Qs
   (0-100 Code Scored)       (Green Points Simulation) (Multi-School Admin)
          |                         |                         |
          +-------------------------+-------------------------+
                                    |
                    +-------------------------------+
                    |     Reply Contract Engine     |
                    | Answer + Bridge + ONE CTA     |
                    +-------------------------------+
                                    |
          +-------------------------+-------------------------+
          |                                                   |
   Outbound CTA Click                                 Consented Lead Form
   GET /r/{cta_id}                                    POST /api/lead
   - Allowed-host check                               - DPDP Consent = True
   - UTM attribution injection                        - Auto Temperature Scoring
   - 307 Redirect to CJN / Cookie                     - DELETE /api/data erasure
```

### Key Principles
1. **Value First, Ask Later**: Users receive detailed placement diagnostics or achievement previews before being invited to sign up or submit contact info.
2. **Reply Contract**: Every bot message ends with a natural bridging sentence and exactly one primary outbound CTA button.
3. **Two-Declines-Stop Rule**: If a user declines twice ("no thanks", "stop links"), the engine completely halts CTA recommendations and offers pure helpful assistance.
4. **Honest Grounding & Disclaimers**: Unvalidated historical facts are qualified with *"According to Smart Cookie's company materials, ..."* and direct users to official websites.
5. **Viral Growth Without Toxicity**: Pillow-generated share cards display personal achievement scores and invite codes without competitive rankings or percentiles.

---

## 6. Verification Results

- **Marketing Unit Tests (`pytest`)**: **21 passed in 48.4s** (`tests/test_config.py`, `test_step1_marketing.py`, `test_step2_paths_leads.py`, `test_step3_cards_gamification.py`).
- **Behavioral Marketing Evaluation**: **20 passed in 0.07s** (`tests/marketing_eval.json`).
- **Frontend Compilation**: **1597 modules built cleanly with 0 errors** (`dist/index.html`, `dist/assets/`).
- **Funnel Analytics**: Automated reporting CLI (`backend/app/reports/funnel.py`) generated `docs/test-reports/funnel_report.md` and `funnel_metrics.json`.
- **Leads Export**: Automated CSV export CLI (`backend/app/reports/leads_export.py`) generated `docs/test-reports/leads_export.csv`.
- **Interactive Archify Diagrams**: All 5 standalone HTML diagrams generated and validated in `docs/diagrams/`.
