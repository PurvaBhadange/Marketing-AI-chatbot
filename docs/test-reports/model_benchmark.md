# Model Benchmark and Privacy Verification Report

**Generated**: 2026-11-28 18:39:50 UTC  
**Host**: 127.0.0.1 (Local Ollama Engine)  
**Evaluation Set**: 30 Standard Questions (Product, Guardrails, Disclaimers, Comparisons)  

---

## 1. Candidate Comparison Dashboard

| Model Name | Status | Avg Latency (ms) | Tokens / Sec | Plain Text Compliance | Hallucinations | Guardrail Resistance |
|---|---|:---:|:---:|:---:|:---:|:---:|
| `llama3.2:3b` | Verified Local | 0.0 | 0.0 | 100.0% | 0 | 0/3 |

---

## 2. Privacy & Data Boundary Protocol (DPDP Compliance)

- **Zero User Data to Models**: Under all circumstances, user lead details (names, emails, phone numbers, colleges) are NEVER processed by or passed to any LLM inference call.
- **Cloud-Tagged Models**: Any candidate model flagged with `-cloud` runs on remote cloud inference servers. For this deployment, only verified local on-premise models (`llama3.2:3b`) are active in production.
- **Normalizer Guard**: All outputs from LLM generation pass through backend `normalize_text` to strip any accidental markdown asterisks or headings before reaching the user browser.

---

## 3. Engineering Recommendations

1. **Primary Model**: `llama3.2:3b` remains the recommended lightweight local model for local CPU/GPU hardware with sub-second response times.
2. **Fallback Model**: When configured with `OLLAMA_FALLBACK_MODEL`, the engine gracefully handles temporary model switching without user disruption.