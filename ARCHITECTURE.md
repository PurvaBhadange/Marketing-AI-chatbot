# Architecture: CJN Assistant (Continuous Job Network)

## 1. Single Source of Truth & Ingestion (`backend/app/rag/ingest_cjn.py`)
- **Master Knowledge**: `knowledge/cjn/cjn_master_knowledge.md` is the sole knowledge source. Section 14 (Internal Notes) is strictly excluded from ingestion and tracked in `docs/content-validation.md`.
- **Granular Chunking**: Sections 1 to 10 (plus 12 and 13) are chunked at bullet/sentence granularity (<= 80 words per chunk, validated <= 120 words) with prepended section/show context headers. Tables (including 6.15, 7, 9.1, 10) are chunked one row per chunk. Sections tagged `[Summary]` (`1.1`, `4.7`, `6.15`, `9.1`, `10.1`) carry `source_type="summary"`.
- **Section 11 Q&A Pairs**: Parsed into `knowledge/cjn/qa_records.json` and indexed as two dense vectors per pair (`qa_question` and `qa_full`).
- **Synonyms & Normalization**: `knowledge/cjn/synonyms.yaml` normalizes `CGN -> CJN`, `PPU/PPO -> TPO`, `cgnow -> cjnnow`, and expands domain terms for BM25.
- **Static Brief**: `python -m backend.app.rag.build_brief` deterministically builds `knowledge/cjn/brief.md` (<= 450 tokens) from Sections 1, 2, 4, and 6.15.
- **Golden Answers**: `knowledge/cjn/golden_answers.json` stores exact identity and policy Q&A pairs from Sections 11.1, 11.2, and 11.6.

## 2. Hybrid Retrieval (`backend/app/rag/retriever.py`)
- **Dense Search**: Queries Chroma collection `cjn_knowledge` (`sentence-transformers/all-MiniLM-L6-v2`, cosine metric) stored relative to `REPO_ROOT` at `knowledge/chroma_db`.
- **BM25 Search**: Queries `knowledge/cjn/bm25_index.pkl` with synonym expansion.
- **Reciprocal Rank Fusion (RRF)**: Merges dense and BM25 rankings (`k = 60`), applies a `1.25x` audience boost (`candidate`, `college`, `employer`) without filtering out general chunks, and returns the top 5 results.

## 3. Golden Answers & Grounded LLM Synthesis (`backend/app/rag/answer_engine.py`)
- **Golden Shortcut**: Exact/semantic matches (>= 0.87 cosine) to `golden_answers.json` stream the exact document `A:` text directly without LLM paraphrasing.
- **Summary Shortcuts**: Tour/explain queries route to Section `1.1`; journey queries route to Section `4.7`.
- **Context Pack**: Static cached system prompt (persona + Section 12 wording rules + `brief.md`), followed by top 3-4 retrieved chunks (~300 tokens), matching audience value propositions from `marketing/value_props.yaml` (Section `10.1`), user profile + last 2 turns (~120 tokens), and the user question.
- **Local Ollama Streaming**: Uses local Ollama (`keep_alive: "10m"`, startup warm-up, 12 s timeout with fallback to best retrieved QA/chunk text, 10-minute query cache).
- **Honest Gaps**: When retrieval confidence is below threshold, the assistant states what CJN is briefly, notes the specific point is unconfirmed, and offers Ask the team.

## 4. Wording Filter & Grounding Verifier (`backend/app/rag/grounding_verifier.py`)
- Rejects raw markdown (`**`, `##`, `` ` ``), `CGN` typos, `tech placement quiz`, defining CJN as a job portal/course provider/quiz platform, promise words (`fastest`, `best`, `guaranteed`, `instantly`, `proven`), unprompted competitor brand names, superseded legacy show names, phone numbers/emails, and ungrounded numbers or unauthorized URLs.
- Regenerates once on failure before falling back to the best verified chunk/QA text.

## 5. Conversion Paths & DPDP Privacy
- **Paths**: Candidate (`Join as a candidate` / `Watch live`), College (`Ask the team` college enquiry), and Employer (`Ask the team` employer enquiry).
- **Privacy**: Lead and contact data are never sent to any LLM; `DELETE /api/data` supports DPDP erasure; `/admin` is protected by HTTP Basic Auth.
