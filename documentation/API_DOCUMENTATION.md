# API Documentation — KidShield (`/api/v1`)

Base URL (local): `http://localhost:8000/api/v1`  
Health endpoint: `GET /health` → `{"status": "ok", "service": "kidshield-api"}`  
Authentication: Bearer JWT (`Authorization: Bearer <access_token>`).  
Postman Collection: [KidShield.postman_collection.json](KidShield.postman_collection.json)

---

## 1. Authentication & Account Lifecycle (`/auth`)
- `POST /auth/register` (`15/min`): Register `child`, `parent`, or `teacher` (requires `privacy_accepted: true` and password ≥ 8 chars with letters & digits).
- `POST /auth/login` (`15/min`): Returns `access_token`, `refresh_token`, and `user`.
- `POST /auth/refresh`: Rotates refresh token (`user_sessions`).
- `POST /auth/logout`: Revokes active session(s).
- `POST /auth/password-reset/request` (`10/min`): Creates hashed reset token (`reset_token_preview` returned only in `development`/`test`).
- `POST /auth/password-reset/confirm`: Resets password and revokes active sessions.
- `GET /auth/me` / `PATCH /auth/me`: Read or update profile (`full_name`, child `display_alias`, `age_group`).
- `POST /auth/change-password`: Verifies current password and updates hash.
- `POST /auth/me/deactivate` / `DELETE /auth/me`: Deactivates account or permanently anonymizes PII (`deleted_at`).

## 2. Safety Analysis, AI Assistant & Personalized Dashboard
- `POST /analyze/text` (`40/min`): Analyzes submitted text across 15 threat categories (`{text, age_group?}`). Persists only `SHA-256` hash + category + risk + indicators.
- `POST /analyze/url` (`40/min`): SSRF-hardened URL inspection (`{url}`) including banking/UPI/job lookalikes and URL shorteners. Strips query params before storing `url_analysis`.
- `GET /analyze/history`: Returns up to 15 recent minimized text & URL check summaries for the current user.
- `POST /assistant/ask` (`40/min`): AI Digital Safety Assistant (`{question, age_group?, context_type?}`). Automatically redacts inline OTPs/card/UPI handles, runs embedded URL checks, and logs only minimized `SafetyAssistantLog` metadata.
- `GET /dashboard/me`: Returns personalized headline, tips, 7-day check stats, category distribution, and lesson progress for the authenticated user's segment.

## 3. Safety Reports & Attachments (`/reports`)
- `POST /reports` (`20/min`, `multipart/form-data`): Fields: `category`, `severity_level`, `description?`, `attachment?` (`.png`, `.jpg`, `.jpeg`, `.webp`, `.pdf`, `.txt` ≤ 5 MB, magic-byte verified). Generates `KS-YYYYMMDD-XXXXXX`.
- `GET /reports`: Role-scoped list (reporter, verified guardian with consent, assigned teacher, or admin).
- `GET /reports/{report_id}/attachments/{attachment_id}`: Authorized attachment download (`X-Content-Type-Options: nosniff`).
- `PATCH /reports/{report_id}/status`: Teacher (assigned student) or Admin updates `status` and `review_notes`; emits `human_reviewed` alert to verified guardians.

## 4. Digital Safety Learning (`/learning`)
- `GET /learning/modules`: Returns published modules, quiz questions (without answer keys), and user's best score/completion status.
- `POST /learning/modules/{module_id}/quiz`: Submits `{answers: {question_id: option_index}}`, stores `QuizResult`, returns `score_percent`, `passed` (`>= 60%`), and per-question explanations.

## 5. Parent Dashboard & Alerts (`/parent`)
- `POST /parent/link/request`: Parent requests link to `child_email` (creates pending `ParentChildRelationship`).
- `POST /parent/link/verify`: Verifies link with code and creates default `guardian_linking` / `alert_sharing` consents.
- `GET /parent/dashboard`: Returns verified child summary cards (7-day check counts, category distribution, weekly trend, `repeated_concern_flag`) and recent reports.
- `GET /parent/alerts` / `PATCH /parent/alerts/{alert_id}`: View and update alert status (`acknowledged`, `escalated`, `resolved`).

## 6. Teacher Dashboard (`/teacher`)
- `GET /teacher/dashboard`: Returns assigned groups, student report counts, category/status breakdowns, 7-day `weekly_trend`, and educator resources strictly scoped to active `TeacherAssignment` rows.

## 7. Privacy & Consent (`/privacy`)
- `GET /privacy/pending-links` & `POST /privacy/pending-links/{rel_id}/respond?approve=true|false`: Child approval/rejection of guardian links.
- `GET /privacy/consents` & `PUT /privacy/consents`: View and toggle `guardian_linking`, `alert_sharing`, `report_evidence_retention`, `educational_cohort`.
- `GET /privacy/preferences` & `PUT /privacy/preferences`: Configure `in_app_enabled`, `email_digest_enabled`, `min_alert_level`, `data_retention_days` (`7–365`).
- `GET /privacy/export`: Export user's own profile, minimized check counts, and report references.

## 8. Admin Governance (`/admin`)
- `GET /admin/overview`: Aggregated user/report/analysis breakdowns, 7-day `weekly_trend`, 4-week `monthly_trend`, system health, and active ML evaluation metrics.
- `GET /admin/users` & `PATCH /admin/users/{user_id}`: Activate/deactivate users or update roles.
- `GET /admin/schools`, `POST /admin/schools`, `PATCH /admin/schools/{school_id}`: Manage schools.
- `GET /admin/assignments`, `POST /admin/assignments`, `PATCH /admin/assignments/{assignment_id}`: Authorize teacher-student scopes.
- `GET /admin/audit-logs`: View masked-IP security audit trail.
- `POST /admin/retention/purge`: Archive expired reports and delete expired attachment files.
