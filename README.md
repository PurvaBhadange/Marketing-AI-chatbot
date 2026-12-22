# CJN Assistant (Continuous Job Network)

A local-first conversational AI assistant for **Continuous Job Network (CJN)** (`https://cjnnow.com/`), built to serve students/candidates, colleges/TPOs, and employers with verified answers, hybrid retrieval-augmented generation, structured conversion paths, and consent-based lead capture.

## Run on your computer

Download and extract the branch ZIP first. Choose **one** option because both use port 5173. Localhost only reaches the computer running the command.

- **Browser demo**. Install Node.js 22 LTS. On Windows double-click `Start-Demo.cmd` and keep the terminal open. On other systems run `cd frontend && npm ci && npm run demo`. The browser opens automatically. The curated guide, plans, quiz and copy review run without an API or model. This mode does not start port 8000. Stop with Ctrl+C.
- **Full local stack**. Start Docker Desktop with Linux containers. On Windows double-click `Start-Full.cmd` or run `docker compose up --build -d` from this folder. Allow several GB of disk space and internet access for dependencies, CPU PyTorch, MiniLM and Llama. Open [CJN](http://127.0.0.1:5173) and [API docs](http://127.0.0.1:8000/docs) after startup. Check [health](http://127.0.0.1:8000/api/health). If needed run `docker compose ps -a` and `docker compose logs --tail 50`. Stop with `docker compose down`. The database, keys, generated cards and Ollama models remain in Docker volumes.

> **Scope Note:** This assistant currently covers **CJN only**. Legacy multi-product Smart Cookie materials are archived in `archive/smart_cookie/`.

---

## Review campaign copy

Open **Check copy** and paste one claim per line. The local MiniLM model compares each line with confirmed CJN passages. Exact matches show the source wording. Related passages need human review. Risk labels identify issues such as hiring promises, identity errors and unsupported numbers. No match means that the checker found insufficient evidence. None of these labels constitutes publication approval.

Try these two lines together.

```text
CJN stands for Continuous Job Network.
CJN guarantees a job.
```

The endpoint accepts up to eight nonblank lines, 300 characters per line and 1,500 characters total. Drafts are processed in memory. Closing the dialog retains the draft until the session changes or the page reloads.

## Key Capabilities

- **Flagship-First Answer Engine (`backend/app/rag/answer_engine.py`)**: Matches queries against 47 hand-authored, audited flagship entries (`knowledge/cjn/flagship_answers.yaml`) with multi-topic compound combining, session-level closing/CTA rotation, and deduplicated follow-up chips.
- **Hybrid RAG + Local Ollama Synthesis**: Fuses Chroma vector search (`cjn_knowledge`, 527 vectors via `sentence-transformers/all-MiniLM-L6-v2`) and BM25 lexical search (`knowledge/cjn/chunks.json`) using Reciprocal Rank Fusion (`k = 60`) with audience boosting, paired with local Ollama inference (`llama3.2:1b` by default).
- **Wording & Grounding Guardrails**: Enforces input protection (prompt injection, contact-request shield, anti-guarantee) and output verification (`grounding_verifier.py` + `filter_supported_sentences` runtime support scoring).
- **Structured Frontend (`frontend/src/`)**: React + Vite UI with five role/tour quick actions, structured hook/label/bullet rendering (`MessageBubble.jsx`), progressive streaming reveal, interactive assessment modals, and `answer_id` feedback logging.
- **Conversion & Privacy Controls**: Consented lead capture (`POST /api/lead`), allow-listed UTM outbound redirects (`/r/{cta_id}` restricted to `cjnnow.com`), HTTP Basic Auth admin metrics (`/admin`, `/api/admin/metrics`), and token-protected session erasure (`DELETE /api/data`).

---

## System Architecture

```mermaid
flowchart LR
    U["End Users\n(Students, Colleges, Employers)"] -->|"HTTP :5173"| FE["React + Vite UI\nStructured Chat & Modals"]
    FE -->|"/api & /r proxy"| API["FastAPI Gateway (:8000)\nSSE, Leads, /r, Admin"]
    API -->|"SQLAlchemy Async"| DB[("PostgreSQL\nSessions, Leads, Feedback")]
    API -->|"Rate Limit & Auth"| GR["Guardrails & Auth\nInput Shields, Basic Auth"]
    API -->|"answer() / stream()"| ENG["Answer Engine v2\nFlagship + Support Checker"]
    API -->|"compose CTA"| PB["Playbook & Composer\nCTAs, Value Props, Bridges"]
    ENG -->|"value props"| PB
    ENG -->|"exact / cosine match"| FS[("Flagship & Brief\n47 YAML Entries + Brief")]
    ENG -->|"hybrid top-5"| RET["Hybrid RRF Retriever\nDense + BM25 (k=60)"]
    ENG -.->|"grounded draft"| LLM["Local Ollama LLM\nllama3.2:1b (:11434)"]
    RET -->|"dense + lexical"| VS[("Chroma & BM25\n527 vectors + JSON")]
```

- Detailed architecture documentation: [ARCHITECTURE.md](ARCHITECTURE.md)
- Interactive Archify system diagram (local generated HTML): `.archify/architecture-cjn-chatbot-20261201-200400/cjn-architecture.html`

---

## Repository Structure

```text
Marketing-AI-chatbot/
├── backend/
│   └── app/
│       ├── api/            # FastAPI routes, SSE streaming, /r redirects, HTTP Basic /admin
│       ├── core/           # Config, async DB session, guardrails, intent router, normalizer
│       ├── llm/            # Local Ollama async client & warm-up lifecycle
│       ├── marketing/      # Playbook loader, Reply Contract composer, assessment, personal guide
│       ├── models/         # SQLAlchemy ORM models
│       ├── rag/            # AnswerEngineV2, hybrid RRF retriever, ingestion, flagship verifier
│       ├── reports/        # Funnel analytics, unanswered tracker, DPDP lead export CSV
│       └── schemas/        # Pydantic request/response contracts
├── frontend/
│   ├── src/                # App.jsx, MessageBubble, OpeningButtons, ChatInput, modals
│   └── vite.config.js      # Vite :5173 dev server and proxy to FastAPI :8000
├── knowledge/
│   └── cjn/                # cjn_master_knowledge.md, flagship_answers.yaml, brief.md, Chroma & BM25
├── marketing/              # playbook.yaml & value_props.yaml
├── tests/                  # pytest suites, defect regressions (D1-D10), blind evals
└── docs/                   # Project overview, content validation notes, verification reports
```

---

## Quick Start (Local Development)

### Prerequisites

- **Python**: `3.12` (tested)
- **Node.js**: `18+`
- **PostgreSQL**: running instance (database `chatbot_db`)
- **Ollama**: running locally at `http://localhost:11434` (e.g., `ollama pull llama3.2:1b`)

### 1. Environment Setup

Copy `.env.example` to `.env` and fill in local credentials and URLs:

```powershell
Copy-Item .env.example .env
```

Key variables in `.env.example`:
- **Database**: `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`
- **Ollama**: `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `OLLAMA_FALLBACK_MODEL`, `OLLAMA_TIMEOUT_SECONDS`
- **RAG**: `EMBEDDING_MODEL`, `CHROMA_PERSIST_DIRECTORY`, `RETRIEVAL_TOP_K`
- **Optional Admin & URLs**: `ADMIN_USER`, `ADMIN_PASSWORD`, `CJN_URL`, `CJN_SIGNUP_URL`, `CJN_COLLEGE_URL`, `CJN_EMPLOYER_URL`

> Never commit `.env` or credential values to Git.

Use an activated Python 3.12 virtual environment at the repository root. Create the PostgreSQL database and role configured in your local environment first. Run Ollama locally. The default model is 1B. The larger fallback is optional.

```bash
python -m pip install -r requirements.txt
python -m alembic -c backend/alembic.ini upgrade head
python -m alembic -c backend/alembic.ini check
ollama pull llama3.2:1b
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

Download the encoder before starting the API because the application uses the offline Hugging Face cache. For CPU deployments, install the appropriate CPU build of PyTorch before installing the requirements. The verified environment used PyTorch 2.16.0+cpu. Keep admin credentials empty unless deploying the dashboard behind HTTPS with restricted access.

### 2. Knowledge Index & Flagship Audit

Rebuild the Chroma + BM25 index from `knowledge/cjn/cjn_master_knowledge.md` and validate all flagship entries:

```powershell
python -m backend.app.rag.ingest_cjn --rebuild
python -m backend.app.rag.verify_flagship
```

### 3. Run Backend (`http://127.0.0.1:8000`)

```powershell
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Verify server health at `http://127.0.0.1:8000/api/health` (reports PostgreSQL, Ollama, and Chroma `cjn_knowledge` status).

### 4. Run Frontend (`http://127.0.0.1:5173`)

```powershell
cd frontend
npm ci
npm run dev -- --host 127.0.0.1 --port 5173
```

To build the production frontend bundle:

```powershell
cd frontend
npm run build
```

---

## Testing, Evaluation & Reports

Use a dedicated migrated test database. Tests write records and generate PNG files. Start the API with a test-only rate limit of at least 60 requests per minute for the live 30-question suite, which also issues ten stream requests. Keep the normal limit in production.

```bash
python tests/smoke_test_30q.py
cd frontend
npx playwright install chromium
npm test
```

Playwright starts Vite if needed. Set CHROMIUM_PATH for an existing Chromium executable. Use the same origin for the production bundle and reverse proxy /api, /r and /static to FastAPI. Disable proxy buffering for the stream route. Vite's development proxy is only active during development.

**Erasing data** — Choose Erase chat before reloading or starting another chat. New Chat starts a separate session and leaves the previous records in PostgreSQL. The browser holds the deletion token only in memory. For older sessions or lost tokens, provide an authenticated support process before public launch. See [release notes](docs/release-review.md).


```powershell
# Full unit, grounding, guardrail, and D1-D10 defect regression suite
python -m pytest -v

# Audit all 47 flagship entries against cjn_master_knowledge.md (Section 14 excluded)
python -m backend.app.rag.verify_flagship

# Run the 40-question blind persuasion eval and 20x3 reliability benchmark
python tests/run_answer_quality_eval.py

# Run baseline CJN evaluation
python tests/run_cjn_eval.py

# Generate synthetic/live funnel report or consented DPDP leads CSV
python -m backend.app.reports.funnel --demo-seed
python -m backend.app.reports.leads_export --output docs/test-reports/leads_export.csv
```

---

## Documentation Index

| Document | Purpose |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design across ingestion, retrieval, flagship engine, verifier, and UI |
| [CHANGELOG.md](CHANGELOG.md) | Release history and milestone changes |
| [ROADMAP.md](ROADMAP.md) | Planned development phases |
| [ENGINEERING_STANDARDS.md](ENGINEERING_STANDARDS.md) | Repository engineering conventions |
| [DECISIONS.md](DECISIONS.md) | Recorded architecture and scope decisions |
| [docs/PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md) | Detailed project walkthrough |
| [docs/content-validation.md](docs/content-validation.md) | Section 14 notes and content validation log |
| [docs/test-reports/flagship_audit.md](docs/test-reports/flagship_audit.md) | Automated verification audit of the 47 flagship answers |
| [docs/test-reports/answer_quality_report.md](docs/test-reports/answer_quality_report.md) | 40-query blind v2 evaluation & 20x3 reliability report |
| [docs/test-reports/answer_review_sheet.md](docs/test-reports/answer_review_sheet.md) | 25-sample blind human review sheet |

### Chat language

Choose English, हिंदी or मराठी above the conversation. The selection survives a reload in the same tab when session storage is available. Switching preserves earlier turns. English uses the normal API. Hindi and Marathi use 47 curated topics in `frontend/src/guide.json` locally, with keyword matching, suggested questions and a fallback for unknown topics. Those turns are not added to server memory. The quiz, copy review and other tools remain in English. Run `npm test -- language.spec.js` from frontend with the API running for the mobile and desktop language checks.

### CJN manual guidance

Ask how CJN helps students, how to list a vacancy, or which job statistics each dashboard shows. Try “I know HTML and CSS. What should I learn next?” followed by “Which feature should I use?” The [manual retrieval guide](docs/manual-retrieval.md) explains coverage, privacy exclusions, testing and updates.

### Multi-part questions

The widget and browser demo use `frontend/src/coverage.js` to combine guidance by subject. The current question determines the audience. Short follow-ups can reuse the previous audience. For example, a college looking to attract employers should get campus guidance. The widget limits suggested buttons separately from answer sections. Hindi and Marathi can combine matching translated guide cards.

The demo relies on curated content. It cannot check live jobs, account permissions or current prices. Update the guide and review the related advice when services change. Run `npm test -- coverage.spec` from `frontend` to replay the seven-question conversation. Set `DEMO_URL` to a running demo root ending in a slash to exercise the static widget.

### Explore CJN

Choose **Surprise me** or ask about a portal feature. Try **What else?** for a related topic. The [portal review](docs/portal-discovery.md) covers sources, limitations and maintenance.

### Add the floating chat to CJN

The root page is a demonstration with links to cjnnow.com. The assistant itself lives at `/?widget=1`. Deploy frontend/dist at a dedicated HTTPS origin that also proxies /api, /static and /r to the backend. Include this script once in the CJN site layout, replacing the example hostname with that origin.

```html
<script defer src="https://chat.example.com/cjn-widget.js"></script>
```

The loader creates an **Ask CJN** button in the bottom right. It loads the chat only on first open. Set `data-open="desktop"` for the preview behavior or `data-open="true"` to open immediately. Minimizing keeps the iframe mounted, retaining the conversation until the host page is unloaded. The shadow root and iframe keep styles separate. The widget does not read candidate account data.

Allow that origin in the host page's script-src and frame-src policies. Restrict the chat origin's frame-ancestors policy to approved CJN origins and itself. Check that no conflicting X-Frame-Options rule blocks your approved host. Test in staging and disable any competing chat launcher before rollout. For the static demo, the widget uses only the curated browser guide.

### Multi-question guidance

Try asking “I know Python and SQL, want remote work, and have only two weeks. How should I prepare for interviews without paying?” Then try “Write a mentor message”.

The browser advisor combines question-level matching with curated scenarios, budget guidance and adjustable planning steps. It looks at up to eight preceding user messages in this tab. English includes the additional Q&A search. Hindi and Marathi support the plan and existing localized guide. These replies run in the widget before the backend chat request. They are not stored in server history. The public demo has no live vacancies or access to personal accounts.

When the source changes, review knowledge/cjn/qa_records.json and run `node frontend/scripts/export-guide.mjs` from the repo root. The export excludes historical AI Interview prices. Check the generated answers before publishing. Run the frontend tests with the backend running. The static site also needs the updated advisor, discovery module and exported answers.

### Guided assistance and recovery

The public demo runs its guidance in the browser. It uses the same reviewed workflows as the API in `frontend/src/assistance.json`. Each entry has input patterns, optional previous topics, an answer, a destination and suggested replies. English has the widest coverage. Selected troubleshooting and pricing paths have Hindi and Marathi replies. The widget falls back to existing language content when a translation is absent. The API returns English guidance.

Try these in a single conversation.

- “Nothing is working” → “OTP not received” → “Still no code”
- “Tell me about your Python course” → “What about its fees?” → “Is it available online?”
- “I want to become a data scientist but I don't know where to start” → “I know Excel”
- “AI Interview vs mock interview” → “Which one is better?” → “How much does it cost?”

The widget uses the last response topic. The API retains this topic in its bounded in-process session history. Restarting the API or changing workers can lose context. Starting a new chat clears the active topic. The assistant has no authenticated CJN account or ticket API. It can explain where to look, suggest checks and prepare a support message. It cannot verify private records or send a request. Never enter OTPs, passwords or documents in chat.

The backend checks reviewed workflows before the existing manual and flagship retrieval paths. Queries reaching hybrid search get one combined search and up to three additional searches for distinct subquestions. Candidates must pass topic and score checks for a reserved slot. This retrieval runs on the backend only.

The authenticated admin page at `/admin` reports stored API activity. Its counters cover answered questions, requests for clarification, troubleshooting, user-confirmed fixes, referrals and missing evidence. These are event counts, not estimates of accuracy. In-browser replies never reach these counters. The existing API chat storage still retains submitted messages. The new workflow metric stores a category only.

Run `python -m pytest tests/test_assistance.py` with the test database configured. Run `npm test -- assistance.spec.js` from `frontend` with the API running or set up a Playwright base URL pointing to the demo build.
