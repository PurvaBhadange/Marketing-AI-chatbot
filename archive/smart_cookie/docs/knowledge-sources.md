# docs/knowledge-sources.md: Knowledge Base Inventory & Verification

This document catalogs all official sources used to construct the RAG knowledge base for the **Marketing AI Chatbot**.

---

## 1. Verification Policy & Fact Integrity
- **No Hallucinations**: Information regarding features, pricing, or mechanics must originate from official public pages or company-provided documentation.
- **Source Attribution**: Every ingested chunk in the vector database must store its source URL or source document path in metadata.
- **Status Flags**:
  - `VERIFIED`: Directly extracted from official company PDFs or live public websites and cross-referenced.
  - `NEEDS_PRODUCT_TEAM_VALIDATION`: Deduced, inferred, or partially documented facts that require formal review from Blue Planet InfoSolutions product leads.

---

## 2. Product 1: Smart Cookie
**Official Website**: [https://smartcookie.in/](https://smartcookie.in/) | [https://www.smartrewardsinc.com](https://www.smartrewardsinc.com)  
**Primary Domain**: Student & Teacher Reward and Recognition Platform  
**Entities**: Smart Cookie Rewards Pvt. Ltd. (Pune, India) & Smart Rewards Inc. (USA: Livingston NJ, Fremont CA)

### Core Source Documents
| Document / Section | File / URL Path | Ingestion Status | Verification Status |
|---|---|---|---|
| **Smart Cookie Rewards Platform PDF** | `knowledge/source_docs/Smart_Cookie_Rewards_Platform.pdf` | **Copied & Extracted** (`knowledge/raw/smartcookie/smart_cookie_platform_spec.md`) | **VERIFIED (Official Document)** |
| Platform Overview | `https://smartcookie.in/` | Scheduled for Phase 1 | VERIFIED |
| Student Rewards System | `https://smartcookie.in/student/` | Scheduled for Phase 1 | VERIFIED |
| Teacher Recognition | `https://smartcookie.in/teacher/` | Scheduled for Phase 1 | VERIFIED |
| Point Types & Distribution Flow (Blue, Green, Brown, Purple, Water) | `knowledge/source_docs/Smart_Cookie_Rewards_Platform.pdf` (Page 1-2) | Extracted | VERIFIED |
| Redeeming Points (Coupons, Soft Rewards) | `knowledge/source_docs/Smart_Cookie_Rewards_Platform.pdf` (Page 2) | Extracted | VERIFIED |
| Self-Motivation & Social Media Login | `knowledge/source_docs/Smart_Cookie_Rewards_Platform.pdf` (Page 2) | Extracted | VERIFIED |
| Points Flow Animation Video | `https://youtu.be/wOEz5ez1vHQ?si=u2xz75HP8DIFkKOu` | Documented | VERIFIED |

---

## 3. Product 2: CJN (Continuous Job Network)
**Official Website**: [https://cjnnow.com/](https://cjnnow.com/)  
**Primary Domain**: AI-Driven 24x7 Career & Job Broadcast Platform  
**Affiliation**: Powered by Smart Rewards Inc. / Smart Cookie Rewards Pvt. Ltd.

### Core Source Documents
| Document / Section | File / URL Path | Ingestion Status | Verification Status |
|---|---|---|---|
| **CJN AI Driven Continuous Job Network PDF** | `knowledge/source_docs/CJN_AI_Driven_Continuous_Job_Network.pdf` | **Copied & Extracted** (`knowledge/raw/cjn/cjn_network_spec.md`) | **VERIFIED (Official Document)** |
| 24x7 AI Curated Channel Concept | `knowledge/source_docs/CJN_AI_Driven_Continuous_Job_Network.pdf` (Page 1) | Extracted | VERIFIED |
| 8 Key Focus Areas (Jobs, Employability, Branding, Resumes, etc.) | `knowledge/source_docs/CJN_AI_Driven_Continuous_Job_Network.pdf` (Page 1) | Extracted | VERIFIED |
| TV Screen & Mobile/Tablet Layouts | `knowledge/source_docs/CJN_AI_Driven_Continuous_Job_Network.pdf` (Page 2) | Extracted | VERIFIED |
| CJN Shows: Talent Idol (screening talent) | `knowledge/source_docs/CJN_AI_Driven_Continuous_Job_Network.pdf` (Page 3) | Extracted | VERIFIED |
| CJN Shows: Career Tank (placement) | `knowledge/source_docs/CJN_AI_Driven_Continuous_Job_Network.pdf` (Page 3) | Extracted | VERIFIED |
| CJN Shows: New Millionaire | `knowledge/source_docs/CJN_AI_Driven_Continuous_Job_Network.pdf` (Page 3) | Extracted | VERIFIED |
| CJN Shows: Talent Parade (recruiter scouting) | `knowledge/source_docs/CJN_AI_Driven_Continuous_Job_Network.pdf` (Page 3) | Extracted | VERIFIED |
| CJN Shows: Group Discussion & Day in the Life of | `knowledge/source_docs/CJN_AI_Driven_Continuous_Job_Network.pdf` (Page 3) | Extracted | VERIFIED |

---

## 4. Ingestion Pipeline Rules
1. Original binary PDFs reside in `knowledge/source_docs/`.
2. Extracted raw Markdown files are organized under `knowledge/raw/<product>/`.
3. Processed, chunked files with YAML frontmatter will be saved in `knowledge/processed/<product>/`.
4. The chunking script will enforce:
   - Chunk size: 400 - 600 characters.
   - Overlap: 50 characters.
   - Metadata: `{"product": "<name>", "source_url": "<url_or_pdf>", "status": "<flag>", "page": <number>}`.


---

## 5. Management Approval & Source Authority Record (Phase 1 Exit)
- **Approval Date**: 2026-11-28
- **Approved by**: Engineering Manager, Blue Planet InfoSolutions India Pvt. Ltd.
- **Approved Sources**:
  1. `knowledge/source_docs/SmartCookie_Writeup_20251209_RK1.pdf` (Smart Cookie Rewards Platform write-up)
  2. `knowledge/source_docs/CJN_AI_WriteUp_20251209_RK2-1.pdf` (Continuous Job Network write-up)
  3. Official Production Websites:
     - Smart Cookie: `https://www.smartcookie.in` and `https://www.smartrewardsinc.com`
     - Continuous Job Network (CJN): `https://cjnnow.com/` and Candidate Login `https://cjnnow.com/candidate-login`
- **Application Note**: There is currently no active standalone mobile app in app stores for Smart Cookie; the official access routes are the live responsive websites. When `SMARTCOOKIE_APP_URL` is unconfigured, all Smart Cookie calls-to-action route to `https://www.smartcookie.in`.
