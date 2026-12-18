# CJN discovery guide

The public site and the candidate dashboard show different parts of CJN. The review used the public HTML linked from the homepage and two user-supplied dashboard views. It did not sign in, submit forms, test OTPs, play broadcasts or verify vacancies. Login shells and the Live channel loader exposed little detail. The sitemap returned 404.

## Evidence and destinations

| Pages on https://cjnnow.com | What visitors can explore |
| --- | --- |
| /, /about, /live | Career programming, job videos, QR applications, AI video résumés and the live Guide. Avoid quoting homepage counters as current jobs. |
| /candidate-register, /candidate-login | Personal details, academics and skills. Use sign-in for private sections. Never ask for OTPs in chat. |
| /for-employers, /employer-register, /employer-login | Employer demos, video job descriptions, candidate profiles, assessments, campus and open hiring. |
| /for-colleges | Partnership call, placement dashboard, drives, employer roster and department videos. |
| /advertiser-register, /advertiser-login | Brand and contact registration. About describes self-service advertising and analytics. |
| /contact, /privacy, /terms, /cookie-policy, /delete-account | Official enquiries and data controls. Never initiate account deletion through a suggestion. |

The supplied candidate views show Browse Jobs, Practice, My Applications, My Drives, Interviews, AI Interview, Find a Mentor, Alumni Stories, Alumni Directory, Project Showcase, Volunteer for CJN, My Profile, My Projects, Resume & Docs, Resume Lab, Settings and View CJN TV. The two profile completion readings disagree. Do not infer account status, visibility multipliers or outcomes. Treat menu names as navigation evidence only.

## Maintenance

Edit frontend/src/trails.json for the English, Hindi and Marathi tips, action paths and related topics. Review destination changes against CJN before publishing. The browser handles these guided turns locally. The existing API continues to handle other English questions and has no access to the guided turns. The static demo uses its own copy of the same module and data. New Chat clears exploration history. No click tracking or personal dashboard access is required.
