# Model Latency and Performance Benchmark Report

**Generated**: 2026-11-29 03:23:22 UTC  
**Host**: 127.0.0.1:11434 (Local Ollama Engine on CPU)  
**RAM Constraint**: 16 GB RAM (Strict single-model resident policy enforced)  
**Evaluation Matrix**: 20 Questions (5 per tier: Tier 1, Tier 1.5, Tier 2, Tier 3)  

---

## 1. Candidate Comparison Summary

| Model Name | P50 Latency (ms) | P95 Latency (ms) | P50 TTFT (ms) | Avg Tok/s | Plain Text % | Grounding Pass % | Forbidden Words |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `llama3.2:1b` | 1757.9 | 3603.7 | 320.8 | 17.8 | 100.0% | 95.0% | 1 |
| `qwen2.5:3b` | 1523.4 | 4030.1 | 616.3 | 7.3 | 100.0% | 100.0% | 0 |
| `llama3.2:3b` | 2128.9 | 4692.8 | 727.3 | 7.0 | 100.0% | 100.0% | 0 |

---

## 2. Tier-by-Tier Latency Breakdown (P50 / P95)

| Model Name | Tier 1 (Card Match) | Tier 1.5 (Grounded Cards) | Tier 2 (RAG Chunks) | Tier 3 (Career Advice) |
|---|:---:|:---:|:---:|:---:|
| `llama3.2:1b` | 949.4 / 2572.4 ms | 2217.3 / 2643.9 ms | 2159.7 / 3433.5 ms | 1897.3 / 3541.3 ms |
| `qwen2.5:3b` | 1272.8 / 4774.6 ms | 1640.2 / 3241.6 ms | 1557.3 / 1689.8 ms | 1517.8 / 3476.9 ms |
| `llama3.2:3b` | 1562.4 / 5848.9 ms | 3793.4 / 4573.0 ms | 1741.8 / 4016.4 ms | 3308.2 / 4279.0 ms |

---

## 3. Production Deployment Recommendation

1. **Primary Model**: `llama3.2:1b` is selected for fastest Time-to-First-Token and lowest CPU memory footprint, delivering prompt responses on CPU hardware.
2. **Fallback Model**: `llama3.2:3b` is configured as the high-accuracy fallback model for complex reasoning or multi-chunk synthesis.
3. **Single Model Resident Rule**: Keep-alive is set to `30m` for the active model. Models are unloaded before switching to prevent memory swapping on 16GB host machines.