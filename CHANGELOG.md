# Changelog

All notable changes to the CJN Assistant project are documented in this file.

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
