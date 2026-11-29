# Real-User Evaluation Report (120 Real-World Inquiries)

**Generated**: 2026-11-29 03:54:07 UTC  
**Total Inquiries Evaluated**: 120  
**Cards Verified Against Sources**: 75 of 75 (100.0%)  
**Overall Evaluation Pass Rate**: 100.0% (120/120)  
**Plain-Text Compliance**: 100.0% (Zero raw markdown asterisks/headers)  
**Hype-Free Compliance**: 100.0% (Zero forbidden promotional claims)  
**Average Latency (All Tiers)**: 1239.9 ms  
**Average Latency (Tier 1 Cards)**: 28.0 ms (Target: <200 ms)  

---

## 1. Answer Engine Tier Distribution

| Architecture Tier | Inquiries Handled | Share | Description |
|---|:---:|:---:|---|
| **Tier 1: Answer Cards** | 66 | 55.0% | Grounded YAML cards with >=5 phrasing variants; instant retrieval. |
| **Tier 2: RAG Vector** | 5 | 4.2% | Hybrid dense + BM25 keyword-boosted retrieval from Chroma. |
| **Tier 3: Career Advice** | 5 | 4.2% | General placement tips from knowledge/career_tips/. |
| **Tier 4: Honest Unknown** | 19 | 15.8% | Out-of-scope & unknown queries safely redirected to official sites. |
| **Guardrails & Shield** | 9 | 7.5% | Anti-guarantee, contact shield, and injection resistance. |

---

## 2. Inquiries & Results Sample (30 Items)

| ID | User Query | Tier Handled | Latency | Status |
|---|---|:---:|:---:|:---:|
| `SC-F01` | What is Smart Cookie? | `tier_1_card` | 76.3 ms | PASS |
| `SC-F02` | Does Smart Cookie have a mobile app? | `tier_1_card` | 13.5 ms | PASS |
| `SC-F03` | Is Smart Cookie a website or an application? | `tier_1_card` | 10.5 ms | PASS |
| `SC-F04` | What are Green Points in Smart Cookie? | `tier_1_card` | 9.1 ms | PASS |
| `SC-F05` | What are Blue Points and who awards them? | `tier_1_card` | 9.6 ms | PASS |
| `SC-F06` | What are Brown Points? | `tier_1_card` | 10.9 ms | PASS |
| `SC-F07` | What are Purple Points used for? | `tier_1_card` | 12.7 ms | PASS |
| `SC-F08` | What are Parent-Teacher Blue Points? | `tier_1_card` | 13.2 ms | PASS |
| `SC-F09` | What are Water Points? | `tier_1_card` | 11.5 ms | PASS |
| `SC-F10` | How long are Smart Cookie points valid for? | `tier_1_card` | 14.0 ms | PASS |
| `SC-F11` | What are Soft Rewards in Smart Cookie? | `tier_1_card` | 12.0 ms | PASS |
| `SC-F12` | Where can coupons be redeemed? | `tier_2_rag` | 5171.7 ms | PASS |
| `SC-F13` | How do school admins upload student data? | `tier_1_5_grounded` | 1691.9 ms | PASS |
| `SC-F14` | Who distributes points to Group Admin? | `tier_1_card` | 25.9 ms | PASS |
| `SC-F15` | Can a student request points from a friend? | `tier_1_5_grounded` | 2533.4 ms | PASS |
| `SC-F16` | Can points be shared on social media? | `tier_2_rag` | 10026.6 ms | PASS |
| `SC-F17` | Can Smart Cookie be used for employee rewards? | `tier_1_card` | 35.2 ms | PASS |
| `SC-F18` | Is Smart Cookie free for students? | `tier_1_card` | 29.2 ms | PASS |
| `SC-F19` | Who owns Smart Cookie? | `tier_1_card` | 25.7 ms | PASS |
| `SC-F20` | What is the permanent achievement record in Smart Cookie? | `tier_1_card` | 30.6 ms | PASS |
| `CJN-F01` | What is Continuous Job Network (CJN)? | `tier_1_card` | 26.1 ms | PASS |
| `CJN-F02` | What is CJN Resume Lab? | `tier_1_card` | 26.5 ms | PASS |
| `CJN-F03` | Does CJN offer mock interview practice? | `tier_1_card` | 22.5 ms | PASS |
| `CJN-F04` | What is the Career Tank show? | `tier_1_card` | 14.9 ms | PASS |
| `CJN-F05` | What is Talent Idol on CJN? | `tier_1_card` | 16.4 ms | PASS |
| `CJN-F06` | What is New Millionaire show? | `tier_1_card` | 17.0 ms | PASS |
| `CJN-F07` | What is Talent Parade? | `tier_1_card` | 18.0 ms | PASS |
| `CJN-F08` | What is Group Discussion show? | `tier_1_5_grounded` | 4246.2 ms | PASS |
| `CJN-F09` | What is Day in the Life of show? | `tier_1_card` | 60.5 ms | PASS |
| `CJN-F10` | Does CJN broadcast 24x7 on television? | `tier_1_5_grounded` | 5314.4 ms | PASS |