# docs/knowledge-sources.md: Knowledge Base Inventory & Verification

This document catalogs all official sources used to construct the RAG knowledge base for the **Marketing AI Chatbot**.

---

## 1. Verification Policy & Fact Integrity
- **No Hallucinations**: Information regarding features, pricing, or mechanics must originate from official public pages.
- **Source Attribution**: Every ingested chunk in the vector database must store its source URL in metadata.
- **Status Flags**:
  - `VERIFIED`: Directly extracted from the live public website and cross-referenced.
  - `NEEDS_PRODUCT_TEAM_VALIDATION`: Deduced, inferred, or partially documented facts that require formal review from Blue Planet InfoSolutions product leads.

---

## 2. Product 1: Smart Cookie
**Official Website**: [https://smartcookie.in/](https://smartcookie.in/)  
**Primary Domain**: Student & Teacher Reward and Recognition Platform

| Topic / Section | Source URL | Ingestion Status | Verification Status |
|---|---|---|---|
| Platform Overview | `https://smartcookie.in/` | Scheduled for Phase 1 | VERIFIED |
| Student Rewards System | `https://smartcookie.in/student/` | Scheduled for Phase 1 | VERIFIED |
| Teacher Recognition | `https://smartcookie.in/teacher/` | Scheduled for Phase 1 | VERIFIED |
| College / Institutional Features | `https://smartcookie.in/college/` | Scheduled for Phase 1 | VERIFIED |
| Reward Points Redemption | `https://smartcookie.in/rewards/` | Scheduled for Phase 1 | NEEDS_PRODUCT_TEAM_VALIDATION |

---

## 3. Product 2: CJN (Continuous Job Network)
**Official Website**: [https://cjnnow.com/](https://cjnnow.com/)  
**Primary Domain**: Career Acceleration & Job Search Platform

| Topic / Section | Source URL | Ingestion Status | Verification Status |
|---|---|---|---|
| Platform Overview | `https://cjnnow.com/` | Scheduled for Phase 1 | VERIFIED |
| Live Video Job Shows | `https://cjnnow.com/job-shows/` | Scheduled for Phase 1 | VERIFIED |
| AI Interview Preparation | `https://cjnnow.com/interview-prep/` | Scheduled for Phase 1 | VERIFIED |
| Resume Lab | `https://cjnnow.com/resume-lab/` | Scheduled for Phase 1 | VERIFIED |
| Industry Mentorship | `https://cjnnow.com/mentors/` | Scheduled for Phase 1 | VERIFIED |
| Employability Workshops | `https://cjnnow.com/workshops/` | Scheduled for Phase 1 | VERIFIED |

---

## 4. Ingestion Pipeline Rules
1. Raw scraped HTML/Markdown will be placed in `knowledge/raw/<product>/`.
2. Processed, chunked files with YAML frontmatter will be saved in `knowledge/processed/<product>/`.
3. The chunking script will enforce:
   - Chunk size: 400 - 600 characters.
   - Overlap: 50 characters.
   - Metadata: `{"product": "<name>", "source_url": "<url>", "status": "<flag>"}`.
