# ARCHITECTURE.md: System Architecture & Technical Design

> **Interactive Architecture Visualizations**:
> - 📊 [Interactive System Architecture Diagram](file:///docs/diagrams/system-architecture.html) (Local-first standalone architecture, boundary isolation, data persistence)
> - 🔄 [Interactive Chat Request Lifecycle Diagram](file:///docs/diagrams/chat-flow.html) (End-to-end sequence from user prompt through guardrails, Chroma RAG, Ollama synthesis, to UI render)

## 1. System Overview & Layered Architecture
The **Marketing AI Chatbot** is built as a modular multi-tier application designed for standalone local execution and future embeddability.

```
+-------------------------------------------------------------------------------+
|                             PRESENTATION TIER                                 |
|   React 18 + Vite + Tailwind CSS (Polished with Unslop Craft Standards)      |
|   - Chat View (Streaming Markdown, Mode Transitions)                         |
|   - Interactive Assessment & Quiz Cards                                       |
|   - Shareable Badge & Card Preview (Pillow Image Export)                      |
|   - Consented Lead Form Modal (India DPDP Act Compliant)                      |
+-------------------------------------------------------------------------------+
                                      |  HTTP / REST / SSE Streaming
                                      v
+-------------------------------------------------------------------------------+
|                             APPLICATION TIER                                  |
|   FastAPI (Python 3.14 / 3.11+) Asynchronous REST API                         |
|   - Endpoints: /api/chat, /api/assessment, /api/lead, /api/privacy, /api/health|
|   - Request Validation (Pydantic v2)                                          |
|   - Dependency Injection & Security Middleware                                |
+-------------------------------------------------------------------------------+
                                      |
         +----------------------------+----------------------------+
         v                                                         v
+-----------------------------+                           +---------------------+
|      WORKFLOW ORCHESTRATION |                           | DETERMINISTIC       |
|   LangGraph StateGraph      |                           | ENGINES             |
|   - Discover State          |                           | - Scoring Engine    |
|   - Play/Assess State       |                           | - Recommendation    |
|   - Explore/Connect State   |                           | - Gamification      |
|   - Guardrails & Fallbacks  |                           | - Share Card Engine |
+-----------------------------+                           +---------------------+
         |                                                         |
         v                                                         v
+-----------------------------+                           +---------------------+
|    KNOWLEDGE & LLM TIER     |                           |    DATA TIER        |
| - Ollama Client (Local API) |                           | - PostgreSQL 18     |
| - Chroma Vector DB          |                           | - SQLAlchemy 2.0    |
| - Sentence Transformers     |                           | - Alembic Migration |
|   (all-MiniLM-L6-v2)        |                           |                     |
+-----------------------------+                           +---------------------+
```

---

## 2. Request Lifecycle & Information Flow
1. **User Input**: User submits a message via the React chat interface.
2. **Session Identification**: Anonymous session ID is extracted from headers or auto-generated.
3. **State Evaluation (LangGraph)**:
   - Evaluates current conversational mode (`DISCOVER`, `PLAY`, `EXPLORE`).
   - Determines intent: Product query, assessment answer, skill quiz response, or general chat.
4. **Deterministic Execution**:
   - If an assessment answer is submitted: Python code calculates category weights and updates cumulative scores.
5. **Knowledge Retrieval (RAG)**:
   - If a product question is asked: Query is embedded using `all-MiniLM-L6-v2`.
   - Vector search in Chroma against `Smart Cookie` and `CJN` collections.
   - If cosine similarity < 0.65 (threshold): Returns graceful fallback ("I'm not sure" + product URL).
6. **Ollama Synthesis**:
   - Prompt is constructed with system guardrails, retrieved context, and conversation history.
   - Ollama streams token responses back via FastAPI to the user.
7. **Attribution & Gamification**:
   - Relevant action cards or UTM links are surfaced based on user profile.
   - Session activity and streaks are persisted in PostgreSQL.

---

## 3. Database Schema & Data Models
All models are managed using async SQLAlchemy 2.0:

1. **`sessions`**:
   - `id` (UUID, PK)
   - `created_at`, `updated_at` (Timestamp)
   - `mode` (Enum: DISCOVER, PLAY, EXPLORE)
   - `user_persona` (String: student, teacher, fresher, job_seeker)
   - `metadata_json` (JSONB)
2. **`assessment_attempts`**:
   - `id` (UUID, PK)
   - `session_id` (FK -> sessions.id)
   - `assessment_type` (Enum: career_readiness, aptitude, interview_prep)
   - `answers_json` (JSONB)
   - `calculated_score` (Float)
   - `category_breakdown` (JSONB)
   - `completed_at` (Timestamp)
3. **`leads` (Consented Data Only)**:
   - `id` (UUID, PK)
   - `session_id` (FK -> sessions.id)
   - `name` (String, nullable)
   - `contact_value` (String, encrypted/hashed or plain with consent)
   - `college_name` (String, nullable)
   - `consent_given` (Boolean, strictly True)
   - `consent_text_version` (String, e.g. `v1.0-2026`)
   - `consent_timestamp` (Timestamp)
4. **`analytics_events`**:
   - `id` (UUID, PK)
   - `session_id` (FK -> sessions.id)
   - `event_name` (e.g., `assessment_started`, `assessment_completed`, `cjn_click`, `smartcookie_click`)
   - `utm_campaign` (String)
   - `created_at` (Timestamp)

---

## 4. API Endpoints Table

| Method | Endpoint | Description | Request Body / Params |
|---|---|---|---|
| `GET` | `/api/health` | Healthcheck (Ollama + DB status) | None |
| `POST` | `/api/chat` | Send message and stream response | `{ session_id, message }` |
| `GET` | `/api/assessment/questions` | Fetch questions for career readiness | `{ type: "career_readiness" }` |
| `POST` | `/api/assessment/submit` | Submit answers and get code-scored result | `{ session_id, answers }` |
| `POST` | `/api/card/generate` | Generate shareable Pillow PNG card | `{ session_id, score_id }` |
| `POST` | `/api/lead/submit` | Save consented lead information | `{ session_id, name, contact, college, consent: true, consent_version }` |
| `POST` | `/api/privacy/delete-data` | India DPDP Act compliant data deletion | `{ session_id }` |

---

## 5. Repository Folder Structure
```
Marketing-AI-chatbot/
├── .agents/
│   └── skills/
│       ├── unslop/               # Craft auditing and UI design skill
│       └── archify/              # Interactive diagram generator
├── backend/
│   ├── app/
│   │   ├── api/                  # FastAPI routers (chat, assessment, lead, privacy)
│   │   ├── core/                 # Config (.env), database, logging, guardrails
│   │   ├── models/               # SQLAlchemy DB models
│   │   ├── schemas/              # Pydantic request/response schemas
│   │   ├── engines/              # Deterministic scoring, recommendation, Pillow cards
│   │   ├── rag/                  # Chroma vectorstore, embeddings, chunking
│   │   ├── flows/                # LangGraph conversational state machines
│   │   └── llm/                  # Local Ollama client interface
│   ├── alembic/                  # Database migration scripts
│   ├── requirements.txt          # Python dependencies
│   └── Dockerfile                # Future containerization (standalone)
├── frontend/
│   ├── src/
│   │   ├── components/           # Chat window, assessment cards, lead modal
│   │   ├── hooks/                # useChat, useAssessment, useSession
│   │   ├── styles/               # Tailwind CSS with unslop tokens
│   │   └── App.jsx               # Standalone chat shell
│   ├── package.json
│   └── vite.config.js
├── knowledge/
│   ├── raw/                      # Scraped markdown/text from smartcookie.in & cjnnow.com
│   └── processed/                # Chunked, verified knowledge files with source URLs
├── question_bank/                # Structured assessment and quiz YAML/JSON files
├── tests/
│   ├── test_api.py               # Endpoint tests
│   ├── test_scoring.py           # Deterministic math tests
│   ├── test_rag_retrieval.py     # Similarity threshold tests
│   └── test_safety_guardrails.py # Off-topic and anti-promise tests
├── docs/
│   ├── diagrams/                 # Archify-generated interactive HTML diagrams
│   ├── knowledge-sources.md      # URL inventory and verification status
│   ├── test-reports/             # Test execution receipts
│   └── PROJECT_PROGRESS_REPORT.md# Executive manager report
├── AGENTS.md
├── PROJECT_MASTER_SPEC.md
├── ARCHITECTURE.md
├── ROADMAP.md
├── ENGINEERING_STANDARDS.md
├── AI_AGENT_PROTOCOL.md
├── STATUS.md
├── DECISIONS.md
├── .env.example
└── .gitignore
```

---

## 6. Architecture Diagrams
Interactive HTML diagrams generated with Archify:
- **System Architecture Diagram**: [docs/diagrams/system-architecture.html](file:///c:/Users/purva/OneDrive/Desktop/PROJECTS/AI%20CHATBOT/Marketing-AI-chatbot/docs/diagrams/system-architecture.html)
- **Request Flow Sequence Diagram**: [docs/diagrams/chat-flow.html](file:///c:/Users/purva/OneDrive/Desktop/PROJECTS/AI%20CHATBOT/Marketing-AI-chatbot/docs/diagrams/chat-flow.html)
- **Database ERD**: [docs/diagrams/database-erd.html](file:///c:/Users/purva/OneDrive/Desktop/PROJECTS/AI%20CHATBOT/Marketing-AI-chatbot/docs/diagrams/database-erd.html)
*(Diagram files are created and maintained during respective implementation phases).*
