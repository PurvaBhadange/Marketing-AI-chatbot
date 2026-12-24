# CJN Assistant — Codebase Onboarding Guide

This guide explains what the CJN Assistant project does, how its parts fit together, and where each feature lives in the code. It is written for teammates who know basic programming and want to understand the codebase quickly without reading every file first.

Interactive architecture diagrams generated with Archify are available alongside this guide:
- [System Architecture Diagram](diagrams/system-architecture.html)
- [Life of One Message Diagram](diagrams/life-of-a-message.html)
- [RAG Ingestion & Retrieval Diagram](diagrams/rag-ingestion-retrieval.html)
- [Marketing & Conversion Funnel Diagram](diagrams/marketing-funnel.html)

---

## 1. The Problem and the Idea

**Continuous Job Network (CJN)** (`https://cjnnow.com/`) is a 24x7 TV channel and streaming platform for job-related shows, inspired by how CNN broadcasts news continuously. Instead of relying only on plain text resumes and emailed job descriptions, CJN lets students, colleges, and employers connect through video shows, remote group discussions, live pitches, and scan-to-apply QR codes.

Three main audiences use CJN:
- **Candidates** (students, freshers, job seekers, and experienced professionals) who prepare for rounds, showcase projects or video resumes, pitch in *Shark Tank for Placement*, and learn about offers in the *Offer Room*.
- **Colleges and TPOs** (Training and Placement Officers) who present departments and training in *College Infomercial* and *TPO Showcase*, organize student data, and run campus drives.
- **Employers** (recruiters and HR managers) who introduce company culture in *Company Infomercial*, broadcast job openings in video, and watch candidate group discussions or video resumes remotely.

**Why this chatbot exists:** A normal AI chatbot makes up answers, promises salary packages, or forgets CJN's exact positioning (for example, calling CJN a plain job portal or course site). This project builds a **strictly grounded marketing assistant**. It answers questions using only verified CJN knowledge, tailors the tone to the user's role, guides them through interactive readiness/resume checks, and routes enquiries through consent-checked forms.

In one line: CJN Assistant is a verified, role-aware guide that explains CJN's video hiring platform accurately while helping candidates, colleges, and employers take their next step.

---

## 2. The Big Picture (Restaurant Analogy)

Think of this system like a well-run restaurant where nobody serves unapproved dishes:

- **The Chat Window (`frontend/src/App.jsx`, `MessageBubble.jsx`) is the waiter.** It greets visitors with five quick-start buttons, streams words smoothly onto the screen, formats bullets cleanly, and shows follow-up chips and one main action button.
- **FastAPI (`backend/app/main.py`, `backend/app/api/endpoints.py`) is the kitchen pass.** Every request enters here. It checks rate limits and handles routing for chat, readiness quizzes, leads, redirects, and admin metrics.
- **Guardrails & Verifier (`backend/app/core/guardrails.py`, `backend/app/rag/grounding_verifier.py`) are the food safety inspectors.** Before cooking starts, input guardrails block prompt-injection attempts, personal phone/email requests, and job-guarantee questions. Before any reply goes to the customer, the grounding verifier strips formatting clutter and rejects unverified claims or promise words.
- **The Answer Engine (`backend/app/rag/answer_engine.py`: `AnswerEngineV2`) is the head chef.** If a customer orders a classic dish, the chef serves a pre-tested house recipe immediately (`knowledge/cjn/flagship_answers.yaml`). Otherwise, the chef pulls verified ingredients from the pantry and asks the cook to assemble an answer.
- **The Knowledge Base (`knowledge/cjn/`, Chroma DB, BM25) is the verified pantry and recipe book.** It holds the master guide (`cjn_master_knowledge.md`), the short summary (`brief.md`), 47 flagship answers, 126 Q&A records, synonym rules, a vector store (`Chroma`), and a keyword index (`BM25`).
- **Local Ollama (`backend/app/llm/ollama.py`: `OllamaClient`) is the line cook.** When a question needs fresh wording, Ollama (`llama3.2:1b`) writes plain-text sentences strictly from the retrieved context pack — locally on the machine, with zero external cloud calls.
- **PostgreSQL (`backend/app/core/database.py`, `models.py`) is the restaurant ledger.** It saves sessions, messages, events, thumbs-up/down feedback, CTA clicks, assessment scores, and consented leads.

```text
User Browser (:5173)
  │
  ▼ Vite Proxy (/api, /r, /static)
FastAPI Gateway (:8000)
  ├──► Guardrails & Auth (guardrails.py, admin.py, redirects.py)
  ├──► AnswerEngineV2 (answer_engine.py)
  │       ├── Tier 1: Flagship YAML (47 entries) + Compound Combiner
  │       ├── Gap Gate: Honest "not confirmed" + Ask the team
  │       └── Tier 2: Hybrid RRF Retriever (Chroma 527 + BM25 401)
  │                     └──► Local Ollama LLM (:11434) ──► Support Filter
  ├──► Marketing Composer (composer.py, playbook.yaml, value_props.yaml)
  └──► PostgreSQL (:5432, 10 tables)
```

In one line: Just like a disciplined kitchen, the frontend takes orders, FastAPI coordinates safety and storage, the Answer Engine serves verified flagship dishes first and falls back to local LLM synthesis only with checked ingredients.

---

## 3. Folder Tour

| Folder / File | Purpose | Touch This When... |
|---|---|---|
| `backend/app/main.py` | FastAPI app startup, CORS setup, Ollama warm-up (`lifespan`), mounts routers and `/static`. | Changing server middleware, startup warm-up, or adding a new top-level router. |
| `backend/app/api/` | HTTP handlers: `endpoints.py` (`/api/*` chat, quizzes, leads, feedback), `redirects.py` (`/r/{cta_id}`), `admin.py` (`/admin`, `/api/admin/metrics`). | Adding or changing an API endpoint, SSE event field, redirect rule, or insights UI. |
| `backend/app/core/` | App configuration (`config.py`), async DB engine (`database.py`), input safety shields (`guardrails.py`), intent/profile tracking (`intent_router.py`), markdown cleanup (`normalizer.py`). | Updating environment settings, database URL building, blocked query rules, or role/year extraction. |
| `backend/app/llm/` | LLM interface (`base.py`), async local Ollama HTTP client (`ollama.py`), model speed/quality comparator (`benchmark.py`). | Tuning Ollama timeouts, retry behavior, keep-alive, or benchmarking new local models. |
| `backend/app/marketing/` | Marketing toolkit: `playbook.py` & `composer.py` (CTAs/bridges/Two-Declines-Stop), `assessment.py`, `challenges.py`, `achievement_check.py`, `teacher_flow.py`, `lead_scoring.py`, `personal_guide.py`, `resume_check.py`, `share_card.py`, `gamification.py`. | Editing quiz questions, lead scoring points, Reply Contract CTA logic, share-card visuals, or role guides. |
| `backend/app/models/` | SQLAlchemy ORM models (`models.py`) defining all 10 PostgreSQL tables. | Adding a column or table to PostgreSQL storage. |
| `backend/app/schemas/` | Pydantic request/response contracts (`chat.py`) validating every JSON payload. | Adding fields to API requests or responses (e.g., `answer_id` on `ChatResponse` and `FeedbackRequest`). |
| `backend/app/rag/` | Core intelligence: `answer_engine.py`, `ingest_cjn.py`, `build_brief.py`, `retriever.py`, `bm25.py`, `embeddings.py`, `store.py`, `grounding_verifier.py`, `verify_flagship.py`, plus `ingest.py`, `chunker.py`, `career_advisor.py`, `evaluate.py`, `evaluate_heldout.py`. | Changing answer priority, chunking rules, RRF weights, wording checks, or flagship verification. |
| `backend/app/reports/` | CLI analytics scripts: `funnel.py`, `leads_export.py`, `unanswered.py`, `cleanup_test_data.py`. | Exporting consented lead CSVs or generating Markdown funnel/unanswered reports. |
| `backend/alembic/` | Database migration environment (`env.py`, `alembic.ini`) and 2 versioned schema migrations under `versions/`. | Creating or applying SQL schema migrations safely. |
| `frontend/` | React 19 + Vite 6 + Tailwind CSS chat app (`vite.config.js`, `src/App.jsx`, `src/components/MessageBubble.jsx`, `OpeningButtons.jsx`, `ChatHeader.jsx`, `ChatInput.jsx`, `DynamicAvatar.jsx`, `AssessmentModal.jsx`, `LeadModal.jsx`, `ShareCardModal.jsx`). | Editing UI layout, streaming display, quick-start buttons, modals, or Vite proxy rules. |
| `knowledge/cjn/` | CJN single source of truth and generated indexes: `cjn_master_knowledge.md`, `flagship_answers.yaml`, `brief.md`, `golden_answers.json`, `synonyms.yaml`, `chunks.json`, `qa_records.json`, `bm25_index.pkl`, plus sibling vector folder `knowledge/chroma_db/`. | Adding or editing verified CJN facts, flagship Q&As, or synonyms (rebuild indexes after editing master doc). |
| `marketing/` | Declarative marketing rules: `playbook.yaml` (personas, openings, CTAs, bridges, lead weights) and `value_props.yaml` (Section 10.1 value statements + banned promise words). | Adjusting button copy, CTA destinations, or audience value statements. |
| `question_bank/` | Reserved folder for external/curated question sets (currently empty). | Storing standalone question bank datasets later. |
| `tests/` | `pytest` suites (14 `test_*.py` files) plus evaluation runners (`run_answer_quality_eval.py`, `run_cjn_eval.py`, `smoke_test_30q.py`) and blind datasets (`cjn_blind_v2.json`, `cjn_eval_blind.json`, `cjn_eval_doc.json`). | Adding regression tests (`D1`–`D10`) or running blind quality benchmarks. |
| `docs/` | Project documentation (`PROJECT_OVERVIEW.md`, `content-validation.md`, `CODEBASE_GUIDE.md`), Archify diagrams (`diagrams/`), and evaluation outputs (`test-reports/`). | Recording content checks, reading test reports, or updating onboarding docs/diagrams. |
| `archive/` | Retired assets excluded from runtime and tests: `legacy_cjn/` (53 files) and `smart_cookie/` (72 files). | Referencing historical Smart Cookie or legacy CJN materials when Stage 2 starts. |

*Also at repo root:* `ARCHITECTURE.md`, `CHANGELOG.md`, `ROADMAP.md`, `DECISIONS.md`, `ENGINEERING_STANDARDS.md`, `AGENTS.md`, `README.md`, `pytest.ini`, and `.env.example`.

In one line: Every concern sits in a clean folder — `frontend` handles presentation, `backend/app/api` handles HTTP, `rag` handles facts and grounding, `marketing` handles conversion, and `knowledge/cjn` stores verified truth.

---

## 4. Life of One Message

Suppose a student types: **"What is the AI Interview and how much does it cost?"** (and let's also note what happens when an unlisted question goes through Ollama instead).

1. **Browser send (`frontend/src/App.jsx`: `handleSendMessage`)**: Appends the user bubble and an empty pending assistant bubble, then opens a streaming `POST /api/chat/stream` request through the Vite proxy (`frontend/vite.config.js`). If streaming fails, `App.jsx` falls back to `POST /api/chat`.
2. **Gateway intake (`backend/app/api/endpoints.py`: `chat_stream_endpoint`)**: Calls `enforce_rate_limit(client_ip)` (default 30 requests/minute from `.env`), checks `MAX_INPUT_CHAR_LENGTH` (1000 chars), increments `_session_declines[session_id]` if the user typed `"no"`, `"later"`, or `"stop"`, and infers coarse `path` / `interest`.
3. **Engine entry & safety (`backend/app/rag/answer_engine.py`: `AnswerEngineV2.answer`)**:
   - Normalizes whitespace/formatting (`normalize_text`), checks `_QUERY_CACHE` (10-minute TTL when `retrieval_enabled` is true).
   - Intercepts Smart Cookie mentions with a 1-sentence redirect (`tier_1_redirect`).
   - Runs `check_input_guardrails` (`backend/app/core/guardrails.py`): blocks prompt injection, requests for personal phone numbers/emails, and job/salary guarantees (`tier_guardrail`).
4. **Intent & audience detection (`backend/app/core/intent_router.py`, `backend/app/rag/retriever.py`)**: `intent_router.classify_intent` spots greetings/intents, updates the 6-turn sliding window (`session_memory`) and cumulative profile (`_extract_profile`), rewrites follow-ups (`rewrite_query`), and `detect_audience` classifies the user as `candidate`, `college`, `employer`, or `all`.
5. **Flagship lookup & compound combiner (`_match_flagship` in `answer_engine.py`)**:
   - `_norm_for_flagship` normalizes casing, typos (`cgn -> cjn`, `ppu -> tpo`), and Hindi/Hinglish fillers.
   - `_match_flagship` checks exact normalized matches (`_flagship_exact_map`), splits two-topic queries via `_split_compound_clauses` + `_combine_flagships` if needed, or computes SentenceTransformer cosine similarity (`_match_flagship_single`) boosted by canonical feature anchors (`"ai interview"`, `"shark tank"`, etc.) and audience alignment.
   - For `"What is the AI Interview and how much does it cost?"`, `cand_ai_interview` matches directly (`tier_1_flagship`) and explains both the feature and the current portal Razorpay pricing snapshot cleanly (`"listed on the CJN portal at the moment"`, `"prices can change"`).
6. **Fallback path when Flagship misses (`retriever.py`, `_build_context_pack`, `_synthesize_grounded`)**:
   - If no flagship entry qualifies, `rag_retriever.retrieve` fetches the top 5 chunks from Chroma (`527` vectors) + BM25 (`401` docs) fused with RRF (`k = 60`).
   - If confidence or non-generic word overlap fails, `answer()` returns an honest `"not confirmed"` reply (`tier_4_unknown`) with an Ask the team CTA.
   - Otherwise, `_build_context_pack` bundles retrieved substantive chunks (skipping bare `qa_question` stubs, `<= 300` tokens), Section `10.1` audience value points (`playbook.retrieve_playbook_entries`), and recent profile/turns (`<= 120` tokens), and calls `ollama_client.generate` with a 12-second timeout.
7. **Verifier, wording filter & support check (`grounding_verifier.py`, `answer_engine.py`)**: `sanitize_wording` removes markdown (`**`, `##`, `` ` ``), strips `Q:`/`A:`/`Next step:` prefixes, fixes `CGN -> CJN` and `tech placement quiz -> weekly aptitude test`, removes filler openers (`"Great question"`, `"I can provide that information"`), and rewrites `"captured"`. Then `verify_grounding` validates URLs/numbers/banned claims, and `filter_supported_sentences` drops any LLM sentence not supported by the retrieved context before logging `RETRIEVED_SOURCE_IDS` and `support_score`.
8. **Marketing composer & anti-repetition (`composer.py`, `endpoints.py`)**: `compose_response` attaches one primary CTA button (`candidate_signup`, `watch_live`, `college_enquiry`, or `employer_enquiry`) unless `declines_count >= 2`. `AnswerEngineV2` swaps out repeated closing lines (`_build_session_closing`) and CTA labels (`_pick_cta_label`) across consecutive turns, and `_build_followup_chips` filters out chips already asked in the last 6 user turns or shown in the last 2 replies.
9. **Streaming, UI rendering & DB logging**: FastAPI streams one `meta` SSE JSON event (tier, `answer_id`, confidence, bridge, CTA, chips), word-by-word `token` events, and `done`. `MessageBubble.jsx` (`StructuredAnswer`) styles line 1 as the bolded hook, `: ` lines as crisp headers, and `- ` lines as bullets. On `/api/chat`, `endpoints.py` also commits `MessageModel` and `EventModel` rows to PostgreSQL (`chat_stream_endpoint` streams SSE directly; see *Limits* for persistence difference).

In one line: Every user question passes through input safety guards first, checks 47 verified flagship entries before calling hybrid RAG + Ollama synthesis, and gets verified, styled, and tagged with one non-repeating CTA on the way out.

---

## 5. How the RAG Pipeline Is Built

**RAG (Retrieval-Augmented Generation)** means looking up real reference snippets *before* letting a language model write an answer.

### From Master Markdown to Indexes (`backend/app/rag/ingest_cjn.py`)

When you run:

```powershell
python -m backend.app.rag.ingest_cjn --rebuild
```

`rebuild_index()` runs this pipeline over `knowledge/cjn/cjn_master_knowledge.md`:

1. **Section filter**: Parses `##` and `###` headings, strictly skipping Section `0` (metadata) and **Section `14` (Internal Notes)** so internal reviewer notes never enter the knowledge base (`validate_index` throws `AssertionError` if Section 14 ever leaks).
2. **Value props sync**: `_sync_value_props_from_10_1` updates `marketing/value_props.yaml` from Section `10.1`.
3. **Granular chunking**: Sections `1–10`, `12`, and `13` are broken at bullet/sentence/table-row level by `_split_to_max_words` (`<= 80` words target, validated `<= 120` words), prepended with `[Section <num> — <title>]` so each snippet makes sense standalone.
4. **Section 11 Q&A extraction**: Regex parses each `Q:` / `A:` pair into `qa_records.json` (`126` pairs), picks core identity/policy entries for `golden_answers.json` (`23` items), and adds two Chroma records per pair: `qa_question` (dense search on question wording) and `qa_full` (`Q: ... A: ...`).
5. **Artifact generation**:
   - `knowledge/cjn/chunks.json` (**527** items: 275 `chunk`, 126 `qa_question`, 126 `qa_full`).
   - `knowledge/cjn/qa_records.json` (**126** Q&A objects).
   - `knowledge/cjn/golden_answers.json` (**23** baseline Q&As).
   - `knowledge/cjn/brief.md` (deterministic `<= 450`-token summary built by `build_brief.py`).
   - `knowledge/cjn/bm25_index.pkl` (serialized `BM25Index` built over the **401** non-`qa_question` documents).
   - `knowledge/chroma_db/` (Chroma persistent collection `"cjn_knowledge"` storing **527** normalized embeddings using `sentence-transformers/all-MiniLM-L6-v2` with cosine distance via `store.py` & `embeddings.py`).

### Hybrid Retrieval & Grounding (`retriever.py`, `bm25.py`, `grounding_verifier.py`)

`HybridCJNRetriever.retrieve` runs two searches in parallel:
- **Dense semantic search** (`Chroma`): matches questions worded differently from the document (e.g. `"paper CV to video"` vs `"video resume"`), returning top 15 results.
- **Keyword search** (`BM25Index` in `bm25.py`): expands acronyms and typos using `knowledge/cjn/synonyms.yaml` (`cgn -> cjn`, `ppu -> tpo`, `gd -> group discussion`, `cinf -> college infomercial`), returning top 15 results.

Results are merged with **Reciprocal Rank Fusion (RRF)**: $\text{score} = \sum \frac{1}{60 + \text{rank}}$, multiplied by **1.25x** if the chunk's `audience` matches the caller (`candidate`, `college`, `employer`) without hiding general chunks, then sorted to return the top 5.

Every LLM output must pass both `verify_grounding` (checks markdown, `CGN`, identity phrasing, banned promise words `fastest/best/guaranteed/instantly/proven`, unprompted competitor names, legacy show names `Talent Idol/Career Tank/New Millionaire/Day in the Life`, PII, invented `"watch"` actions, unauthorized URLs, and ungrounded numbers) and `filter_supported_sentences` (requires word overlap with retrieved context lines; otherwise triggers retry or clean fallback).

In one line: `ingest_cjn.py` turns one curated Markdown file (minus Section 14) into 527 semantic vectors, 401 BM25 docs, a compact brief, and Q&A JSONs, which `retriever.py` fuses via RRF and `grounding_verifier.py` polices before display.

---

## 6. The Answer Order and Why

Inside `AnswerEngineV2.answer` (`backend/app/rag/answer_engine.py`), queries follow a strict priority cascade:

| Priority | Tier / Output | When It Triggers | Why It Works This Way |
|---|---|---|---|
| **1. Pre-Checks** | `tier_1_redirect`, `tier_guardrail`, Greeting | Query asks about Smart Cookie, triggers injection/PII/guarantee shield, or is a `<= 3`-word greeting. | Zero risk, instant response; keeps Smart Cookie out of active CJN scope and stops unsafe inputs immediately. |
| **2. Retrieval Disabled Guard** | `tier_4_unknown` | `answer_engine.retrieval_enabled == False` (automated test safeguard). | Proves the assistant never fabricates product claims without retrieved facts (`test_a5a`). |
| **3. Flagship Answers** | `tier_1_flagship` | Normalized exact match, two-topic compound match (`_combine_flagships`), or semantic + feature-anchor match against `flagship_answers.yaml` (47 entries). | Serves persuasive, 4-part plain-text answers (hook, bullets, audience value, unique closing) in ~212 ms avg without slow local LLM calls or 1-sentence doc stubs. (*Supersedes raw `golden_answers.json` at runtime while keeping `golden_answers.json` in `knowledge/cjn/` for baseline reference.*) |
| **4. Gap Gate** | `tier_4_unknown` | Hybrid search finds no substantive chunks, `best_sim < 0.44 and best_bm25 < 1.6`, or non-generic topic tokens fail overlap (`best_sim < 0.55`). | Prevents hallucinating off-topic answers (like hostel rooms or bus passes); admits what isn't confirmed and offers Ask the team. |
| **5. Hybrid RAG + Ollama** | `tier_2_rag_llm` / `tier_2_rag_fallback` | Real CJN query not covered by the 47 flagship entries. | Lets local Ollama synthesize a tailored 4-part answer from retrieved chunks + `value_props.yaml`, verified sentence-by-sentence; if Ollama is offline or slow (>12s), falls back seamlessly to structured retrieved facts. |

In one line: Serving verified flagship answers first gives speed and consistent persuasion on common questions, while hybrid RAG + Ollama + strict gap gates handle everything else safely.

---

## 7. The Marketing Engine

Beyond answering questions, the assistant guides users toward concrete CJN actions without pushy hype:

- **Audience Paths (`frontend/src/App.jsx`, `marketing/playbook.yaml`)**: Five opening cards (`candidate`, `college`, `employer`, `exploring`, and `tour` 30-second walkthrough) route users into structured bulleted intros via `PATH_INTROS` and `handleActionClick`.
- **9-Question Placement Readiness Quiz (`backend/app/marketing/assessment.py`, `AssessmentModal.jsx`)**: `score_placement_assessment` scores skills, resume, interview readiness, and placement readiness deterministically (0–100) in pure Python, identifies `weakest_area`, and composes a tailored CTA.
- **Resume Quick Check (`backend/app/marketing/resume_check.py`)**: `score_resume_quick_check` checks up to 4000 characters against contact markers, 4 standard resume headings, action verbs, and quantifiable metrics — **stored in memory only (`ZERO text storage`)**.
- **Challenges, Achievement Check & Gamification (`challenges.py`, `achievement_check.py`, `gamification.py`)**: Deterministic quantitative aptitude drills (`apt_1`–`apt_*`) plus optional Ollama interview rubric evaluation (`evaluate_interview_answer`), student milestone badge previews with non-official disclaimers, and daily streaks (`GamificationModel`).
- **Personal Guide & Teacher Pitch (`personal_guide.py`, `teacher_flow.py`)**: `generate_personal_plan` outputs a 3-step roadmap + 2 CTAs tailored by role/year/goal; `generate_teacher_pitch` builds college/principal/faculty briefings.
- **Tracked Links & Redirect Safety (`composer.py`, `redirects.py`)**: `compose_response` pairs each reply with one CTA and implements the **Two-Declines-Stop Rule** (`declines_count >= 2` suppresses bridges and CTAs). `GET /r/{cta_id}` (`handle_tracked_redirect`) checks `ALLOWED_HOSTS = {"cjnnow.com", "www.cjnnow.com"}` to prevent open-redirect attacks, appends UTM parameters (`utm_source`, `utm_medium`, `utm_campaign`, `utm_content`), logs `RedirectClickModel` + `EventModel`, and issues HTTP `307`.
- **Consented Leads & Scoring (`LeadModal.jsx`, `lead_scoring.py`)**: `validate_lead_consent` rejects any submission with HTTP 400 unless `consent is True`. `compute_lead_score_and_temperature` calculates a 10–100 score from audience (`institution/teacher`: +40, `job`: +25), contact completeness (`phone` +15, `role` +10, `college` +10, `notes` +5), and engagement (quiz +20, challenge +15, 3+ messages +5), tagging leads `hot` (`>= 60`), `warm` (`30–59`), or `cold` (`< 30`).
- **Branded Achievement Share Card (`share_card.py`, `ShareCardModal.jsx`)**: `generate_share_card` draws a 1200x630 Pillow PNG in `static/cards/` with nickname, score, CJN branding, zero competitive rankings, and a UTM invite link.
- **A/B Testing, Funnels & Insights (`endpoints.py`, `admin.py`, `reports/`)**: `create_session` assigns variant `A` or `B` (`hash(session_id) % 2`); `answer_engine.py` rotates CTA labels/closings across turns; `GET /admin` and `GET /api/admin/metrics` render live session/lead counts (under HTTP Basic Auth); and CLI scripts (`funnel.py`, `leads_export.py`, `unanswered.py`) export conversion reports and consented CSVs.

In one line: Deterministic Python scoring tools, safe allow-listed `/r` redirects, DPDP consent scoring, and admin/CLI analytics turn chat conversations into measurable candidate, college, and employer funnels.

---

## 8. Data and Privacy

### Database Tables (`backend/app/models/models.py`)

PostgreSQL (`chatbot_db`) defines **10 relational tables**:

| Table (`__tablename__`) | ORM Class | What It Stores |
|---|---|---|
| `sessions` | `SessionModel` | UUID `id`, `persona`, `mode`, `metadata_json`, `is_test`, timestamps. |
| `messages` | `MessageModel` | `session_id`, `role` (`user`/`assistant`), text `content`, `metadata_json` (`sources`, `confidence`, `support_score`, `answer_id`, `tier`, `bridge`, `cta`). |
| `events` | `EventModel` | Telemetry types (`session_started`, `query_answered`, `lead_submitted`, `cta_clicked`, `feedback_submitted`, `assessment_completed`, etc.) + `payload_json`. |
| `feedback` | `FeedbackModel` | `session_id`, `message_id`, `rating` (`+1`/`-1`), `comment` (`answer_id` note). |
| `leads` | `LeadModel` | Consented enquiry contact fields (`name`, `email`, `phone`, `role`, `college`, `notes`), `consent`, `consent_version`, `lead_score`, `temperature`, `lead_type`, `is_institution`, UTM tags. |
| `assessments` | `AssessmentResultModel` | Readiness score (`0–100`), `weakest_area`, strengths, improvements, raw answers JSON. |
| `challenge_results` | `ChallengeResultModel` | Aptitude/interview challenge submissions, correctness, score, feedback. |
| `gamification` | `GamificationModel` | Points, daily `streak_days`, `last_active_date`, `badges_json`. |
| `redirect_clicks` | `RedirectClickModel` | `cta_id`, `destination_url`, `variant`, `path`, UTM parameters, timestamps. |
| `share_cards` | `ShareCardModel` | `nickname`, `score`, `badge`, unique `invite_code`, PNG `card_path`. |

### Privacy Rules & DPDP Protections

- **Never stored:** Raw resume text pasted into `POST /api/resume/check` (`score_resume_quick_check` computes feedback strictly in RAM and never writes it to PostgreSQL or logs). `.env` secrets are gitignored and never printed.
- **Explicit consent:** `POST /api/lead` enforces `validate_lead_consent(req.consent)` — any missing or `false` consent throws HTTP `400`.
- **Right to erasure:** `DELETE /api/data` (`delete_user_data` in `endpoints.py`) deletes matching `LeadModel` and `SessionModel` (cascading to messages, events, feedback, assessments, challenges, gamification) by `email` or `session_id`.
- **Why contact data never reaches the LLM:** `OllamaClient` (`backend/app/llm/ollama.py`) is only called inside `AnswerEngineV2._synthesize_grounded` and `challenges.evaluate_interview_answer` using question text and verified CJN knowledge chunks. Lead details (`name`, `email`, `phone`, `college`, `notes`) go straight from `submit_lead` into PostgreSQL `LeadModel`, never into any model prompt or third-party cloud API. Admin endpoints (`/admin`, `/api/admin/metrics`) are disabled (`404`) unless `ADMIN_USER` and `ADMIN_PASSWORD` are set, and expose only aggregate metrics (zero PII).

In one line: All conversation and consented lead data stay inside local PostgreSQL under explicit opt-in and erasure endpoints, while resume text is never stored and PII is never sent to any AI model.

---

## 9. The Tech Stack in Plain Words

| Layer | Choice | Plain-English Role | Why Chosen |
|---|---|---|---|
| **Backend API** | Python (`3.11+` / `3.14`), FastAPI, Uvicorn, Pydantic | Async web server that checks inputs, runs RAG, streams tokens, and talks to the database. | Fast async streaming (`StreamingResponse` SSE), strong type validation via Pydantic, huge Python AI ecosystem. |
| **Frontend UI** | React 19, Vite 6, Tailwind CSS, Lucide Icons (`frontend/package.json`) | Interactive single-page chat app with structured answer formatting and modals. | Instant hot reload in dev (`vite`), tiny production bundles (`npm run build`), clean utility styling. |
| **Relational DB** | PostgreSQL (`asyncpg` + SQLAlchemy ORM + Alembic) | Stores structured user sessions, leads, clicks, quizzes, and audit events. | ACID reliability, flexible `JSONB` columns for telemetry payloads, safe parameterized `URL.create` for special-character passwords (`config.py`). |
| **Vector & Lexical RAG** | ChromaDB (`cjn_knowledge`), `sentence-transformers/all-MiniLM-L6-v2`, `BM25Index`, `PyYAML` | Finds relevant CJN facts by both meaning (vectors) and exact words/acronyms (BM25). | Runs 100% locally offline (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1` in `embeddings.py`) with zero API fees. |
| **Local LLM** | Ollama (`llama3.2:1b` primary, `llama3.2:3b` fallback via `httpx`) | Turns retrieved CJN facts into natural plain-text answers when no flagship entry matches directly. | Complete data privacy on-device, zero per-token cloud cost, low CPU RAM footprint (`latency_report.md`). |
| **Media & Testing** | Pillow, `pytest`, `httpx` | Generates PNG achievement share cards (`1200x630`) and runs automated tests. | Self-contained image generation and fast unit + async endpoint testing. |

In one line: Every library was chosen so the whole assistant runs locally on standard hardware with fast lookups, predictable privacy, and zero external cloud LLM dependency.

---

## 10. How to Run It

### A. Environment Configuration (`.env`)

Copy `.env.example` to `.env` (**never commit `.env` or print secret values**). Key environment variable names:

| Variable Name | Purpose |
|---|---|
| `APP_SECRET_KEY`, `APP_ENV`, `APP_HOST`, `APP_PORT`, `CORS_ORIGINS` | FastAPI secret, runtime environment, host/port (`127.0.0.1:8000`), and allowed frontend origins. |
| `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `OLLAMA_FALLBACK_MODEL`, `OLLAMA_TIMEOUT_SECONDS`, `OLLAMA_CANDIDATE_MODELS` | Local Ollama endpoint (`http://localhost:11434`), active/fallback models, timeout, and benchmark candidates. |
| `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD` | PostgreSQL connection parameters (`chatbot_db`). |
| `EMBEDDING_MODEL`, `CHROMA_PERSIST_DIRECTORY`, `RETRIEVAL_TOP_K` | SentenceTransformer model (`all-MiniLM-L6-v2`), Chroma folder (`./knowledge/chroma_db`), and default top-K retrieval count. |
| `RATE_LIMIT_PER_MINUTE`, `MAX_INPUT_CHAR_LENGTH` | Per-IP rate limit (30/min) and maximum user message length (1000 chars). |
| `CJN_URL`, `CJN_SIGNUP_URL`, `CJN_APP_URL`, `CJN_COLLEGE_URL`, `CJN_EMPLOYER_URL`, `CJNNOW_URL` | Outbound destination links used by CTAs. |
| `ADMIN_USER`, `ADMIN_PASSWORD` | HTTP Basic credentials for `/admin` and `/api/admin/metrics` (portal returns 404 when unset). |
| `UTM_SOURCE`, `UTM_MEDIUM`, `UTM_CAMPAIGN`, `CONSENT_VERSION`, `DATA_RETENTION_DAYS` | Default UTM tracking tags and DPDP consent metadata. |

### B. Step-by-Step Commands (Windows PowerShell)

```powershell
# 1. Create .env from template and set DB_PASSWORD / optional ADMIN credentials
Copy-Item .env.example .env

# 2. Apply database migrations (from backend/ or using backend/alembic.ini)
# Exact host PostgreSQL setup step not verified against a fresh empty database in this session; check backend/alembic.ini.
python -m alembic -c backend/alembic.ini upgrade head

# 3. Rebuild Chroma + BM25 + brief from knowledge/cjn/cjn_master_knowledge.md
python -m backend.app.rag.ingest_cjn --rebuild

# 4. Validate all 47 flagship entries against cjn_master_knowledge.md
python -m backend.app.rag.verify_flagship

# 5. Start FastAPI backend on http://127.0.0.1:8000 (keep running in background)
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

# 6. Install & run React + Vite frontend on http://127.0.0.1:5173
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173

# 7. Verify live backend health (DB + Ollama + Chroma 527 docs)
curl.exe -s --max-time 10 http://127.0.0.1:8000/api/health

# 8. Run tests and evaluation suites (from repository root)
python -m pytest -v
python tests/run_answer_quality_eval.py
python tests/run_cjn_eval.py
```

*Frontend production build:* `cd frontend; npm run build`.

In one line: Configure `.env`, migrate PostgreSQL, run `ingest_cjn --rebuild` + `verify_flagship`, launch Uvicorn (`:8000`) and Vite (`:5173`), and verify `/api/health` and `pytest`.

---

## 11. Testing and Quality

| Suite / Tool | What It Measures | Observed Results & Notes |
|---|---|---|
| **`python -m pytest -v`** (14 files, 70 test functions) | Unit tests for config, chunker, grounding rules, input guardrails, CJN-only scope (`D1`–`D10` regressions + `test_cjn_focus_no_unprompted_jnn`), RRF retrieval, composer CTAs, quizzes, lead scoring/consent, share card, and API routes. | Observed at commit `a4e293e`: **66 passed, 4 skipped** (`tests/test_api.py` skipped when PostgreSQL was unreachable inside the sandbox). Not re-run after editing `README.md` (`b0281c9`), and `test_smart_cookie` standalone run on `b0281c9` was cancelled while importing Torch. |
| **`python -m backend.app.rag.verify_flagship`** | Verifies all **47** flagship entries against non-Section-14 lines of `cjn_master_knowledge.md`, sentence lengths (`<= 22` words), word counts, zero markdown/promise words/competitors/`Q:`/`A:`, and valid follow-up IDs. | Observed at `a4e293e`: **47/47 PASSED** ([flagship_audit.md](test-reports/flagship_audit.md)). |
| **`python tests/run_answer_quality_eval.py`** (`tests/cjn_blind_v2.json`) | Evaluates 40 unseen blind queries for persuasion structure, flagship hit rate, forbidden tokens, latency, support score, and 20-query x 3 consistency. | Observed in `answer_quality_report.md` (before `a4e293e` JNN cleanup): **39/40 (97.5%)** persuasion pass (`bv2_emp_05` flagged `weak_employer_framing`), **28/40 (70.0%)** direct flagship hits, **0** forbidden tokens, **20/20 (100.0%)** 3x consistency, flagship avg **212.1 ms** (`p95 254.8 ms`), fallback avg **550.7 ms**, **100.0%** support score. *Honest limitation:* ran in sandbox where Ollama was offline, so 10 `tier_2_rag_fallback` queries tested the structured fallback path rather than live Ollama inference. |
| **`python tests/run_cjn_eval.py`** (`docs/test-reports/cjn_rag_eval.md`) | Baseline retrieval Hit@1 / Hit@3, key-fact recall, and grounding over 378 document queries + 60 blind queries. | Saved report from `2026-12-01T05:41Z`: Document set **87.3%** Hit@1 / **99.5%** Hit@3 (0s P50); Blind set (60) **88.3%** Hit@1 / **96.7%** Hit@3 (**0.558s** P50, **1.949s** P95), **0** forbidden violations. *(Predates the flagship engine upgrade.)* |
| **Model Latency Benchmark (`docs/test-reports/latency_report.md`)** | CPU Ollama latency, TTFT, and tokens/sec across candidate local models (20 questions). | `llama3.2:1b`: **1757.9 ms** P50, **320.8 ms** TTFT, **17.8 tok/s**, 95% grounding; `llama3.2:3b`: **2128.9 ms** P50, **7.0 tok/s**, 100% grounding. |
| **Frontend Build (`npm run build`)** | Type/syntax bundling of `frontend/` via Vite. | Observed at `a4e293e`: built `dist/` cleanly in **5.26s**. |
| **Lint (`ruff` / `black`)** | Python style formatting check. | Not installed in the inspected Python environment. |

In one line: Automated checks pass across flagship auditing (47/47), defect regressions + core tests (66 passed, 4 DB tests skipped in sandbox), and blind persuasion evals (39/40), while live Ollama inference latency on the post-flagship blind set remains unmeasured end-to-end inside sandbox.

---

## 12. Limits and Next Steps

- **Smart Cookie deferred to Stage 2:** All Smart Cookie content lives in `archive/smart_cookie/` (72 files), and queries asking about Smart Cookie get a friendly one-sentence pointer to `https://www.smartcookie.in`. Adding Smart Cookie back later requires ingesting a clean master document into a separate/tagged collection and updating UI routes.
- **Facts marked "not confirmed" (`docs/content-validation.md`):** Onboarding steps for colleges and employers, overall commercial pricing beyond portal AI Interview Razorpay snapshot fees (`Rs. 11.80`–`47.20`), mobile app confirmation, Project Showcase scope vs demo walkthrough, GD biometric/eye-contact claims, and channel numbering discrepancy (`0–5` on public site vs `1–8` in demo) remain queued for CJN team confirmation.
- **Current code gaps & technical debt observed:**
  - `question_bank/` is currently empty.
  - `chat_stream_endpoint` (`endpoints.py:272-375`) streams SSE tokens directly without committing `MessageModel` / `EventModel` rows to PostgreSQL (unlike `chat_endpoint` lines `218-253` which does persist turns and events).
  - Session memory (`intent_router`), anti-repetition history (`_SESSION_MEMORY`), `_QUERY_CACHE`, and rate limits (`_request_timestamps`) live in Python process memory rather than Redis, so restarting Uvicorn resets them.
  - `backend/app/api/admin.py` dynamically updates `total_sessions`, `total_leads`, and conversion rate from PostgreSQL, while the path breakdown, temperature, and CTA tables (`lines 257-299`) still hold placeholder HTML rows and `line 251` text still reads `"66 verified answer cards"`.
  - Importing Torch + SentenceTransformers takes ~40 seconds cold on Windows startup.
  - `docs/test-reports/answer_quality_report.md` and `cjn_rag_eval.md` have not yet been re-run against live host Ollama after commit `a4e293e`.

In one line: The assistant is production-clean for CJN demonstrations today, with future work centered on streaming DB persistence, live `/admin` breakdown queries, confirming Section 14 product gaps, and Phase 2 Smart Cookie integration.

---

## 13. Glossary

- **RAG (Retrieval-Augmented Generation):** Looking up verified facts from a knowledge base first and giving only those facts to an AI model to summarize.
- **Embedding:** A list of numbers representing the meaning of a sentence so similar questions match even when worded differently (`sentence-transformers/all-MiniLM-L6-v2`).
- **Vector Store:** A specialized database (`ChromaDB`) that stores embeddings and finds the closest meaning matches quickly.
- **Chunk:** A small, self-contained slice of a document (`<= 80` words target here) with a section header attached so retrieval returns exact facts instead of huge pages.
- **BM25:** A classic keyword ranking formula that scores exact word and acronym matches (`TPO`, `GD`, `QR`).
- **RRF (Reciprocal Rank Fusion):** A simple formula combining dense vector rank and keyword BM25 rank into one fair shortlist (`k = 60`).
- **LLM (Large Language Model):** An AI model that writes fluent text (`llama3.2:1b` / `llama3.2:3b`).
- **Ollama:** Local software running open-weight LLMs on your own PC (`http://localhost:11434`) without sending data to cloud APIs.
- **Grounding:** Restricting every claim in an answer to verified source material present in the context pack.
- **Hallucination:** When an AI model confidently invents a fact, number, URL, or promise that is not in its source documents.
- **Flagship Answer:** One of the 47 hand-authored, verified 4-part responses in `knowledge/cjn/flagship_answers.yaml`.
- **Golden Answer:** Earlier verbatim document Q&A responses in `knowledge/cjn/golden_answers.json` (23 entries, now superseded at runtime by `flagship_answers.yaml`).
- **CTA (Call to Action):** The single clear next-step button below a bot answer (`Join as a candidate`, `Watch live`, `Ask the CJN team`).
- **UTM Parameters:** Short query tags (`utm_source`, `utm_medium`, `utm_campaign`, `utm_content`) added to outbound URLs to track which button and variant drove traffic.
- **SSE Streaming (Server-Sent Events):** Sending an HTTP response piece by piece (`meta`, `token`, `done`) so words appear progressively on screen.
- **DPDP Compliance:** Following India's Digital Personal Data Protection principles — requiring explicit opt-in consent before storing leads (`POST /api/lead`) and supporting deletion (`DELETE /api/data`).
- **HTTP Basic Auth:** Simple username/password header check protecting `/admin` and `/api/admin/metrics`.
- **Alembic Migration:** A versioned Python script under `backend/alembic/versions/` that creates or upgrades SQL database tables safely.

In one line: Together these terms describe a system where meaning + keyword search feed a local model behind strict safety checks and measurable conversion tracking.

---

## Real Numbers Snapshot (Verified from Repository Files)

### Summary Counts

| Metric | Count | Verified Source |
|---|---:|---|
| **HTTP Route Handlers** | **20** (+1 `/static` mount) | `main.py`, `endpoints.py`, `redirects.py`, `admin.py` |
| **PostgreSQL Tables** | **10** | `backend/app/models/models.py` |
| **Test Functions (`test_*.py`)** | **70** (across 14 files) | `tests/test_*.py` |
| **Flagship Answers** | **47** | `knowledge/cjn/flagship_answers.yaml`, `flagship_audit.md` |
| **Indexed Chunks / Vectors** | **527** (`275` chunks, `126` `qa_question`, `126` `qa_full`) | `knowledge/cjn/chunks.json`, `/api/health` |
| **BM25 Indexed Docs** | **401** | `ingest_cjn.py` (`527 - 126 qa_question`) |
| **Section 11 Q&A Records** | **126** | `knowledge/cjn/qa_records.json` |
| **Golden Answers (baseline JSON)** | **23** | `knowledge/cjn/golden_answers.json` |
| **Alembic Migration Scripts** | **2** | `backend/alembic/versions/` |
| **Archived Files** | **125** (`53` legacy CJN, `72` Smart Cookie) | `archive/legacy_cjn/`, `archive/smart_cookie/` |

### Complete List of API Endpoints (20 Routes)

| Method | Path | Handler | Source File |
|---|---|---|---|
| `GET` | `/` | `root` | `backend/app/main.py` |
| `GET` | `/api/health` | `get_health` | `backend/app/api/endpoints.py` |
| `POST` | `/api/session` | `create_session` | `backend/app/api/endpoints.py` |
| `POST` | `/api/chat` | `chat_endpoint` | `backend/app/api/endpoints.py` |
| `POST` | `/api/chat/stream` | `chat_stream_endpoint` | `backend/app/api/endpoints.py` |
| `POST` | `/api/assessment/submit` | `submit_assessment` | `backend/app/api/endpoints.py` |
| `POST` | `/api/challenge/submit` | `submit_challenge` | `backend/app/api/endpoints.py` |
| `POST` | `/api/achievement-check` | `check_achievements` | `backend/app/api/endpoints.py` |
| `POST` | `/api/teacher-flow` | `get_teacher_flow` | `backend/app/api/endpoints.py` |
| `POST` | `/api/lead` | `submit_lead` | `backend/app/api/endpoints.py` |
| `DELETE` | `/api/data` | `delete_user_data` | `backend/app/api/endpoints.py` |
| `POST` | `/api/feedback` | `submit_feedback` | `backend/app/api/endpoints.py` |
| `POST` | `/api/card/generate` | `create_share_card` | `backend/app/api/endpoints.py` |
| `GET` | `/api/gamification/daily` | `get_daily_gamification` | `backend/app/api/endpoints.py` |
| `POST` | `/api/gamification/activity` | `log_gamification_activity` | `backend/app/api/endpoints.py` |
| `POST` | `/api/resume/check` | `check_resume_endpoint` | `backend/app/api/endpoints.py` |
| `POST` | `/api/personal-guide` | `personal_guide_endpoint` | `backend/app/api/endpoints.py` |
| `GET` | `/r/{cta_id}` | `handle_tracked_redirect` | `backend/app/api/redirects.py` |
| `GET` | `/api/admin/metrics` | `get_admin_metrics` | `backend/app/api/admin.py` |
| `GET` | `/admin` | `admin_insights_ui` | `backend/app/api/admin.py` |

