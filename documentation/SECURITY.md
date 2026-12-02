# Security & Child Privacy Architecture — KidShield

## 1. Core Safeguarding Principles
1. **No Covert Surveillance**: KidShield never monitors devices in the background, captures keystrokes, intercepts private chats, or scrapes external platforms. Only content explicitly submitted by the user is processed.
2. **Data Minimization**: `POST /api/v1/analyze/text` processes message text transiently in memory and stores only a `SHA-256` hash, category, risk level, confidence, and indicator codes in `safety_analysis`. Raw URL query strings are stripped before persisting `url_analysis`.
3. **Consent-Driven Sharing**: Parent-child access requires explicit guardian link verification (`verification_code` or child approval). Alert delivery and report visibility respect `ConsentRecord` flags (`alert_sharing`, `report_evidence_retention`) and `NotificationPreference` thresholds.
4. **Scoped Educator Access**: Teachers only access reports for students explicitly linked through active `TeacherAssignment` records authorized by an administrator.
5. **Human-in-the-Loop Distinction**: Every alert carries `origin_type` (`ai_generated` vs `human_reviewed`). Low model confidence is never presented as proof of safety, and high-concern outputs require human review.

## 2. Technical Security Controls
- **Password & Token Security**: Argon2id hashing (`argon2-cffi`), JWT access tokens + rotated SHA-256-hashed refresh sessions (`user_sessions`), and password-strength validation.
- **SSRF Defense (`url_analyzer.py`)**: Blocks non-`http(s)` schemes, `@` userinfo, `localhost`, `.local`/`.internal`, RFC1918 private ranges, loopback, link-local (`169.254.169.254` metadata), and unsafe redirect targets; live `HEAD` inspection is disabled by default (`URL_ENABLE_LIVE_HEAD_CHECK=false`) and enforces DNS-to-public-IP validation, `verify=True`, `follow_redirects=False`, and `3.0s` timeout.
- **Attachment Safety (`reports.py`)**: Extension allowlist (`.png`, `.jpg`, `.jpeg`, `.webp`, `.pdf`, `.txt`), MIME allowlist, 5 MB cap, binary magic-byte header verification, UUID filenames with resolved path containment checks, and authenticated access-controlled downloads with `X-Content-Type-Options: nosniff`.
- **HTTP Hardening & Rate Limiting**: Strict CORS origin allowlist, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`, and SlowAPI per-route rate limits (`15/minute` auth, `40/minute` analyze, `20/minute` reports).
- **Auditability & Lifecycle**: Sensitive actions (`login_failed`, `consent_updated`, `admin_updated_user`, `account_deleted`, etc.) write to `audit_logs` with masked IP addresses. Users can export their summary (`GET /api/v1/privacy/export`), deactivate, or anonymize/delete their account (`DELETE /api/v1/auth/me`).

## 3. Jurisdictional & Legal Review Notes
This technical implementation provides privacy-by-design safeguards aligned with principles in India's Digital Personal Data Protection Act, 2023 (DPDPA — verifiable parental/guardian consent for processing children's personal data, purpose limitation, erasure/grievance workflows, and prohibition of detrimental tracking/behavioral monitoring of children) as well as international child-safety norms (COPPA / GDPR-K). **Automatic legal compliance is not claimed**; before production launch in any school or jurisdiction, legal counsel must review age-verification mechanisms, guardian identity verification strength, mandatory child-safeguarding escalation obligations, and data residency/retention schedules.
