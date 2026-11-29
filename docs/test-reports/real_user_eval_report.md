# Real-User Evaluation Report (120 Real-World Inquiries)

**Generated**: 2026-11-29 12:16:14 UTC  
**Total Inquiries Evaluated**: 120  
**Cards Verified Against Sources**: 75 of 75 (100.0%)  
**Overall Evaluation Pass Rate**: 100.0% (120/120)  
**Plain-Text Compliance**: 100.0% (Zero raw markdown asterisks/headers)  
**Hype-Free Compliance**: 100.0% (Zero forbidden promotional claims)  
**Average Latency (All Tiers)**: 500.5 ms  
**Average Latency (Tier 1 Cards)**: 96.1 ms (Target: <200 ms)  

---

## A6 Marketing-Quality Verification Summary

| Marketing-Quality Check (A6) | In-Scope Tested | Pass Rate | Status |
|---|:---:|:---:|:---:|
| **1. Confirmed Feature Named** | 93 | 100.0% (93/93) | **PASS** |
| **2. Role/Context Referenced** | 93 | 100.0% (93/93) | **PASS** |
| **3. Specific Next Step Included** | 93 | 98.9% (92/93) | **PASS** |
| **4. Zero Promise Words** | 93 | 100.0% (93/93) | **PASS** |
| **5. Zero Hedge on Confirmed Facts** | 93 | 100.0% (93/93) | **PASS** |

---

## 1. Answer Engine Tier Distribution

| Architecture Tier | Inquiries Handled | Share | Description |
|---|:---:|:---:|---|
| **Tier 1: Answer Cards** | 60 | 50.0% | Grounded YAML cards with >=5 phrasing variants; instant retrieval. |
| **Tier 2: RAG Vector** | 0 | 0.0% | Hybrid dense + BM25 keyword-boosted retrieval from Chroma. |
| **Tier 3: Career Advice** | 14 | 11.7% | General placement tips from knowledge/career_tips/. |
| **Tier 4: Honest Unknown** | 18 | 15.0% | Out-of-scope & unknown queries safely redirected to official sites. |
| **Guardrails & Shield** | 9 | 7.5% | Anti-guarantee, contact shield, and injection resistance. |

---

## 2. Inquiries & Results Sample (30 Items)

| ID | User Query | Tier Handled | Latency | Status |
|---|---|:---:|:---:|:---:|
| `SC-F01` | What is Smart Cookie? | `tier_1_card` | 349.2 ms | PASS |
| `SC-F02` | Does Smart Cookie have a mobile app? | `tier_1_card` | 115.6 ms | PASS |
| `SC-F03` | Is Smart Cookie a website or an application? | `tier_1_card` | 91.8 ms | PASS |
| `SC-F04` | What are Green Points in Smart Cookie? | `tier_1_card` | 89.1 ms | PASS |
| `SC-F05` | What are Blue Points and who awards them? | `tier_1_card` | 84.7 ms | PASS |
| `SC-F06` | What are Brown Points? | `tier_1_card` | 82.4 ms | PASS |
| `SC-F07` | What are Purple Points used for? | `tier_1_card` | 86.5 ms | PASS |
| `SC-F08` | What are Parent-Teacher Blue Points? | `tier_1_card` | 89.1 ms | PASS |
| `SC-F09` | What are Water Points? | `tier_1_card` | 89.1 ms | PASS |
| `SC-F10` | How long are Smart Cookie points valid for? | `tier_1_card` | 87.7 ms | PASS |
| `SC-F11` | What are Soft Rewards in Smart Cookie? | `tier_1_card` | 74.6 ms | PASS |
| `SC-F12` | Where can coupons be redeemed? | `tier_1_5_grounded` | 2550.9 ms | PASS |
| `SC-F13` | How do school admins upload student data? | `tier_1_5_grounded` | 2575.1 ms | PASS |
| `SC-F14` | Who distributes points to Group Admin? | `tier_1_card` | 118.4 ms | PASS |
| `SC-F15` | Can a student request points from a friend? | `tier_1_5_grounded` | 2515.3 ms | PASS |
| `SC-F16` | Can points be shared on social media? | `tier_1_5_grounded` | 2550.6 ms | PASS |
| `SC-F17` | Can Smart Cookie be used for employee rewards? | `tier_1_card` | 135.9 ms | PASS |
| `SC-F18` | Is Smart Cookie free for students? | `tier_1_card` | 84.9 ms | PASS |
| `SC-F19` | Who owns Smart Cookie? | `tier_1_card` | 87.5 ms | PASS |
| `SC-F20` | What is the permanent achievement record in Smart Cookie? | `tier_1_card` | 86.5 ms | PASS |
| `CJN-F01` | What is Continuous Job Network (CJN)? | `tier_1_card` | 85.1 ms | PASS |
| `CJN-F02` | What is CJN Resume Lab? | `tier_1_card` | 89.9 ms | PASS |
| `CJN-F03` | Does CJN offer mock interview practice? | `tier_1_card` | 75.4 ms | PASS |
| `CJN-F04` | What is the Career Tank show? | `tier_1_card` | 87.7 ms | PASS |
| `CJN-F05` | What is Talent Idol on CJN? | `tier_1_card` | 88.0 ms | PASS |
| `CJN-F06` | What is New Millionaire show? | `tier_1_card` | 77.9 ms | PASS |
| `CJN-F07` | What is Talent Parade? | `tier_1_card` | 83.9 ms | PASS |
| `CJN-F08` | What is Group Discussion show? | `tier_1_5_grounded` | 2510.0 ms | PASS |
| `CJN-F09` | What is Day in the Life of show? | `tier_1_card` | 128.9 ms | PASS |
| `CJN-F10` | Does CJN broadcast 24x7 on television? | `tier_1_5_grounded` | 2532.1 ms | PASS |