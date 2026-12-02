# Database Design — KidShield

## 1. Relational Schema (18 Tables)
Managed via SQLAlchemy 2.0 ORM (`backend/app/models/`) and Alembic (`c8d5fe5f2860_initial_schema.py` → `d4a9b2e17c03_universal_safety_platform.py`).

```mermaid
erDiagram
    schools ||--o{ child_profiles : enrolls
    schools ||--o{ teacher_assignments : scopes
    schools ||--o{ safety_reports : receives
    users ||--o| child_profiles : has
    users ||--o{ user_sessions : owns
    users ||--o{ password_reset_tokens : requests
    users ||--o{ parent_child_relationships : participates
    users ||--o{ teacher_assignments : assigned
    users ||--o{ safety_analysis : runs
    model_versions ||--o{ safety_analysis : scores
    users ||--o{ url_analysis : runs
    users ||--o{ safety_reports : submits
    safety_reports ||--o{ report_attachments : stores
    users ||--o{ safety_alerts : receives
    learning_modules ||--o{ quiz_questions : contains
    learning_modules ||--o{ quiz_results : tracks
    users ||--o{ quiz_results : earns
    users ||--o{ consent_records : governs
    users ||--o| notification_preferences : configures
    users ||--o{ audit_logs : triggers
```

## 2. Table Summary & Safeguarding Constraints

| Table | Purpose | Key Constraints & Privacy Controls |
| --- | --- | --- |
| `users` | Accounts across all 9 roles/segments | `UNIQUE(email)`, `CHECK(role IN ('child','teen','young_adult','adult','senior','parent','teacher','professional','admin'))`, `age_group`, `user_segment`, `accessibility_mode`, Argon2id `password_hash`, `deleted_at` |
| `safety_assistant_logs` | Minimized AI Assistant Q&A log | Stores `input_hash` (SHA-256), `topic_category`, `risk_level`, `age_group`, `has_embedded_url`, `sensitive_redacted` — **no raw questions or OTPs** |
| `user_sessions` | Refresh-token session tracking | `UNIQUE(refresh_token_hash)`, `revoked_at`, `expires_at`, cascade delete |
| `password_reset_tokens` | Single-use opaque reset tokens | `UNIQUE(token_hash)`, `used_at`, `expires_at` |
| `schools` | Registered school entities | `UNIQUE(code)`, `is_active` |
| `child_profiles` | Age-group & display alias | `UNIQUE(user_id)`, `CHECK(age_group IN ('7_10','11_13','14_17'))`, `guardian_verified` |
| `parent_child_relationships` | Verified guardian links | `UNIQUE(parent_id, child_id)`, `CHECK(status IN ('pending','verified','revoked'))`, hashed verification code |
| `teacher_assignments` | Admin-authorized student groups | `UNIQUE(teacher_id, student_id, group_name)`, composite index `(teacher_id, is_active)` |
| `model_versions` | ML model registry & metrics | `UNIQUE(version_tag)`, `metrics_json` |
| `safety_analysis` | Minimized text check log | Stores `input_hash` (SHA-256), `predicted_category`, `risk_level`, `confidence_score`, `indicators_json` — **no raw text** |
| `url_analysis` | Sanitised URL check log | `sanitized_path_summary` (query params stripped), `CHECK(risk_classification IN ('low_risk','suspicious','high_risk','unknown'))` |
| `safety_reports` | Voluntary child safety reports | `UNIQUE(reference_number)`, `CHECK(status IN ('submitted','under_review','action_taken','resolved','archived'))`, `retention_expires_at` |
| `report_attachments` | Evidence file metadata | `UNIQUE(storage_key)`, `CHECK(byte_size > 0 AND byte_size <= 5242880)`, `sha256_checksum` |
| `safety_alerts` | Consent-filtered alerts | `CHECK(origin_type IN ('ai_generated','human_reviewed'))`, distinguishes AI warnings from human reviews |
| `learning_modules` | Safety curriculum | `UNIQUE(slug)`, `order_index` |
| `quiz_questions` | Module assessment items | `FK(module_id)` cascade delete |
| `quiz_results` | User quiz scores | `score_percent`, `passed`, `completed_at` |
| `consent_records` | Granular child/guardian consent | `CHECK(consent_type IN ('guardian_linking','alert_sharing','report_evidence_retention','educational_cohort'))` |
| `notification_preferences` | Alert thresholds & retention | `CHECK(data_retention_days >= 7 AND data_retention_days <= 365)` |
| `audit_logs` | Security & admin audit trail | Masked IP (`ip_address_masked`), `action`, `resource_type`, `metadata_json` |
