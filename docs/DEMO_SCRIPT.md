# Marketing AI Chatbot: 5-Minute Executive Demonstration Script

**Project**: Marketing AI Chatbot for Continuous Job Network (CJN) & Smart Cookie  
**Presenter**: Purva Bhadange (AI/ML Intern, Blue Planet InfoSolutions India Pvt. Ltd.)  
**Audience**: Engineering Manager & Product Leads  
**Duration**: Exactly 5 Minutes  

---

## Quick Setup Before Presenting
1. **Start Backend**: `uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`
2. **Start Frontend**: `npm run dev --prefix frontend` (open `http://localhost:5173`)
3. **Open Artifacts in Tabs**:
   - Live Chatbot UI: `http://localhost:5173`
   - Funnel Conversion Report: [funnel_report.md](file:///c:/Users/purva/OneDrive/Desktop/PROJECTS/AI%20CHATBOT/Marketing-AI-chatbot/docs/test-reports/funnel_report.md)
   - Interactive Architecture Diagram: [system-architecture.html](file:///c:/Users/purva/OneDrive/Desktop/PROJECTS/AI%20CHATBOT/Marketing-AI-chatbot/docs/diagrams/system-architecture.html)
   - Product Validation Matrix: [facts-to-validate.md](file:///c:/Users/purva/OneDrive/Desktop/PROJECTS/AI%20CHATBOT/Marketing-AI-chatbot/docs/facts-to-validate.md)

---

## Minute-by-Minute Walkthrough

### Minute 1: The Business Goal & Executive Overview (60 Seconds)
> *"Good morning! Today, I am excited to demonstrate our AI-powered Marketing Engine for Blue Planet's two flagship platforms: Continuous Job Network (CJN) and Smart Cookie.*
> 
> *Our business challenge was simple: traditional chatbots that simply answer FAQs generate very low user engagement and poor conversion. College students bounce quickly.*
> 
> *Instead, we built a **value-first conversational marketing engine**. The chatbot gives users immediate, personalized value first — through an interactive placement readiness diagnostic, skill challenges, and gamified streaks — and then bridges directly into our product funnels.*
> 
> *Everything runs 100% locally on Ollama (`llama3.2:3b`) with zero cloud API costs, strictly enforces DPDP privacy standards, and guarantees that our AI never hallucinates unvalidated product claims."*

---

### Minute 2: Placement Readiness Assessment & Pure Code Scoring (60 Seconds)
*(Action: Click the `[Get a job or internship]` opening button or the `Readiness Quiz` header button on `localhost:5173`)*

> *"Notice that the chatbot never opens with a blank text box. It presents four clear, intent-driven buttons.*
> 
> *When a job seeker or final-year student clicks 'Get a job or internship', it launches our 9-question Placement Readiness Assessment.*
> 
> *These questions evaluate technical problem-solving, hands-on projects, resume ATS formatting, STAR interview readiness, and employer research.*
> 
> *As I complete these 9 questions, notice that the score is calculated by **pure Python code**, not by the LLM. This guarantees 100% mathematical accuracy and eliminates grading hallucination.*
> 
> *The candidate immediately sees their score (e.g. 74/100), their strongest competency, and their weakest area — in this case, resume ATS keywords — followed by actionable coaching recommendations."*

---

### Minute 3: Branded Share Card & Outbound Attribution (60 Seconds)
*(Action: Click `[Generate Branded Share Card]`, type your name, and click Generate)*

> *"Next is our viral acquisition loop. When the user completes the assessment, they can generate a high-resolution 1200x630 branded achievement card.*
> 
> *Notice our design standards: we deliberately eliminated toxic rankings, percentiles, or competitive anxiety. It celebrates personal growth and verified strengths.*
> 
> *The card automatically includes an exclusive invite code (e.g. `CJN-PURVA-74`) and a tracked invite link.*
> 
> *Every link the chatbot outputs satisfies our strict **Reply Contract**: Answer + Bridge + exactly ONE CTA button. All clicks route through our allow-listed `/r/{cta_id}` redirect endpoint, which logs the click, attaches full UTM attribution tags, and directs the candidate straight to `cjnnow.com/candidate-login`."*

---

### Minute 4: Smart Cookie Recognition, Teacher Flow & Consented Leads (60 Seconds)
*(Action: In the chat input, type: 'Tell me about Smart Cookie Green and Blue points' or click the `Connect` button)*

> *"Now let's examine our second platform: Smart Cookie Rewards.*
> 
> *When users ask about points, our RAG retriever queries our calibrated knowledge base. Because our management-approved write-up describes point colors and separate Android apps in historical company materials, our system prompt strictly enforces honest validation phrasing:*
> 
> *Notice the exact wording: 'According to Smart Cookie's company materials...', followed by an invitation to verify current availability on smartcookie.in.*
> 
> *For educators and college administrators, our 'I'm a teacher or college' path generates tailored institutional pitches covering multi-school governance and batch Excel roster uploading.*
> 
> *When they submit an enquiry, our system requires explicit consent under India's Digital Personal Data Protection (DPDP) Act, calculates an automated lead temperature (Hot, Warm, or Cold), and provides full right-to-erasure via `DELETE /api/data`."*

---

### Minute 5: Funnel Analytics, Guardrails & Manager Q&A (60 Seconds)
*(Action: Switch to the `docs/test-reports/funnel_report.md` tab or open `docs/diagrams/marketing-funnel.html`)*

> *"Finally, let's look at measurability and system health:*
> 
> *1. **Funnel Reporting**: We built an automated analytics CLI (`python -m backend.app.reports.funnel`) that tracks CJN assessment completions, Smart Cookie engagement, cross-sell click-throughs, and A/B test variant performance.*
> *2. **Safety Guardrails**: If a candidate asks for guaranteed jobs ('Will you guarantee me a 15 LPA salary?'), the bot firmly refuses false promises. If someone asks for personal phone numbers or tries prompt injection, our guardrails intercept it before the LLM is invoked.*
> *3. **Testing**: Our test suite has **21 unit tests** and **20 behavioral scenarios** — 100% passing in under 50 seconds.*
> 
> *In summary, this chatbot provides immediate value to students, protects company reputation with honest grounding, and systematically funnels qualified candidates to CJN and institutions to Smart Cookie.*
> 
> *I am ready for any questions!"*

---

## Likely Questions from Manager & How to Answer

### Q1: "Why did you use code-driven scoring instead of letting Ollama score the quiz?"
> **Answer**: *"LLMs are probabilistic and prone to score drift — the same answers could get an 80 on Monday and a 65 on Tuesday. By scoring with pure Python code, our scores are 100% deterministic, auditable, and mathematically sound. We use Ollama only where generative creativity is needed: conversational explanations and coaching feedback."*

### Q2: "What happens if a student asks a question about something not in our knowledge base?"
> **Answer**: *"Our retriever uses a calibrated similarity threshold of 0.42. If a query falls below this cutoff, the bot never hallucinates facts. It gracefully says: 'I'm not sure about that based on official company materials', suggests an official platform link, and bridges to a related feature like resume preparation or career tips."*

### Q3: "How does the bot help with both CJN and Smart Cookie without confusing the user?"
> **Answer**: *"We designed four distinct conversation tracks. When a user is in the Job track, the bot focuses on CJN's Resume Lab and AI interview prep, with an optional subtle cross-sell for achievement rewards. In the Recognition track, it focuses on Smart Cookie points and soft rewards. Chroma metadata tags (`product: cjn` vs `product: smartcookie`) prevent product cross-contamination."*

### Q4: "How do we ensure user data privacy under DPDP regulations?"
> **Answer**: *"We never collect personal data passively. Our lead forms require an explicit, timestamped consent checkbox. If consent is missing or false, the backend rejects the request with HTTP 400. Furthermore, we implemented a full `DELETE /api/data` endpoint so users can exercise their right to complete data erasure by session ID or email."*
