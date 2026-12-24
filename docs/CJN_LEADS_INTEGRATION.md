# CJN Official Leads API Integration Guide

## 1. Environment Configuration (Strict DEV / TEST Allowlist)
- **Allowed environments ONLY**:
  - `DEV` (default): `https://devnextjs.cjnnow.com/api/leads`
  - `TEST`: `https://testnextjs.cjnnow.com/api/leads`
- **Production URLs are strictly blocked** in `backend/app/marketing/cjn_leads.py` (`ALLOWED_CJN_LEADS_URLS`).
- To switch between `DEV` and `TEST`, set `CJN_LEADS_ENV=DEV` or `CJN_LEADS_ENV=TEST` in `.env` (see `.env.example`) and restart the FastAPI backend.

## 2. Testing from Swagger (`/docs`)
1. Open `http://127.0.0.1:8001/docs` (or `http://127.0.0.1:8000/docs`).
2. Expand **`POST /api/lead`** → **Try it out**.
3. Use the pre-filled Swagger example (or test `leadType`: `employer`, `college`, `sponsor`, `intern`, `general` with `"source": "chatbot"`, `"consent": true`).
4. Confirm response is HTTP `200` with `"official_ok": true` and `"status": "accepted"`.

## 3. Testing from the Chatbot Widget
1. Open `http://127.0.0.1:5173/`.
2. Click **"Ask the CJN team"** (or any enquiry CTA) to open `LeadModal`.
3. Fill **Full Name**, **Email Address**, select **Enquiry Type** (`Employer`, `College / TPO`, `Sponsor`, `Internship Applicant`, or `General Student Enquiry`), check DPDP consent, and click **Submit Request**.

## 4. Verifying Leads in CJN Admin
1. Log in to the CJN Admin panel for your target environment (`DEV` or `TEST`).
2. Navigate to **Reports → Leads**.
3. Filter **Source** by **`Chatbot`** and **Type** by `employer`, `college`, `sponsor`, `intern`, or `general`.
