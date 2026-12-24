# Answering questions from CJN manuals

The widget and FastAPI use the same reviewed public passages in `frontend/src/manual.json`. Docker copies this file into the API image. Page references are PDF page numbers.

| Key | Document | Public coverage |
| --- | --- | --- |
| P | CJN Platform Operations Manual, v1.0, 2 October 2026 | Portal selection, job shows, dashboard metrics, employer hiring, applicant tools, campus drives, college records, group administration, advertising, alumni and troubleshooting |
| A | CJN Alumni Operations Manual, v4.0, October 2026 | Alumni membership, visibility, events, directory, mentoring, referrals, jobs and placement team workflows |

Only visitor-facing facts and navigation are included. Never ship the source PDFs, screenshots, login examples, private contact details, administrative access instructions, or example account totals. Screenshots on P65 and P96 establish the dashboard fields. Counts vary per account. Public homepage counters are illustrative. The assistant cannot read private dashboards. A26 covers the alumni job form. P66–71 covers a separate employer flow.

## How answers are selected

1. Safety checks and existing roadmap handling take precedence in the browser. FastAPI checks guardrails and the retrieval switch before consulting the guide.
2. Normalization expands common aliases. Concept groups require a combination of terms. Role filters separate a person seeking work from an organization hiring. Guidance uses recent user turns and the skills in the current request. Generated suggestions are examples, not certified curriculum or a prediction of employability.
3. The public build scores overlapping distinctive words by inverse document frequency. It requires at least three matches and a margin over the next passage. FastAPI also checks its flagship answers and can use MiniLM sentence embeddings for paraphrases with supporting terms. Manual vectors are cached in process. Other queries continue through the existing hybrid retrieval and guarded generation pipeline.
4. The widget shows portal actions and keeps page references out of chat replies. The demo runs locally in the browser without sending messages to an LLM. Browser-resolved content does not enter FastAPI history. The two paths can differ on ambiguous prompts. Most manual content is English. Selected student, employer and reporting instructions also have Hindi and Marathi versions.

## Maintenance

Review the applicable PDF pages before changing a passage. Give each record a unique ID, audience, page references, short heading, action steps and concept groups. Each group is a regular expression supported by both Python and JavaScript. Keep aliases literal, avoid nested quantifiers and test both matches and counterexamples. Review the role exclusions and URLs. Rebuild both frontends and restart the API after edits. The manual index rebuilds on process startup and first semantic use. It does not require a Chroma migration.

Run `python -m pytest tests/test_manual.py -q` with the configured test database and cached MiniLM model. From frontend run `npm test -- manual.spec coverage.spec`. The optional DEMO_URL variable selects a running static site root ending in a slash. Tests cover role changes, follow-up questions, dashboard claims, translations and portal links. Do not infer current prices, availability, live totals or placement guarantees from these tests.
