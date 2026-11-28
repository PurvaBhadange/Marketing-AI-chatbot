# ENGINEERING_STANDARDS.md: Technical & Code Quality Standards

This document establishes the engineering rules, formatting conventions, and testing standards for all code committed to the **Marketing AI Chatbot** repository.

---

## 1. Python Backend Standards
- **Version**: Python 3.14 / 3.11+
- **Type Annotations**: Mandatory type hints on all function signatures, parameters, and return types.
  ```python
  # Good
  def calculate_readiness_score(answers: dict[str, int]) -> tuple[float, dict[str, float]]:
      ...
  ```
- **Data Validation**: Use **Pydantic v2** (`BaseModel`) for all API request payloads, configuration, and internal data transfers.
- **Formatting & Linting**:
  - Formatter: `black` (line-length = 88).
  - Linter: `ruff` for fast PEP 8, import sorting (`isort`), and bug checking.
- **Asynchronous I/O**: Use `async`/`await` for all database interactions (SQLAlchemy AsyncSession) and HTTP requests (httpx).

---

## 2. Error Handling & Structured Logging
- **No Bare Excepts**: Never use `except:` or `except Exception: pass`. Always catch specific exceptions and handle them predictably.
- **Structured Logging**: Use Python's `logging` module configured with timestamps, log levels, and module names.
  ```python
  import logging
  logger = logging.getLogger(__name__)
  logger.info("Processing assessment for session_id=%s", session_id)
  ```
- **API Error Responses**: Standardize error payloads using FastAPI `HTTPException` with a consistent JSON schema:
  ```json
  {
    "detail": "Description of the error",
    "error_code": "INVALID_CONSENT",
    "timestamp": "2026-11-28T15:00:00Z"
  }
  ```

---

## 3. Database & Migration Standards
- **PostgreSQL Only**: No SQLite or file-based DBs allowed in any environment.
- **Migrations via Alembic**: Every schema change must have an accompanying Alembic migration file. Never execute direct raw DDL in production.
- **Naming Conventions**:
  - Tables: snake_case plural (`sessions`, `assessment_attempts`, `leads`).
  - Columns: snake_case singular (`created_at`, `session_id`).
  - Foreign Keys: `<singular_table>_id` with foreign key constraints.

---

## 4. Frontend Standards (React + Tailwind)
- **Component Modularity**: Keep components focused on a single responsibility (`ChatMessage.jsx`, `AssessmentCard.jsx`, `LeadModal.jsx`).
- **Unslop Craft Adherence**:
  - 4px grid for spacing and padding.
  - Quiet, neutral background ramp (graphite/ink neutrals).
  - One deliberate accent color for primary actions.
  - Lucide icons with consistent stroke and size (16px / 18px).
  - Sentence case for all buttons and labels (e.g., "Start assessment", not "START ASSESSMENT 🚀").
- **Embed Readiness**: The chat component must receive configuration via props and operate cleanly inside a container, iframe, or standalone shell.

---

## 5. Security & Privacy Standards
- **Zero Secrets in Code**: API URLs, credentials, and keys must only reside in `.env`.
- **Git Hygiene**: `.env` is strictly git-ignored. `.env.example` provides placeholders only.
- **DPDP Act (India) Compliance**:
  - Anonymous by default: No PII collected until Mode 3.
  - Consent tracking: Save `consent_given=True`, `consent_timestamp`, and `consent_text_version`.
  - Right to Erasure: `/api/privacy/delete-data` permanently deletes lead records.

---

## 6. Git & Commit Guidelines
- Follow **Conventional Commits**:
  - `feat: add career readiness scoring engine`
  - `fix: correct cosine similarity threshold calculation`
  - `docs: update roadmap and manager progress report`
  - `test: add safety guardrail pytest cases`
  - `chore: scaffold phase 0 directories and configs`
- **Small Commits**: Make logical, incremental commits. Never bundle unrelated changes.
