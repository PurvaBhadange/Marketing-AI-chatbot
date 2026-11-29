# Project Overview: Marketing AI Chatbot

## 1. Executive Summary
The Marketing AI Chatbot is an intelligent conversational platform developed for **Smart Cookie** (student-teacher recognition and reward points) and **Continuous Job Network (CJN)** (24x7 video job network, AI Resume Lab, and live placement preparation).

Rather than functioning as a passive question-and-answer widget, the system is architected as an honest conversational marketing engine. It delivers diagnostic utility through placement readiness assessments, skill challenges, and gamified engagement while driving measurable conversions to official company destinations.

The application operates locally without dependencies on paid external APIs, using local Ollama model instances (`llama3.2:1b` primary, `llama3.2:3b` fallback), sentence-transformer embeddings, persistent Chroma vector storage, and an asynchronous PostgreSQL database.

---

## 2. Architecture Overview

### 2.1 4-Tier Answer Engine (`AnswerEngineV2`)
The chatbot routes incoming user queries through a multi-tiered decision engine to balance speed, grounding accuracy, and conversational flexibility:
1. **Tier 1 (Instant Answer Cards)**: When query similarity reaches $\ge 0.85$ against curated YAML cards with $\ge 5$ phrasing variants, answers return instantly (<30 ms) with zero LLM inference latency.
2. **Tier 1.5 (Grounded Synthesis)**: For compound queries or moderate match scores ($0.65 - 0.84$), the local Ollama model synthesizes answers constrained strictly to verified knowledge context.
3. **Tier 2 (Vector RAG)**: Dense vector similarity ($\ge 0.42$ cosine threshold) augmented with BM25 keyword boosting retrieves the top 3 knowledge chunks (capped at 400 tokens) passed to Ollama for grounded summarization.
4. **Tier 3 (Career Advice)**: Generalized career and interview techniques (such as the STAR interview framework or ATS resume formatting) drawn from structured career tip repositories.
5. **Tier 4 (Honest Unknown & Ask the Team)**: When an inquiry falls outside verified knowledge, the bot provides a transparent disclaimer, avoids speculation, and surfaces an escalation pathway to human team members via "Ask the Team".

### 2.2 Grounding Guard (`GroundingVerifier`)
To eliminate hallucinations and maintain brand compliance, generated responses pass through an automated verification layer before delivery:
- **Plain-Text Formatting**: Rejects and strips all raw markdown syntax (`**`, `##`, ```` `, `<u>`) to ensure consistent visual presentation.
- **Word Budget Enforcement**: Enforces a strict 120-word maximum for concise readability.
- **Numerical Verification**: Validates numbers, metrics, and percentages against source context to prevent synthetic figures.
- **Authorized Domain Whitelist**: Permits only verified corporate domains (`smartcookie.in`, `cjnnow.com`, `smartrewardsinc.com`).
- **Forbidden Claim Scrubbing**: Strictly blocks promotional hype words ("fastest", "best", "guaranteed", "instantly", "proven").

---

## 3. Marketing Engine & Conversion Design

### 3.1 The Reply Contract
Every outgoing message adheres to the structured Reply Contract:
$$\text{Full Reply} = \text{Factual Answer} + \text{Contextual Bridge} + \text{Single Primary CTA Button}$$
- **Tracked Redirects**: CTA buttons route through internal redirect endpoints (`GET /r/{cta_id}`) capturing variant, stage, and UTM attributes before forwarding to official destinations.
- **Two-Declines Rule**: If a user indicates disinterest twice in a session ("no thanks", "stop", "later"), the engine automatically suppresses bridges and CTA prompts, reverting to pure assistance.

### 3.2 Value-First Customer Journeys
1. **Placement Track (CJN)**: 9-question placement readiness assessment scored algorithmically (0–100) across skills, projects, and interview preparation, providing specific diagnostic feedback.
2. **Recognition Track (Smart Cookie)**: Simulates student achievement evaluation, estimating reward points and soft rewards with clear validation disclaimers.
3. **Institutional Track**: 3-question diagnostic workflow for academic leadership (principals, HODs, trustees) outlining campus positive reinforcement deployment.
4. **Interactive Challenges**: Aptitude drills and behavioral interview practice utilizing the STAR method.
5. **Achievement Share Cards**: High-resolution 1200x630 branded graphics generated dynamically with Pillow, promoting referral loops without toxic percentiles or ranking.

### 3.3 Privacy & Data Governance (DPDP Compliance)
- **Zero Resume Text Storage**: Resume text evaluated by the quick check rubric is discarded from memory immediately after scoring; no candidate text is stored in databases or log files.
- **Model Data Isolation**: Candidate contact information and lead details are never passed into LLM prompts or third-party endpoints.
- **Right to Erasure**: Dedicated deletion endpoint (`DELETE /api/data`) removes user records across sessions, events, leads, and assessment results upon request.

---

## 4. Verification & Quality Metrics

| Metric | Target | Measured Result | Status |
|---|:---:|:---:|:---:|
| **Verified Answer Cards** | 100% | 75 of 75 verified against sources | **PASS** |
| **Live API Smoke Test (40 Questions)** | 100% | 40 / 40 passed (100.0%) | **PASS** |
| **Real-User Evaluation (120 Inquiries)** | $\ge 95\%$ | 120 / 120 passed (100.0%) | **PASS** |
| **Full Automated Test Suite** | 100% | 76 / 76 passed (5.31s execution) | **PASS** |
| **Tier 1 Card Latency** | $<200$ ms | 28.0 ms average | **PASS** |
| **Plain-Text Compliance** | 100% | 100.0% (Zero raw markdown symbols) | **PASS** |
| **Hype-Free Compliance** | 100% | 100.0% (Zero forbidden claims) | **PASS** |

---

## 5. Known Limitations & Operational Considerations

1. **Local Model Concurrency**: Local inference runs on developer-grade hardware. Under heavy concurrent load, request latency scales with queue depth; in production deployments, an inference gateway or dedicated GPU worker pool should be provisioned.
2. **Third-Party Partner Offerings**: Specific external discount coupons or employer partner rosters are subject to commercial changes; the chatbot instructs users to check live portals (`smartcookie.in` and `cjnnow.com`) for active listings.
3. **Multi-turn Session Memory**: Context tracking maintains the last 6 conversation turns in PostgreSQL. Persistent long-term memory across disjoint sessions requires an authenticated user profile.
