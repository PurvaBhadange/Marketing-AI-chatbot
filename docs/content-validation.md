# CJN Content Validation & Points to Confirm

This document tracks items from `knowledge/cjn/cjn_master_knowledge.md` (Section 14) and superseded legacy materials that require confirmation from the CJN product team before being stated as confirmed facts.

---

## 1. Superseded Legacy Show Names (Do Not State)

The following show names appeared only in an earlier company write-up PDF (`archive/legacy_cjn/source_docs/`) and are **not** present in the authoritative CJN walkthrough or master knowledge document. They must **not** be stated in assistant answers:

- **Talent Idol**
- **Career Tank**
- **New Millionaire**
- **Day in the Life**

---

## 2. Points to Confirm from Master Knowledge (Section 14)

1. **Candidate Portal Job Listings vs. TV Network Positioning**:
   - *Observation*: The candidate portal includes `Browse Jobs`, `Apply Now`, and `My Applications`, whereas the walkthrough states CJN is not a job portal.
   - *Current Wording Rule*: Present CJN as a TV and streaming network first, with job listings as a supporting feature.
2. **Project Showcase Scope**:
   - *Observation*: The walkthrough describes Project Showcase as a candidate's own project video, while the demo entry shows a platform walkthrough.
   - *Action*: Confirm intended scope with the product team.
3. **Acronym Expansion Discrepancy**:
   - *Observation*: Both the walkthrough and website expand CJN as **Continuous Job Network**, whereas a demo footer appeared to read *Career Job News Network*.
   - *Current Wording Rule*: Always use **Continuous Job Network**.
4. **Group Discussion (GD) Proctoring Signals**:
   - *Observation*: Proctoring signals in the recording are partly unclear (malpractice, searching online, and possibly eye contact).
   - *Current Wording Rule*: Mention malpractice and online searching detection; do not state unconfirmed biometric/eye-contact tracking.
5. **Domain & Transcript Typos**:
   - *Observation*: Official domain is `cjnnow.com` (with `demo` and `talent` subdomains seen in screenshots). Transcript notes sometimes spell it `cgnow` or `CGN`, and TPO is written as `PPU` or `PPO` in some notes.
   - *Current Wording Rule*: Always write `CJN` and `cjnnow.com`; normalize `CGN` and `PPU`/`PPO` internally.
6. **Snapshot Figures**:
   - *Observation*: AI Interview Razorpay prices (Rs. 11.80, 23.60, 35.40, 47.20 including 18% GST), job counts, and hero/demo viewer counters are point-in-time snapshots or illustrative samples.
   - *Current Wording Rule*: Never state demo counters, salaries, or company names as real facts; qualify AI Interview prices as snapshot figures subject to change.
7. **Mobile App Availability**:
   - *Observation*: An App Store listing named CJN was observed in external search results, but no mobile app is confirmed in the walkthrough or website.
   - *Current Wording Rule*: State that a CJN mobile app is not confirmed in the available information and note that shows can be joined from a mobile browser or laptop.
8. **Unconfirmed Onboarding & Pricing Details**:
   - *Items to Confirm*: Detailed sign-up steps for candidates beyond `cjnnow.com/candidate-login`, onboarding steps for colleges and employers, overall pricing for candidates/colleges/employers, and whether `Browse Jobs` and `Practice` should be positioned as core offerings.
9. **Summary Sections Review**:
   - *Items to Review*: Sections tagged `[Summary]` (`1.1`, `4.7`, `6.15`, `9.1`, `10.1`), particularly the marketing messages in `10.1`, should be reviewed by the CJN team prior to external release.
10. **Sidebar & Dashboard Items**:
    - *Items to Confirm*: Contents of `Volunteer for CJN`, `Alumni Stories`, and `Alumni Directory`.
11. **Contact Routes for Colleges & Employers**:
    - *Items to Confirm*: Official contact routes (form, email, or phone) and joining workflows to present to colleges and employers.
12. **Channel Numbering Alignment**:
    - *Observation*: The public site lists channels `0` to `5`, whereas the demo lists channels `1` to `8` (with AI Training on CH 07 and Resume Building on CH 08).
    - *Action*: Confirm which live channel carries training shows.

---

## 3. Flagship Answer Verification & Wording Guardrails

- All 47 entries in `knowledge/cjn/flagship_answers.yaml` are validated by `python -m backend.app.rag.verify_flagship` against non-Section-14 lines of `knowledge/cjn/cjn_master_knowledge.md` (see `docs/test-reports/flagship_audit.md`).
- Snapshot AI Interview Razorpay fees (`Rs. 11.80`, `23.60`, `35.40`, `47.20`, stated as including 18% GST) must always be qualified as `"listed on the CJN portal at the moment"` and `"prices can change"` (never described as `"captured"`).
- Action accuracy: `Project Showcase` is recorded by the candidate (`record a Project Showcase`, never `"watch your Project Showcase"`), and `AI Interview` is a paid practice round (`start a practice round`, never `"watch the AI Interview"`).
