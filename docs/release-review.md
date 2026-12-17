# CJN Assistant release review

Base revision b0281c9. This change keeps the existing FastAPI, React, PostgreSQL, Chroma, MiniLM and Ollama architecture. The active product is CJN. Archived products and legacy materials remain outside retrieval.

## Audit and priorities

1. Restore service startup and writes. The Chroma client factory annotation failed during import. A database built from the original migrations lacked seven tracking flags and the lead category. The browser used a stream that skipped inserts.
2. Protect customer data. Deleting by email required no ownership proof, and deleting a session first detached leads. Clicks and generated cards did not cascade. Redirect validation parsed the authority incorrectly. Generated referral codes exposed names and scores and collided for repeated inputs.
3. Improve answer quality. The reply cache ran before safety checks and history updates. A query could become its own context. Duplicate dense Q&A variants could win multiple fusion votes. User text was part of the evidence used by the verifier. The fallback imposed a minimum support score.
4. Add campaign review. Existing tools assess candidate readiness and generate cards. The new checker helps a marketer compare draft claims to confirmed CJN passages before posting.
5. Test realistic user paths. The old browser code could generate fictitious sessions, silently drop failed feedback, send the same question twice after errors and replace a zero score with 85.

## Implementation map

| Area | Main files and changes |
| --- | --- |
| Storage | backend/alembic/versions/f18bc039a201_align_tracking.py, models/models.py, api/endpoints.py and schemas/chat.py align the schema, commit both chat paths and authorize session erasure. |
| Retrieval and AI | rag/answer_engine.py, retriever.py, store.py, ingest_cjn.py, grounding_verifier.py, core/intent_router.py, guardrails.py and llm/ollama.py handle context, source filtering, retrieval, inference budgets and model health. |
| Copy review | rag/claims.py and frontend/src/components/CopyReview.jsx compare up to eight claims against confirmed passages in one batch. Campaign text stays out of the session database and the generative model. |
| Conversion and UI | api/redirects.py, marketing/share_card.py, frontend/src/App.jsx and the header, message, input, lead, quiz and card components cover active session controls, errors, consent, scoring, generation and feedback. |
| Verification | requirements.txt, frontend/package*.json, playwright.config.js, frontend/tests/chat.spec.js, tests/test_copy_and_privacy.py and the step 2 and 3 integration tests provide repeatable checks. |

## Verification

- Fresh PostgreSQL migrations completed. Alembic found no model drift. The first database run had 63 passes and seven failures. Fixes included a forward migration, creating real parent sessions in API tests and retaining topic context from preceding assistant answers.
- Rebuilt 527 Chroma vectors from the supplied corpus. All 47 flagship entries passed the repository verifier.
- Live smoke testing completed 30 JSON questions and ten additional SSE probes. Median JSON latency was 126 ms and median time to first streamed word was 149 ms on this run. These are smoke timings for common prompts. They do not measure generative throughput, concurrent load or factual accuracy.
- Three Chromium tests passed at 375, 390 and 1280 pixels against the live API. The suite exercises review, streaming, quiz, zero-score preservation, card retrieval, consented lead creation, deletion and a subsequent 404 for the removed file. Vite built the production bundle.
- An additional broadcast scanning query originally retrieved a generic TV description. After contextual expansion it selected the QR answer. A direct Ollama 1B check returned the correct expansion of CJN. CPU generation timed out on longer requests during testing. The answer engine returned filtered retrieval results in those cases.
- With OLLAMA_NUM_THREAD=2 on the two-CPU host, the live trainer-session query reached tier_2_rag_llm. The filter rejected the first draft at 0.50 and accepted the retry at 0.80. These are support scores, not calibrated probabilities.

## Before public rollout

- Use TLS, a restricted admin endpoint, trusted proxy headers, ingress request-size and rate limits, private database credentials, and a dedicated persistent card directory. Card images are accessible by URL. Review any historical images before deployment.
- Provide authenticated account recovery and data retention jobs. The current deletion capability is session-specific. Database transactions and filesystem removal are separate operations. Backups, proxy logs, prior sessions, shared image copies and old tokens require operational policies. Do not log request bodies or deletion tokens.
- The active chat ID still identifies a conversation for writes. Keep URLs and logs private. Add authenticated session binding before supporting sensitive multi-user deployments. Local state and throttling are per process. Test concurrent turns, resource limits and failover under deployment load.
- Tune OLLAMA_NUM_THREAD to the CPU quota. Cap concurrent requests on smaller hosts. Measure model latency and verify fallback availability with both models installed. Only the 1B model was exercised here.
- Validate the copy-review threshold against labeled marketing material. Similarity cannot establish truth, pricing freshness, legal compliance or entailment. Require a human decision. The checks reduce prompt-injection risk without eliminating it.
- No public deployment, security certification, exhaustive browser matrix or full blind quality benchmark was performed.
