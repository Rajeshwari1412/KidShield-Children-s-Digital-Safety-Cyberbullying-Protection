# System Architecture — KidShield

## 1. Architectural Overview
KidShield uses a three-tier modular architecture separating presentation (`frontend`), API & safeguarding enforcement (`backend`), relational persistence (`PostgreSQL` via SQLAlchemy + Alembic), and natural-language safety inference (`ml-engine`).

```mermaid
flowchart LR
    U["Users: Child / Parent / Teacher / Admin"] --> FE["React + TypeScript SPA (Vite / Tailwind / Recharts)"]
    FE -->|"HTTPS REST + JWT Bearer"| API["FastAPI Backend (/api/v1)"]
    API --> AUTH["RBAC, Guardian Link & Teacher Scope Guards"]
    API --> ML["ML Engine (Preprocessing -> TF-IDF -> Classifier -> Explainer)"]
    API --> URL["SSRF-Hardened URL Analyzer"]
    API --> DB[("PostgreSQL / SQLite Dev")]
    API --> FS["Validated Attachment Storage (UUID keys, Magic-Byte Check)"]
```

## 2. Core Data Flows

### 2.1 Text Safety Analysis Flow (Privacy-Minimized)
```mermaid
sequenceDiagram
    participant C as Child User
    participant FE as React SPA
    participant API as FastAPI /analyze/text
    participant ML as ml-engine SafetyPredictor
    participant DB as Database
    participant AL as Alert Service

    C->>FE: Submits message text
    FE->>API: POST /api/v1/analyze/text
    API->>ML: predict(text, age_group)
    ML-->>API: category, risk_level, confidence, explanation, actions
    API->>DB: Save SHA-256 hash + category + risk metadata (NO raw text)
    API->>AL: Check verified guardian + alert_sharing consent + threshold
    AL->>DB: Create minimized SafetyAlert (if >= min_alert_level)
    API-->>FE: Structured explanation & calm action guidance
```

### 2.2 Safety Report & Incident Review Flow
1. Child submits report (`POST /api/v1/reports`) with category, severity, optional description, and optional file attachment.
2. Backend validates file extension, MIME type, size (`<= 5 MB`), and binary magic header, stores file under a UUID key, and issues a reference number (`KS-YYYYMMDD-XXXXXX`).
3. Verified guardians (with `report_evidence_retention` consent) and explicitly assigned teachers (`TeacherAssignment`) can view the report; teachers/admins can update status (`under_review`, `action_taken`, `resolved`, `archived`), generating a `human_reviewed` update alert for verified guardians.

## 3. Module Map

| Directory | Responsibility |
| --- | --- |
| `frontend/src/pages/` | 18 role-tailored & public views (Landing, About, Auth, Child tools, Learning, Parent/Teacher/Admin dashboards, Profile, Privacy, Help, Error) |
| `frontend/src/components/` | `ProtectedRoute`, `RiskBadge`, reusable UI & charts |
| `frontend/src/services/api.ts` | Axios client with automatic JWT access-token attachment and single-flight refresh rotation |
| `backend/app/api/v1/` | Versioned REST endpoints (`auth`, `analyze`, `reports`, `learning`, `parent`, `teacher`, `privacy`, `admin`) |
| `backend/app/security/` | Argon2id password hashing, JWT tokens, RBAC dependencies, masked-IP audit logging |
| `backend/app/services/` | ML bridge, SSRF-hardened URL analyzer, consent-aware alert dispatcher |
| `ml-engine/` | Synthetic dataset builder, de-obfuscation preprocessor, TF-IDF + structural feature extractor, training/evaluation comparator, age-tiered explainer |
