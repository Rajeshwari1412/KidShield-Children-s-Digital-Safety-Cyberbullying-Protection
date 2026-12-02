# Software Requirements Specification (SRS) — KidShield

## 1. Purpose & Scope
**KidShield** is an AI-assisted **Universal Digital Safety & Cyber Threat Protection Platform** supporting children (`7–12`), teenagers (`13–17`), young adults (`18–25`), adults (`26–59`), senior citizens (`60+`), parents/guardians, teachers/educators, and working professionals.

KidShield operates strictly on **user-initiated submissions** (text, URLs, assistant questions, and voluntary safety reports). It never performs covert device monitoring, keystroke logging, background chat interception, or social media scraping.

---

## 2. Target Users & Roles (RBAC)

| Role / Segment | Description | Primary Capabilities | Access Restrictions |
| --- | --- | --- | --- |
| `child` / `teen` | Minor users (`7–12`, `13–17`) | Child/Universal safety hub, AI Assistant, text & URL checks, safety reporting, 14 lessons/quizzes, pending guardian link approval | Cannot view other users' records or adult/admin views |
| `young_adult` / `adult` / `senior` / `professional` | Adult & senior users (`18–25`, `26–59`, `60+`) | Personalized Universal Dashboard, AI Safety Assistant, scam/UPI/job/impersonation/link checks, Senior Readable Mode, incident reporting, 14 lessons | Strictly private to the user; cannot view minors or other users |
| `parent` | Verified parent or legal guardian | Request/verify child link, view privacy-minimized child safety trends & category counts, review consent-approved reports, manage alerts | Access limited to verified linked minors; raw chat text is never exposed |
| `teacher` | Authorized educator / counselor | View assigned student groups, review/update status of reports from assigned students, access educator resources | Strictly scoped to active `TeacherAssignment` records authorized by an admin |
| `admin` | School/platform administrator | User activation/role governance, school & teacher-assignment management, aggregated analytics, ML evaluation metrics, retention purge, audit logs | No access to raw transient checks; admin actions are audit-logged |

---

## 3. Functional Requirements

### FR-1: Authentication & Session Security
- Registration for `child`, `parent`, and `teacher` roles with mandatory privacy notice acceptance (`privacy_accepted=true`), Argon2id password hashing, and password strength validation.
- JWT access tokens (`30 min` default) and rotating refresh tokens (`7 days` default) backed by `user_sessions`.
- Logout (session revocation), password change, password reset (`password_reset_tokens`), account deactivation, and privacy-preserving account deletion (`DELETE /api/v1/auth/me`).

### FR-2: Child Safety Dashboard & Tools
- Calm, supportive UI with age-appropriate language and no blame or frightening warnings.
- Quick navigation to Message Safety Check, Link Safety Checker, Safety Reporting, Digital Safety Lessons, Privacy & Pending Guardian Requests, and Trusted Adult Help.

### FR-3: AI Cyberbullying & Universal Cyber-Threat Detection (`ml-engine`)
- 15-category classification: `safe_benign`, `insults_name_calling`, `harassment`, `threatening_language`, `repeated_targeted_abuse`, `discriminatory_hateful`, `emotional_intimidation`, `manipulative_communication`, `unsafe_pii_request`, `online_scam`, `fake_job_internship`, `upi_payment_fraud`, `otp_account_security`, `identity_theft_impersonation`, `social_engineering`.
- Pipeline: validation → credential redaction (`redact_sensitive_tokens`) & de-obfuscation → TF-IDF (word + char n-grams) + 17 lexical signals → calibrated classification → safeguarding pattern checks & benign-context awareness → risk scoring → age-tiered explanation (`7_12`, `13_17`, `18_25`, `26_59`, `60_plus`).
- Interactive AI Safety Assistant (`POST /api/v1/assistant/ask`) combining NLP classification, embedded URL inspection, credential redaction, and threat playbooks.
- Uncertainty handling: low-confidence predictions are flagged `is_uncertain=true`; low confidence is never treated as proof of safety.
- High-risk and uncertain non-benign detections surface `requires_human_review=true` and non-retaliatory action steps.

### FR-4: Age-Tiered Explanations
- Distinct calm, supportive templates for `7_10`, `11_13`, `14_17`, and `adult`.
- Never blames the child or generates retaliatory responses.

### FR-5: SSRF-Hardened URL & Phishing Analysis
- Checks scheme allowlist (`http`, `https` only), embedded `@` userinfo, private/loopback/link-local/cloud-metadata IPs and hostnames, punycode (`xn--`), excessive subdomains, high-risk TLDs, brand lookalikes (homoglyph + Levenshtein), and phishing keywords.
- Optional live `HEAD` inspection (`URL_ENABLE_LIVE_HEAD_CHECK`, off by default) validates DNS public IPs before connecting, disables redirects, enforces strict timeouts, and checks redirect targets.
- Strips query parameters before storage (`sanitized_path_summary`) and never claims HTTPS means safe. When unverified, explicitly classifies as `unknown`.

### FR-6: Child Safety Reporting & Attachments
- Categories: `cyberbullying`, `threatening_messages`, `suspicious_links`, `online_harassment`, `personal_info_request`, `other`.
- Generates unique reference numbers (`KS-YYYYMMDD-XXXXXX`), supports optional description and optional evidence attachment (`PNG`, `JPG`, `WEBP`, `PDF`, `TXT` up to 5 MB with extension, MIME, and magic-byte validation).
- Authorized download access restricted to reporter, verified guardian (subject to `report_evidence_retention` consent), assigned teacher, or admin.

### FR-7: Parent, Teacher, and Admin Dashboards
- **Parent**: linked child summary cards, 7-day check/concern trends, category breakdown, repeated-concern indicator (`>= 3` medium+ checks in 7 days), alert history with acknowledge/escalate/resolve actions, guardian linking (`POST /parent/link/request`, `POST /parent/link/verify`), consent & retention settings.
- **Teacher**: assigned student groups, student report counts, report status workflow (`submitted` → `under_review` → `action_taken` → `resolved` → `archived`), educational resources.
- **Admin**: system health, aggregated user/report/analysis breakdowns, active ML model evaluation metrics & comparison, school CRUD, teacher-student assignment governance, user activation/role controls, and audit log viewer.

### FR-8: Digital Safety Education
- 8 published safety modules covering cyberbullying, scams, suspicious links, passwords/OTPs, personal information, safe communication, reporting, and trusted adults, with interactive quizzes and score persistence (`quiz_results`).

---

## 4. Non-Functional Requirements
- **Privacy & Data Minimization**: Transient text analysis; only `SHA-256` hash, category, risk level, confidence, and indicator tags are persisted in `safety_analysis`.
- **Security**: Argon2id hashing, parameterized SQLAlchemy queries, CORS allowlist, security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`), SlowAPI rate limiting, and audit logging with masked IPs.
- **Availability & Maintainability**: Modular React + FastAPI + standalone `ml-engine` packages with Docker Compose and Alembic migrations.
- **Accessibility & Responsiveness**: Responsive Tailwind layouts (`360px` mobile to `1440px` desktop), semantic landmarks, accessible color contrast, and clear status badges.

---

## 5. Confirmed Technology Stack

| Layer | Technology & Verified Version |
| --- | --- |
| Frontend | React `18.3.1`, TypeScript `5.7.3`, Vite `6.0.11`, Tailwind CSS `3.4.17`, React Router `6.28.1`, Axios `1.7.9`, Recharts `2.15.0`, Lucide React `0.474.0` |
| Backend | Python `3.12`, FastAPI `0.115.6`, Pydantic `2.10.4`, Pydantic Settings `2.7.1`, SQLAlchemy `2.0.37`, Alembic `1.14.1`, SlowAPI `0.1.9`, HTTPX `0.28.1` |
| Auth & Crypto | `PyJWT 2.10.1`, `argon2-cffi 23.1.0` |
| Database | PostgreSQL (`psycopg 3.2.4`) in production; SQLite fallback for isolated local/CI unit tests |
| ML & NLP | `scikit-learn 1.6.1`, `numpy 2.2.2`, `pandas 2.2.3`, `joblib 1.4.2` (optional `transformers` / `torch` comparison track) |
| Testing | `pytest 8.3.4`, `pytest-asyncio 0.25.2`, `vitest 2.1.8`, `@testing-library/react 16.2.0`, `@playwright/test 1.50.1` |
| Deployment | Docker / Docker Compose, Vercel (frontend), Render (backend), Managed PostgreSQL |
