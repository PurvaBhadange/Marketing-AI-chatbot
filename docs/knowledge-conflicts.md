# docs/knowledge-conflicts.md: Knowledge Conflict & Discrepancy Log

This document tracks all factual, structural, or mechanical conflicts identified between:
1. **Source PDFs** (`SmartCookie_Writeup_20251209_RK1.pdf`, `CJN_AI_WriteUp_20251209_RK2-1.pdf`)
2. **Live Websites** ([https://smartcookie.in/](https://smartcookie.in/), [https://cjnnow.com/](https://cjnnow.com/))

---

## Conflict Resolution Policy
- **Primary Rule**: When the PDF write-up and the live production website conflict, **LIVE_SITE wins**.
- **Vision vs Reality**: Statements in the PDF expressing future intent (e.g. "CJN will be a 24x7 channel...") are marked `status=VISION` and described by the bot as "planned" or "designed to", never as established facts.
- **Unverified Claims**: Any item not verifiable on live sites or flagged for verification is marked `status=NEEDS_PRODUCT_TEAM_VALIDATION`.

---

## Logged Conflicts & Discrepancies

| Conflict ID | Topic / Entity | PDF Source Statement | Live Site Observation | Resolution / Bot Behavior | Status |
|---|---|---|---|---|---|
| **CONF-001** | CJN Continuous TV Broadcast | "AI Driven 24x7 Continuous Job Network TV Channel" (modeled after CNN/QVC) | Live site provides video job shows, resume lab, and workshops, but no 24/7 linear broadcast stream is currently active. | Bot describes the 24x7 continuous TV channel as a **planned vision/concept**, focusing present capabilities on video job shows and interview prep. | RESOLVED (`status=VISION`) |
| **CONF-002** | Smart Cookie Points Redemption | PDF mentions redemption at movie theaters, beauty parlors, cafes, sports shops, and soft rewards (trophies, medals). | Live site emphasizes teacher-student rewards, institutional coupons, and academic recognition. | Present coupon redemption as supported by participating vendor partners and institutional sponsors; do not quote specific retail brand names as guaranteed. | RESOLVED (`status=NEEDS_PRODUCT_TEAM_VALIDATION`) |
| **CONF-003** | Illustrative Mock Screen Statistics | CJN mock TV screen shows "2000 openings, 3500 interviews, 1300 offered". | These figures appear on graphic design mockups on Page 2 and Page 3 of the PDF. | Figures are strictly classified as **visual mockups/illustrations**; the bot must NEVER state them as real operational statistics. | RESOLVED (Illustrations Only) |
