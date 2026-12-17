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
- **BM25 Search**: Builds the lexical index once per process from `knowledge/cjn/chunks.json`, excluding question-only duplicates. Dense duplicates contribute a single rank per canonical record.
- **Reciprocal Rank Fusion (RRF)**: Merges dense and BM25 rankings (`k = 60`), applies a `1.25x` audience boost (`candidate`, `college`, `employer`) without filtering out general chunks, and returns the top 5 results.

## 3. Flagship-First Answers & Grounded LLM Synthesis (`backend/app/rag/answer_engine.py`)
- **Flagship Knowledge Base**: `knowledge/cjn/flagship_answers.yaml` contains 47 hand-authored, verified flagship entries covering identity, candidates, colleges, employers, comparisons, recommendations, and policy (`verify_flagship.py` audit). Every entry uses a uniform plain-text 4-part layout: hook (`<= 20 words`), `Label:` subheadings, `- ` bullets, and a unique closing line.
- **Compound Query Combiner**: Multi-topic questions (e.g., two CJN shows or AI Interview + price) split cleanly and merge top matched flagship answers without leaking unrelated topics or emitting `Q:`, `A:`, `Next step:`, or `"captured"`.
- **Context Pack & Runtime Support Check**: For non-flagship queries, static cached system prompt + top retrieved substantive chunks (~300 tokens, skipping `qa_question` stubs) + Section 10.1 audience value propositions + conversation window (~120 tokens) feed local Ollama (`keep_alive: "10m"`, up to 24 s per attempt). `filter_supported_sentences` validates sentence-level support against retrieved context and logs `support_score` alongside `RETRIEVED_SOURCE_IDS`.
- **Anti-Repetition & Contextual Chips**: Session state deduplicates follow-up chips against the last 6 user queries and last 2 replies' chips, and rotates closing sentences and CTA labels across consecutive turns.
- **Honest Gaps**: When retrieval confidence or non-generic topic overlap is below threshold, the assistant states what CJN is briefly, notes the specific detail is not confirmed, and offers Ask the team.

## 4. Wording Filter & Grounding Verifier (`backend/app/rag/grounding_verifier.py`)
- Preserves `- ` plain-text bullets while normalizing `* ` bullets and stripping `**`, `##`, backticks, `Q:`, `A:`, `Next step:`, `"captured"`, filler openers, and `CGN`/`tech placement quiz` defects.
- Rejects identity violations (job portal/course provider/quiz platform), promise words (`fastest`, `best`, `guaranteed`, `instantly`, `proven`), unprompted competitor brand names, superseded legacy show names, invented watch actions (`watch your project showcase`, `watch the ai interview`), phone numbers/emails, and ungrounded numbers or unauthorized URLs.
- Regenerates once on failure before falling back to structured retrieved facts + Section 10.1 value proposition.

## 5. Structured UI & Conversion Paths (`frontend/src/`)
- **Structured Renderer (`MessageBubble.jsx`)**: Renders the plain-text hook line, crisp bold `: ` labels, `- ` bullet points, unique closing line, and single clean accent CTA button (`bg-blue-600`).
- **Quick Entry & Smooth Reveal (`App.jsx`, `OpeningButtons.jsx`)**: Five opening actions (including a 30-second tour), structured bulleted path intros, progressive word-by-word reveal, updated footer attribution, and `answer_id` feedback logging.
- **Paths & Privacy**: Candidate (`Join as a candidate` / `Watch live`), College (`Ask the CJN team`), and Employer (`Ask the CJN team`). Lead/contact data never goes to any LLM; `DELETE /api/data` requires a per-session deletion token; `/admin` is protected by HTTP Basic Auth.


## Session lifecycle and evidence review

Both chat transports use the same answer, composition and database transaction. The event stream emits metadata, word chunks and a final answer after commit. Time to first token therefore includes inference. A directly created chat returns its deletion token on the first reply. POST /api/session always returns a new token. The database stores a SHA-256 digest. DELETE /api/data accepts session_id and deletion_token in JSON. Email-only erasure has been removed.

The API retains recent context for up to 2,048 active sessions per worker, evicting hour-old sessions on later chat activity. PostgreSQL records persist separately. A restart clears conversation context. Use a single worker or session affinity until shared state is implemented. The 1B synthesis path sends a compact JSON question and three retrieved evidence lines. Larger models receive the fuller context pack. Generated replies and extractive fallbacks go through the sentence support filter.

POST /api/copy-review accepts a JSON object with a text field. It encodes lines in a batch, computes cosine similarity against normalized MiniLM embeddings of confirmed source passages and applies the grounding verifier. The 0.46 cutoff is a retrieval heuristic. Only an identical passage can receive the exact label. Other statuses are review, missing and risk. The response includes evidence text, section and ID where available. Restart workers after rebuilding knowledge to refresh in-memory indexes. No draft table is needed.
