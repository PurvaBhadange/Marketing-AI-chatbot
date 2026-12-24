# CJN operations knowledge

The widget and Python API read the same reviewed answers in `frontend/src/manual.json`. Each entry records an internal reference, audience, title, matching concepts and answer. The web interface hides the internal references. The public build includes every answer in that file. Keep credentials, sample accounts, private contacts, viewer identifiers and raw screenshots out of it.

| Material | Workflows |
|---|---|
| Platform 1–63 | Portal selection, active accounts, schools, groups, trials, users, shows, media, QR codes, scheduling, stream setup, invitations, staged imports, reports, staff permissions |
| Platform 64–94 | Job and video descriptions, restrictions, stages, eligibility, assessments, interviews, invitations, show approval, staff |
| Platform 95–116 | Applications, practice, drives, AI interviews, alumni, profile, documents, video recording, projects, Resume Lab |
| Platform 117–141 | School administration, departments, faculty, campus shows, student invitations, drives, offers and moderation |
| Platform 142–156 | Group schools, regional permissions, group staff and school invitations |
| Platform 157–167 | Advertiser workspace, plan, payment and creative review |
| Platform 168–181 | Alumni navigation, account activation, show availability, imports, reporting and invitation troubleshooting |
| Alumni 1–13 | College alumni roster, events, request types, confirmation, mentoring and referral monitoring |
| Alumni 14–30 | Member access, profile, directory, membership, volunteering, mentoring, referrals, events, jobs, stories, preferences and onboarding |

## Maintenance

- Write the smallest complete procedure, including any prerequisites, review step and expected result. Avoid copying sample data or making promises about current account status.
- Concepts within an array must all match. Alternatives within each expression use the vertical bar. The suppress map removes overlapping general answers when a more specific workflow applies.
- Add realistic paraphrases to `frontend/tests/operations.json`. This is a test fixture. The application does not read these questions.
- Run `python -m pytest tests/test_operations.py tests/test_manual.py` and the frontend Playwright operations and manual suites against a demo build. Validate role changes and verify the answer itself, since a matching phrase alone cannot establish accuracy.

The public widget uses local matching. The server also supports vector retrieval. Neither reads a signed-in visitor’s account. The tests sample English workflows. They do not certify all paraphrases, screenshot-only controls, translations or changes since the October 2026 editions.
