# PROJECT_MASTER_SPEC.md: Master Specification for Marketing AI Chatbot

## 1. Executive Summary & Purpose
The **Marketing AI Chatbot** is a value-first, conversational marketing assistant developed for **Blue Planet InfoSolutions India Pvt. Ltd.** to drive engagement and user acquisition across two core flagship platforms:
1. **Smart Cookie** ([https://smartcookie.in/](https://smartcookie.in/)): A student-teacher reward and recognition ecosystem incentivizing academic and behavioral achievements with redeemable reward points.
2. **CJN (Continuous Job Network)** ([https://cjnnow.com/](https://cjnnow.com/)): A comprehensive career platform featuring live video job shows, AI-powered interview preparation, a Resume Lab, 1-on-1 industry mentorship, and employability workshops.

This chatbot is **NOT** a standard FAQ bot that recites canned answers. Instead, it provides immediate, tangible value to visitors through interactive career assessments, skill challenges, and gamified streaks, and then seamlessly recommends the most relevant product with tracked attribution links.

---

## 2. Target Audience & Personas
- **Primary Audience**:
  - College students (undergraduate and postgraduate).
  - Freshers and recent graduates actively seeking internships or entry-level roles.
  - Job seekers looking to build resumes and prepare for technical/HR interviews.
  *(Students can self-register on both platforms without institutional onboarding).*
- **Secondary Audience**:
  - College professors and school teachers seeking recognition tools for classroom engagement.
  - College administrators and placement officers seeking placement readiness tools.

---

## 3. Business Goals & Core Key Performance Indicators (KPIs)
1. **Candidate Sign-ups on CJN**: Convert students taking career readiness assessments or interview prep into registered CJN users.
2. **Smart Cookie App Downloads**: Drive students and educators to download and register on the Smart Cookie app for tracking academic achievements and reward points.
3. **High Engagement & Completion Rate**: Achieve >65% completion rate on the 8-to-10 question Career Readiness Assessment.
4. **Social Sharing**: Enable virality via downloadable and shareable visual Result Cards (generated via Pillow).

---

## 4. The 3-Mode Value-First Conversational Funnel
The conversation follows a strict three-phase progressive funnel:

```
[ Mode 1: DISCOVER ] ──> [ Mode 2: PLAY & IMPROVE ] ──> [ Mode 3: EXPLORE & CONNECT ]
(Identify profile,        (Career readiness check,        (Targeted recommendation,
 goals, and hurdles)       skill quiz, feedback)           tracked UTM link, lead form)
```

### Mode 1: Discover
- Welcomes user in a friendly, conversational tone.
- Learns key traits: Current stage (1st/2nd/3rd/Final year, fresher, working professional, or teacher), primary field (Engineering, Management, Arts, etc.), and immediate goal (internship, first job, interview prep, teacher rewards).

### Mode 2: Play and Improve
- **Career Readiness Assessment**: 8 to 10 structured questions assessing resume strength, project portfolio, interview preparedness, and soft skills.
- **Skill Challenges**: Bite-sized aptitude, technical, or mock interview questions.
- **Deterministic Scoring**: Quizzes and readiness scores are computed by **pure Python code** with fixed, transparent weight formulas.
- **AI Feedback**: Ollama generates warm, constructive feedback highlighting specific improvement areas.
- **Gamification**: Daily challenge streaks and reward points to encourage return visits.

### Mode 3: Explore and Connect
- **Intelligent Product Recommendation**:
  - Recommends **CJN** for resume building, mock interviews, and live job shows.
  - Recommends **Smart Cookie** for reward points, achievement tracking, and teacher recognition.
- **Attribution Tracking**: Every product link includes UTM parameters (`?utm_source=chatbot&utm_medium=widget&utm_campaign=<flow_name>`).
- **Consented Lead Form**: Optional form (Name, Email/WhatsApp, College) with clear DPDP-compliant consent checkboxes.
- **Shareable Result Card**: Generates a downloadable image card summarizing assessment scores and achievements for LinkedIn/WhatsApp.

---

## 5. Feature Scope: MVP vs. Later

| Feature | Scope Tier | Description |
|---|---|---|
| **Ollama Local LLM Client** | MVP | Fast local inference using `llama3.2:3b` or configured model. |
| **RAG Knowledge Base** | MVP | Vector retrieval over scraped and verified Smart Cookie + CJN knowledge. |
| **Safe Fallback ("I'm not sure")** | MVP | If retrieval similarity is below threshold (0.65), say "I'm not sure" with link. |
| **Career Readiness Assessment (8-10 Qs)** | MVP | Code-scored assessment with weighted categories and AI summary. |
| **Shareable Result Card** | MVP | Pillow-generated PNG card with user score badge and product branding. |
| **Tracked Recommendation Engine** | MVP | Rule-based recommendation matching profile to CJN or Smart Cookie. |
| **PostgreSQL & Alembic Persistence** | MVP | Sessions, quiz attempts, consent logs, analytics events. |
| **Consented Lead Capture & Deletion** | MVP | Explicit consent tracking + `/api/privacy/delete-data` endpoint. |
| **React + Tailwind Chat UI** | MVP | Unslopped, responsive standalone chat interface. |
| **Embeddable Widget Build** | MVP | Modular chat container ready to be embedded as an iframe or script later. |
| **Live Video Job Show Integration** | Later | Real-time calendar synchronization with CJN broadcast schedules. |
| **College Admin Portal** | Later | Dashboard for college placement cells to view aggregate batch scores. |
| **WhatsApp Business Bot Channel** | Later | Omnichannel deployment on WhatsApp Cloud API. |

---

## 6. Non-Goals (Explicitly Out of Scope)
- **NO Generic FAQ Bot**: The bot will not act as a generic static FAQ catalog.
- **NO External Proprietary LLMs**: Strictly prohibited from using Gemini, OpenAI, Claude, or any paid third-party LLM API.
- **NO SQLite**: Production-ready PostgreSQL must be used.
- **NO Live Site Embedding / Production Deployments**: Must remain a standalone app until production deployment sign-off.
- **NO Job or Salary Guarantees**: Under no circumstances should the chatbot promise jobs, placements, compensation packages, or financial returns.
