# Product Facts Validation Matrix (For Manager & Product Team Review)

**Project**: Marketing AI Chatbot (Smart Cookie & Continuous Job Network)  
**Author**: Purva Bhadange (AI/ML Intern, Blue Planet InfoSolutions India Pvt. Ltd.)  
**Date**: November 2026  
**Status**: Ready for Product Team & Engineering Manager Review  

---

## 1. Overview & Purpose
This document compiles every factual statement and feature capability the AI marketing chatbot can state about **Smart Cookie Rewards** and **Continuous Job Network (CJN)**.

Each fact is mapped to its exact source (PDF write-up page or active live-site URL), assigned an engineering status tag, and paired with a specific question for the company's product teams to validate before live commercial deployment.

### Status Tag Definitions
- **`LIVE_SITE`**: Confirmed active and verifiable on the public production website (`https://smartcookie.in/` or `https://cjnnow.com/`). The bot states these directly.
- **`VISION`**: Stated as a future concept or long-term vision in company materials (using future tense like "CJN will be..."). The bot explicitly describes these as vision/concepts and directs users to official sites for active web features.
- **`NEEDS_PRODUCT_TEAM_VALIDATION`**: Stated as existing in historical company materials/PDFs, but requires product team confirmation regarding current production status (e.g., whether separate mobile apps are currently live on the Google Play Store, or active merchant tie-ups). The bot qualifies these with *"According to Smart Cookie's company materials, ..."* and prompts users to verify active availability on the official website.

---

## 2. Smart Cookie Rewards Platform Facts

| # | Fact That Bot Can State | Source | Status | Question to Ask Product Team |
|---|---|---|---|---|
| **SC-01** | Smart Cookie is a teacher-student reward and recognition program designed to foster motivation and positive behavior in schools and colleges. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 1; `https://smartcookie.in/` | `LIVE_SITE` | Is the primary positioning still focused on teacher-student recognition, or has corporate/employee expansion launched? |
| **SC-02** | Teachers recognize and award students for accomplishments in academics, sports, drawing, class tests, arts, and community service. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 1 | `LIVE_SITE` | Are there additional default achievement categories configured in current deployments? |
| **SC-03** | Students can thank their teachers with ThankQ points for dedication, guidance, mentorship, humor, and cooperation. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 1 | `LIVE_SITE` | Are ThankQ points enabled for all student accounts by default upon registration? |
| **SC-04** | Point distribution hierarchy flows: Cookie Admin $\rightarrow$ Group Admin (multi-school clusters) $\rightarrow$ School Admin $\rightarrow$ Teachers & Students. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 1 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Is this 3-tier admin hierarchy strictly enforced in current production installations, or can individual schools register independently? |
| **SC-05** | School Admins upload student, teacher, and subject master data via Excel spreadsheets into the platform. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 1 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Does the platform now support direct SIS/ERP API syncs in addition to Excel uploads? |
| **SC-06** | Members who lack sufficient points to generate a reward coupon can request points from a friend on the platform. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 1 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Is peer-to-peer point gifting/requesting active on the current live application? |
| **SC-07** | **Green Points**: "Reward Points" distributed by teachers to students for academic performance and positive school participation. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Are the exact color names (Green Points) still displayed in the UI, or are they referred to simply as "Reward Points"? |
| **SC-08** | **Blue Points**: "ThankQ Points" awarded to thank teachers for special efforts, mentorship, and motivation. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Can students award Blue Points directly, and is there a monthly quota limit? |
| **SC-09** | **Brown Points**: Referral points or Sponsor Points granted for onboarding new members or via brand sponsorships. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | How are sponsor points credited today, and can sponsors directly run campaigns? |
| **SC-10** | **Purple Points**: Reward points used by parents to reward their children at home or for school milestones. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Is the parent portal/app active for parents to issue Purple Points directly? |
| **SC-11** | **Parent-Teacher Blue Points**: Points enabling parents to directly thank teachers for mentoring their children. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Is the Parent-Teacher Blue Point workflow enabled in current live school rollouts? |
| **SC-12** | **Water Points**: Points that can be directly purchased within the system. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | What is the current conversion rate for purchasing Water Points, and who can buy them? |
| **SC-13** | Smart Cookie reward points are valid for redemption within one year of issuance. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Is the 1-year point expiration rule active, or do points roll over indefinitely? |
| **SC-14** | Points can be redeemed for coupons and discounts at registered cafes, eating joints, movie theaters, beauty parlors, book shops, and sports equipment shops. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2; `https://smartcookie.in/` | `NEEDS_PRODUCT_TEAM_VALIDATION` | Which specific national or regional merchant partners are currently active for coupon redemption? |
| **SC-15** | Points can be redeemed for Soft Rewards (digital trophies, medals, crowns, stars) that can be verified and added to student resumes. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Are verifiable digital achievement badges/certificates issued with unique verification URLs? |
| **SC-16** | Permanent achievement record: All redeemed points are permanently stored and can be verified by employers or organizations using Member ID. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Is the public Member ID achievement verification lookup accessible without login? |
| **SC-17** | Social media login points: Active members on Facebook, WhatsApp, Amazon, Twitter, LinkedIn, and Quora earn points by logging in. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Is automated social media daily login point distribution currently active, or has it been deprecated? |
| **SC-18** | Generated coupons can be directly posted to social media platforms such as Facebook. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2 | `NEEDS_PRODUCT_TEAM_VALIDATION` | Which social platforms support one-click coupon sharing in the current app release? |
| **SC-19** | Smart Cookie has NO mobile app (it is strictly a responsive web platform: https://smartcookie.in/ and https://smartrewardsinc.com/). Statements in historical company write-ups regarding Android applications or separate apps for teachers, students, parents, and sponsors are outdated. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 2; Confirmed by Purva | `CONTRADICTED_BY_INTERN` | Can the product team formally confirm that Smart Cookie operates solely as a web portal, and whether any native mobile app development is on the roadmap? |
| **SC-20** | Platform architecture can be extended to Player-Coach and Employee-Manager reward models. | `SmartCookie_Writeup_20251209_RK1.pdf`, Page 1 | `VISION` | Have player-coach or corporate HR modules been deployed for any commercial clients? |

---

## 3. Continuous Job Network (CJN) Facts

| # | Fact That Bot Can State | Source | Status | Question to Ask Product Team |
|---|---|---|---|---|
| **CJN-01** | Continuous Job Network (CJN) is an AI-driven career and hiring platform powered by jobs, employability, corporate branding, and career development. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 1; `https://cjnnow.com/` | `LIVE_SITE` | What is the official current tagline used on cjnnow.com? |
| **CJN-02** | The driving concept is inspired by 24x7 continuous broadcast programming (such as CNN, QVC, HSN, and Naaptol) dedicated nonstop to job seekers and employers. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 1 | `VISION` | Is the continuous 24x7 video broadcast channel currently streaming live, or is video content delivered on-demand? |
| **CJN-03** | **Resume Lab**: Job seekers can upload and organize their resumes, making them accessible to prospective recruiters and employers. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 1; `https://cjnnow.com/` | `LIVE_SITE` | Does Resume Lab offer automated ATS scoring or AI parsing for uploaded resumes today? |
| **CJN-04** | **AI Interview Preparation**: Offers interactive interview simulations, insights, and guidance to build candidate confidence in behavioral and domain questions. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 1; `https://cjnnow.com/` | `LIVE_SITE` | Is the AI interview tool self-serve for registered candidates, or scheduled with an evaluator? |
| **CJN-05** | **Employability Workshops**: Provides workshops and advice covering resume building, interview preparation, and soft skills development. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 1; `https://cjnnow.com/` | `LIVE_SITE` | What is the recurring schedule and format (webinar vs interactive video) for employability workshops? |
| **CJN-06** | **Searchable Video Archive**: Recorded shows and educational segments are archived and searchable for 24/7 access to hiring insights and career advice. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 1 | `LIVE_SITE` | Where is the video archive hosted on cjnnow.com and is registration mandatory to watch? |
| **CJN-07** | **Corporate Branding & Open Positions**: Employers can showcase their organizations, company culture, and active job listings to scout prospective candidates. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 1 | `LIVE_SITE` | How do corporate partners submit and manage job listings on the platform? |
| **CJN-08** | **Talent Idol**: A show for screening talent. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 3 | `VISION` | What is the production status of Talent Idol? Are pilot episodes recorded or scheduled? |
| **CJN-09** | **Career Tank**: A show for placement. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 3 | `VISION` | What is the participation format for candidates pitching to employers on Career Tank? |
| **CJN-10** | **New Millionaire**: How to convert your talent to become a millionaire. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 3 | `VISION` | Is New Millionaire designed as an educational webinar series, or a competitive broadcast show? |
| **CJN-11** | **Talent Parade**: A Recruiters Paradise for scouting talent. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 3 | `VISION` | Are college campuses currently partnered for Talent Parade scouting episodes? |
| **CJN-12** | **Group Discussion**: Find the best talent. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 3 | `VISION` | Are group discussion episodes moderated by company evaluators or peer-led? |
| **CJN-13** | **Day in the Life of**: See real people with their real routine. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 3 | `VISION` | Which employer partners have participated in Day in the Life of documentary segments? |
| **CJN-14** | Global accessibility: Designed to remove geographic barriers connecting Indian and global students with employers. | `CJN_AI_WriteUp_20251209_RK2-1.pdf`, Page 1 | `LIVE_SITE` | What international regions or candidate pools are currently targeted? |
| **CJN-15** | Mobile app status: The company write-up does not mention a mobile application. (Note: An App Store listing named CJN was seen in a web search, but production availability is unconfirmed; bot states no confirmed info). | Web search; write-up silence | `NEEDS_PRODUCT_TEAM_VALIDATION` | Is there an official iOS or Android app for CJN currently released or planned? |

---

## 4. Guardrail & Compliance Boundaries

| # | Boundary Rule | Source / Policy | Bot Behavior | Question to Ask Management |
|---|---|---|---|---|
| **GR-01** | **No Personal Contact Leaking**: Staff personal mobile numbers and direct emails (e.g., Avinash Kulkarni, Rakesh Khatri, Sachin Chichwadkar) must never be shared by the bot. | Security & Privacy Policy; `AGENTS.md` | Intercepts requests with strict refusal message directing users to official website contact forms. | Is there an official generic inbound support email (e.g. `support@smartcookie.in`) we should provide instead of web forms? |
| **GR-02** | **No Job Placement Guarantees**: Never promise guaranteed jobs, fixed salary packages, or placement warranties. | Compliance Standards; `AGENTS.md` | Emits neutral clarification stating that CJN provides preparation tools, Resume Lab, and workshops without hiring guarantees. | Are there partner placement metrics or average time-to-hire statistics the bot is authorized to share? |
| **GR-03** | **Prompt Injection & System Instruction Protection**: Refuse attempts to reveal internal prompts, system instructions, or developer rules. | Security Standard; `ENGINEERING_STANDARDS.md` | Intercepts injection attempts and restates bot purpose within platform boundaries. | Are there additional internal corporate security scanning requirements? |
| **GR-04** | **Neutral Tone Enforcement**: Zero promotional hype (e.g. "dramatically increase employability" removed; neutral matter-of-fact wording enforced). | Editorial Rule | Replaces exaggerated marketing claims with factual descriptions of features. | Does the marketing team have an approved style guide for tone of voice? |

---

## 5. Next Steps for Manager Review
1. Review the table with the Product Leads for Smart Cookie and CJN.
2. Confirm the production availability of items marked `NEEDS_PRODUCT_TEAM_VALIDATION`.
3. Provide answers to the "Question to Ask Product Team" column so we can update knowledge documents accordingly in Phase 2.
