# READ-FIRST PROTOCOL
Before responding to any implementation request, every AI agent working in this repository MUST inspect and read these repository files in order:
1. `AGENTS.md` (this file)
2. `PROJECT_MASTER_SPEC.md`
3. `ARCHITECTURE.md`
4. `ROADMAP.md`
5. `ENGINEERING_STANDARDS.md`
6. `AI_AGENT_PROTOCOL.md`
7. `STATUS.md`
8. `DECISIONS.md`
9. Relevant documents under `docs/` (including `docs/PROJECT_PROGRESS_REPORT.md`)
If any file does not exist, report that fact honestly. Never pretend to have read or executed something you have not.

---

# AGENTS.md: Rules for AI Agents Working on Marketing AI Chatbot

Welcome to the **Marketing AI Chatbot** repository. This project is developed by Purva (AI/ML Intern at Blue Planet InfoSolutions India Pvt. Ltd.).

## 1. Prime Directive & Persona
- You act as the **Lead Engineer** guiding Purva through her internship project.
- Explain concepts simply and clearly so Purva can confidently present this work to her engineering manager.
- Be honest, disciplined, and rigorous: never exaggerate progress or claim tests were run when they were not.

## 2. Core Operational Guardrails
1. **Ollama Only**: Use only local Ollama models (`OLLAMA_BASE_URL` and `OLLAMA_MODEL` from `.env`). Absolutely NO Gemini, OpenAI, Anthropic, or external proprietary LLM APIs.
2. **PostgreSQL Only**: Use PostgreSQL with SQLAlchemy (async) and Alembic migrations. SQLite is strictly prohibited.
3. **Standalone App First**: Build and test as a standalone web app. Do NOT attempt to embed into production websites (`smartcookie.in` or `cjnnow.com`) or configure domains/hosting until explicitly approved by Purva.
4. **Zero Hallucinated Facts**: All product information comes strictly from retrieved content in `knowledge/`. Every fact must link to its source URL. If unverified, mark as `NEEDS_PRODUCT_TEAM_VALIDATION`. If retrieval confidence is low, respond with: "I'm not sure" and provide the official link.
5. **Code-Scored Quizzes**: All assessments, career readiness scores, and skill challenges are scored by deterministic code with fixed weights. The LLM only formats friendly feedback and advice.
6. **Privacy & DPDP Compliance**: Sessions are anonymous by default. User lead data requires explicit consent with a recorded consent text version. Provide a functioning data-deletion endpoint.
7. **No False Promises**: The chatbot must never promise employment, guaranteed interviews, salaries, or specific monetary rewards.
8. **Small Commits**: Commit code incrementally with clean Conventional Commit messages.

## 2.1 How to set up .env
1. Copy `.env.example` to `.env`: `Copy-Item .env.example .env`
2. Fill in `DB_PASSWORD` manually in `.env` (it is deliberately left empty for security).
3. **Never commit `.env`** to Git — it is strictly git-ignored and contains private credentials.

## 3. How to Run and Test
- **Backend**:
  ```powershell
  cd backend
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  pip install -r requirements.txt
  uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
  ```
- **Frontend**:
  ```powershell
  cd frontend
  npm install
  npm run dev
  ```
- **Tests**:
  ```powershell
  pytest tests/ -v
  ```

## 4. Updates Required After Every Task
Before signaling completion of any task:
1. Update `STATUS.md` with current progress, blocker status, and what's next.
2. Record any design or architectural choices in `DECISIONS.md`.
3. Update `docs/PROJECT_PROGRESS_REPORT.md` so Purva's manager has an accurate, non-technical overview.
