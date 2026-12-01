# Changelog

All notable changes to the CJN Assistant project are documented in this file.

## [2.1.0] - 2026-12-01

### Added
- **47 Flagship Verified Answers (`knowledge/cjn/flagship_answers.yaml` & `backend/app/rag/verify_flagship.py`)**: Hand-authored 4-part structured answers (hook, bullets, audience impact, unique closing) across identity, candidates, colleges, employers, comparisons, recommendations, and policy, verified 47/47 against `cjn_master_knowledge.md` (Section 14 excluded).
- **Compound Query Combiner & Runtime Sentence Support Check (`backend/app/rag/answer_engine.py`)**: Multi-topic combiner for two-part questions (`AI Interview + price`, dual shows), `filter_supported_sentences` runtime grounding check with `support_score` logging, feature-anchor tie-breaking, and topic-relevance gap guard.
- **Anti-Repetition & Contextual Chips**: Session deduplication for follow-up chips (last 6 user questions and last 2 replies), unique rotating closing lines and CTA labels across turns, and `answer_id` tracking on `/api/chat`, `/api/chat/stream`, and `/api/feedback`.
- **Defect Regression Suite & Blind v2 Eval (`tests/test_defects_regression.py`, `tests/cjn_blind_v2.json`, `tests/run_answer_quality_eval.py`)**: Automated checks for `D1`–`D10`, 40-question blind persuasion evaluation, and 20-question 3x reliability benchmark (`docs/test-reports/answer_quality_report.md`, `docs/test-reports/answer_review_sheet.md`).

### Changed
- **Structured UI Renderer & Tour Entry (`frontend/src/`)**: Upgraded `MessageBubble.jsx` with a structured plain-text renderer (strong hook, bold labels, clean bullets) and unslop styling; added the 5th `"Give me a 30-second tour"` opening action and progressive reveal in `App.jsx` and `OpeningButtons.jsx`; replaced footer text in `ChatInput.jsx`.
- **Wording Verifier (`backend/app/rag/grounding_verifier.py`)**: Preserved plain `- ` bullets while blocking filler openers, `Q:`/`A:`/`Next step:`, `"captured"`, and invented `"watch"` actions (`D2`, `D4`, `D7`, `D9`).

## [2.0.0] - 2026-12-01

### Changed
- **CJN-Only Scope**: Focused the assistant exclusively on Continuous Job Network (CJN). Archived all Smart Cookie and legacy CJN knowledge/cards/tests into `archive/`.
- **Master Knowledge Ingestion (`ingest_cjn.py`)**: Rebuilt `cjn_knowledge` Chroma collection and BM25 index from `knowledge/cjn/cjn_master_knowledge.md` (Sections 1-13, excluding Section 14).
- **Hybrid RRF Retriever & Golden Answers**: Added Reciprocal Rank Fusion over dense question/chunk vectors and BM25 with synonym expansion (`knowledge/cjn/synonyms.yaml`) and audience boosting.
- **Static Brief & Marketing Voice**: Generated deterministic `knowledge/cjn/brief.md` and synced Section 10.1 marketing value propositions into `marketing/value_props.yaml`.
- **Section 12 Wording Verifier**: Enforced strict wording rules, competitor brand rules, zero raw markdown, and snapshot price qualification.
- **CJN-Only UI & Funnels**: Updated header, 4 audience opening buttons, 3-step Personal Guide, College/Employer paths, Lead Modal (`Talk to the CJN team`), Share Card, and Candidate/College/Employer funnel reports.

## [1.0.0] - 2026-11-29
- Initial multi-product release (superseded by 2.0.0 CJN-only rebuild).
