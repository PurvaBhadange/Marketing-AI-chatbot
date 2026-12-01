# Project Overview: CJN Assistant

## 1. Executive Summary
The CJN Assistant is a conversational platform for **Continuous Job Network (CJN)** (`https://cjnnow.com/`), India's 24x7 video job network. It helps candidates, colleges/TPOs, and employers understand CJN shows and workflows, while routing enquiries through DPDP-consented lead capture.

The system runs 100% locally with no external LLM APIs: FastAPI backend, React + Vite frontend, PostgreSQL database, Chroma DB (`cjn_knowledge`), BM25 hybrid retrieval, SentenceTransformers (`all-MiniLM-L6-v2`), and local Ollama (`llama3.2:1b`).

## 2. Core Pipeline
1. **Query Normalization & Audience Detection**: Normalizes domain terms (`CGN -> CJN`, `PPU -> TPO`) via `knowledge/cjn/synonyms.yaml` and detects `candidate`, `college`, or `employer` audience.
2. **Golden & Summary Routing**: Serves exact verified answers from `knowledge/cjn/golden_answers.json` and `[Summary]` sections (`1.1`, `4.7`) without paraphrasing.
3. **Hybrid RRF Retrieval**: Fuses dense Chroma vectors and BM25 scores (`top_k=5`) with audience boosting.
4. **Grounded Synthesis & Verifier**: Combines the static cached `brief.md` prefix, Section `10.1` audience value propositions, and retrieved chunks, then validates output against Section 12 wording rules.
5. **Tracked CTAs & Funnels**: Maps responses deterministically to `candidate_signup`, `watch_live`, `college_enquiry`, and `employer_enquiry` CTAs and tracks `candidate`, `college`, and `employer` funnels.
