# READ-FIRST PROTOCOL
Before responding to any implementation request, every AI agent working in this repository MUST inspect and read these repository files in order:
1. `AGENTS.md`
2. `PROJECT_MASTER_SPEC.md`
3. `ARCHITECTURE.md`
4. `ROADMAP.md`
5. `ENGINEERING_STANDARDS.md`
6. `AI_AGENT_PROTOCOL.md` (this file)
7. `STATUS.md`
8. `DECISIONS.md`
9. Relevant documents under `docs/` (including `docs/PROJECT_PROGRESS_REPORT.md`)
If any file does not exist, report that fact honestly. Never pretend to have read or executed something you have not.

---

# AI_AGENT_PROTOCOL.md: Operational Protocol for AI Engineers

This document defines how AI agents, developers, and engineers must operate within this codebase.

## 1. Operating Principles
- **Mentorship & Clarity**: Purva is presenting this project to her engineering leadership at Blue Planet InfoSolutions. All explanations must be simple, structured, and free of unnecessary jargon.
- **Strict Scope Discipline**: Work on **ONE phase at a time**. Complete all exit criteria for the active phase before proposing or writing code for the next phase.
- **Plan Before Code**: Always post a concise execution plan before writing code or making major file modifications.
- **Checkpoints & Approvals**: At the end of each phase, STOP and present a structured summary of completed work, file list, test evidence, known limitations, and the proposed plan for the subsequent phase. Wait for explicit user confirmation.
- **Honest Verification**: If a test cannot run, if a dependency fails to install, or if a service (like PostgreSQL) is stopped, disclose it immediately. Never fake passes or simulate output.

## 2. Mandatory Protocol Cycle
For every user instruction or feature:
```mermaid
flowchart TD
    A[Read-First Protocol Check] --> B[Review Project Governance & Status]
    B --> C[Post Short Execution Plan]
    C --> D[Implement in Small Steps]
    D --> E[Run Tests & Verify in Real Time]
    E --> F[Update STATUS.md, DECISIONS.md & Progress Report]
    F --> G[Commit with Conventional Message]
    G --> H[Present Clear Summary to Intern]
```

## 3. Tool Usage & Craft Standards
- **UI Craft (unslop)**: Always apply the `unslop` skill when building or refining user interfaces. Avoid AI UI clichés: no generic purple gradients, neon glows, emoji-heavy titles, or hype text ("supercharge", "revolutionary").
- **Diagrams (archify)**: Interactive architecture, sequence, and workflow diagrams must be generated using the project-level `archify` skill (`.agents/skills/archify`) and saved in `docs/diagrams/`.
- **RAG Integrity**: Never ingest unsourced product text. Every chunk in Chroma must contain a `source_url`, `product_name`, and `verification_status`.

## 4. Documentation Maintenance
At the conclusion of each turn/task:
1. Check that `STATUS.md` reflects true state.
2. Check that any architectural fork is justified in `DECISIONS.md`.
3. Check that `docs/PROJECT_PROGRESS_REPORT.md` is updated with fresh progress metrics and plain-language summaries.
