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
