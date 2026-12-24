# CJN AI Marketing Chatbot — DevOps Handover Guide

- **Repository**: `https://github.com/PurvaBhadange/Marketing-AI-chatbot`
- **Branch**: `codex/cjn-evidence-review`
- **Updated**: 2026-12-23

---

## 1. Technology Stack & Exact Versions
- **Backend**: Python `3.14` (Docker `python:3.12-slim`), FastAPI `0.168.1`, Uvicorn `0.58.0`, Pydantic `2.14.4`, Pydantic-Settings `2.16.4`, SQLAlchemy `2.1.10` (async), Alembic `1.20.1`, `asyncpg` `0.32.0`, `psycopg[binary]` `3.3.10`, `httpx` `0.29.0`, `pyyaml` `6.0.5`, `pillow` `13.0.0`, `pypdf` `7.4.0`.
- **AI / RAG**: `chromadb` `1.5.9`, `sentence-transformers` `5.7.0` (`sentence-transformers/all-MiniLM-L6-v2`), custom BM25 (`backend/app/rag/bm25.py`), `numpy` `2.5.5`, Ollama (`llama3.2:1b` primary, `llama3.2:3b` fallback).
- **Frontend**: Node.js `v24.14.0` (Docker `node:22-bookworm-slim`), React `^19.0.0`, React DOM `^19.0.0`, Vite `^6.1.0`, Tailwind CSS `^3.4.17`, `lucide-react` `^0.475.0`.
- **Database**: PostgreSQL `16` (`postgres:16-alpine` in Docker).

## 2. Required Dependencies
- **Backend**: `pip install -r requirements.txt` (Docker installs CPU PyTorch `--index-url https://download.pytorch.org/whl/cpu torch` first).
- **Frontend**: `cd frontend && npm ci` (or `npm install`).

## 3. Startup & Build Commands
### Native Local Execution
```powershell
# Apply database migrations
python -m alembic -c backend/alembic.ini upgrade head

# Start Backend (single worker required for in-memory session/rate-limit state)
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8001

# Start Frontend (proxies /api, /r, /static to CJN_API_ORIGIN)
$env:CJN_API_ORIGIN = "http://127.0.0.1:8001"
cd frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

### Production Frontend Build
```powershell
cd frontend
npm run build
```

### Docker Compose (`compose.yaml`)
```powershell
docker compose up --build -d
```

## 4. Required Ports
| Service | Port | Notes |
| --- | --- | --- |
| Frontend (Vite / Static) | `5173` | Public web / widget UI |
| Backend (FastAPI / Swagger) | `8001` (or `8000`) | REST + SSE API (`/docs` for Swagger) |
| PostgreSQL | `5432` | Internal DB |
| Ollama | `11434` | Internal LLM inference |

## 5. Environment Variables (Names Only — No Secrets)
- **Core & CORS**: `APP_SECRET_KEY`, `APP_ENV`, `APP_HOST`, `APP_PORT`, `CORS_ORIGINS`
- **Database**: `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`
- **Ollama**: `OLLAMA_BASE_URL` (`http://127.0.0.1:11434` native / `http://ollama:11434` Docker), `OLLAMA_MODEL` (`llama3.2:1b`), `OLLAMA_FALLBACK_MODEL` (`llama3.2:3b`), `OLLAMA_TIMEOUT_SECONDS`, `OLLAMA_NUM_THREAD`
- **RAG**: `EMBEDDING_MODEL`, `CHROMA_PERSIST_DIRECTORY`, `RETRIEVAL_TOP_K`
- **CJN Leads API (DEV/TEST allowlisted)**: `CJN_LEADS_ENV` (`DEV` or `TEST` only), `CJN_LEADS_API_URL` (optional, must match allowlist)
- **Security & Admin**: `RATE_LIMIT_PER_MINUTE`, `MAX_INPUT_CHAR_LENGTH`, `ADMIN_USER`, `ADMIN_PASSWORD`, `CONSENT_VERSION`, `DATA_RETENTION_DAYS`
- **CJN URLs**: `CJN_URL`, `CJN_SIGNUP_URL`, `CJN_APP_URL`, `CJN_COLLEGE_URL`, `CJN_EMPLOYER_URL`, `CJNNOW_URL`

## 6. Database Configuration
- PostgreSQL 16 only (no SQLite). Database URL is constructed via `sqlalchemy.engine.URL.create` (`postgresql+asyncpg` runtime, `postgresql+psycopg` Alembic).
- Run `python -m alembic -c backend/alembic.ini upgrade head` on fresh deployments.
- 10 tables: `sessions`, `messages`, `events`, `feedback`, `leads`, `assessment_results`, `challenge_results`, `gamification`, `redirect_clicks`, `share_cards`.

## 7. Ollama Model & Server Requirements
- Local Ollama server on `:11434` with `llama3.2:1b` pulled (`ollama pull llama3.2:1b`).
- `OllamaClient` uses `httpx.AsyncClient(..., trust_env=False)` so local proxy env vars do not intercept `127.0.0.1:11434`.
- **Compute**: Minimum **4 vCPU / 8 GB RAM / 20 GB SSD** (CPU-only); Recommended **8 vCPU / 16 GB RAM / 40 GB SSD** (or NVIDIA T4/L4 GPU for 3B+ models).

## 8. ChromaDB Storage & Initialization
- Persistent ChromaDB at `knowledge/chroma_db` (`cjn_knowledge` collection, **527 vectors**) + BM25 docs (`knowledge/cjn/chunks.json`, **401 docs**).
- Rebuild command after any knowledge base edit:
  ```powershell
  python -m backend.app.rag.ingest_cjn --rebuild
  python -m backend.app.rag.verify_flagship
  ```

## 9. Next.js Website Integration Instructions
1. **Iframe Widget (Recommended)**: Host the built Vite app (`?widget=1` renders the standalone widget without the preview landing page) on a subdomain (e.g., `chat.cjnnow.com/?widget=1`) and embed via a floating `<iframe>` component in Next.js `app/layout.tsx`.
2. **Same-Origin Rewrites (Alternative)**: Proxy `/api/:path*`, `/r/:path*`, and `/static/:path*` in `next.config.js` to the FastAPI backend, or add the Next.js origin to `CORS_ORIGINS`.

## 10. Reverse Proxy & Streaming Configuration (SSE)
For `POST /api/chat/stream` (`text/event-stream`) behind Nginx/Caddy:
```nginx
location /api/ {
    proxy_pass http://127.0.0.1:8001;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_buffering off;
    proxy_cache off;
    proxy_read_timeout 120s;
}
```
Run `uvicorn` with **1 worker** (`--workers 1`) because `IntentRouter` session memory, anti-repetition state, and rate limiting are in-process.

## 11. External API Connectivity Requirements
- **Official CJN Leads API** (`POST /api/lead` → server-side `httpx.AsyncClient.post`):
  - **DEV (default)**: `https://devnextjs.cjnnow.com/api/leads`
  - **TEST**: `https://testnextjs.cjnnow.com/api/leads`
  - Strict allowlist in `backend/app/marketing/cjn_leads.py` blocks production URLs and redirects.
  - Sends `name`, `email`, `leadType` (`employer`, `college`, `sponsor`, `intern`, `general`), `source: "chatbot"`, and optional `organization`, `role`, `phone`, `message`, `landingPage`. Never sends `utm`, `hp`, or `elapsedMs`.
  - Requires outbound HTTPS (`443`) from the FastAPI host to `devnextjs.cjnnow.com` / `testnextjs.cjnnow.com`.

## 12. Known Issues & Pending Verification
- **Sandbox Network Policy**: Inside Antigravity's Windows sandbox, outbound HTTPS to `devnextjs.cjnnow.com` returns `403` (`not allowed by policy`). End-to-end live lead delivery to `DEV`/`TEST` must be verified with `uvicorn` running directly on the target host/Windows PowerShell outside the sandbox.
- **Unpopulated URLs**: `CJN_APP_URL`, `CJN_COLLEGE_URL`, and `CJN_EMPLOYER_URL` are currently blank in `.env` and should be set before production go-live.
- **Legacy Regression Tests**: 3 pre-existing tests in `pytest` (`test_d8`, `test_d10` in `test_defects_regression.py` and `test_smart_cookie_absent` on untracked `docs/CODEBASE_GUIDE.md`) reflect prior UI refactors on `codex/cjn-evidence-review`.
