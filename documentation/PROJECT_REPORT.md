# KidShield — Complete Project Documentation Package

## 1. Abstract
KidShield is a full-stack, privacy-preserving digital safety and cyberbullying protection platform built for children (`7–17`), parents/guardians, teachers, and school administrators. It pairs an explainable NLP text classifier and an SSRF-hardened URL inspector with calm age-tiered safety explanations, voluntary reporting with validated evidence handling, consent-controlled guardian alerts, and strictly scoped educator incident workflows.

## 2. Introduction
Young internet users increasingly encounter cyberbullying, threats, phishing links, manipulation, and requests for personal information across gaming chats, social apps, and messaging platforms. KidShield provides a non-surveillance, child-first safety companion that explains risks clearly and connects minors with trusted adults without blame or invasive monitoring.

## 3. Problem Statement
Children often struggle to recognize subtle manipulation, phishing lookalikes, or escalating intimidation online and may hesitate to ask for help when warnings feel punitive or frightening. Meanwhile, guardians and educators lack early, structured visibility that respects a child's privacy rather than exposing every private conversation.

## 4. Objectives
1. Detect potentially harmful communication categories via an NLP classification and pattern-safeguarding pipeline.
2. Inspect suspicious URLs for lookalikes, unsafe schemes, IP links, and phishing patterns without opening them or introducing SSRF risks.
3. Translate predictions into calm, age-appropriate explanations and non-retaliatory action steps.
4. Provide voluntary safety reporting with reference numbers and validated attachments.
5. Deliver role-separated Parent, Teacher, and Admin dashboards with consent-based data minimization.
6. Teach safe digital habits through interactive lessons and quizzes.

## 5. Existing System & Limitations
Traditional parental-control tools frequently rely on opaque keyword blocking or invasive background monitoring (keystroke capture, full message interception), eroding trust with young users while still failing to explain *why* an interaction is risky or distinguish harmless educational/playful context from genuine threats.

## 6. Proposed System
KidShield processes only content explicitly submitted by authorized users. Raw text checked in the Message Safety Analyzer is processed transiently in memory and never persisted in analytics tables; only minimized hashes, risk categories, confidence scores, and indicator tags are saved unless a user deliberately submits a safety report.

## 7. Literature Survey & Technical Foundations
- **TF-IDF + Linear/Logistic Models**: Well-established interpretable baselines for short-text toxicity and harassment classification using combined word and character n-grams (`scikit-learn`).
- **Explainable AI & Age-Appropriate Risk Communication**: Template-based explanation generation tailored to developmental stages (`7–10`, `11–13`, `14–17`, `adult`) avoids false certainty and non-retaliatory advice.
- **SSRF & Phishing URL Heuristics**: Defense-in-depth URL parsing, RFC1918/link-local/metadata IP blocking, homoglyph normalization, and edit-distance brand matching (OWASP SSRF Prevention Cheat Sheet).
- *Note*: No fabricated bibliographic citations or external benchmark accuracy numbers are claimed; all ML numbers reported in Section 19 come exclusively from KidShield's held-out synthetic evaluation run.

## 8. Feasibility Study
- **Technical**: Built on mature open-source tooling (React 18, TypeScript, FastAPI, SQLAlchemy 2.0, PostgreSQL, Scikit-learn).
- **Operational**: Clear role separation (`child`, `parent`, `teacher`, `admin`), idempotent seed data, and Docker/Render/Vercel deployment manifests minimize setup friction.
- **Legal/Safeguarding**: Privacy-by-design data minimization and consent records support alignment with child-data principles (such as India's DPDPA 2023), subject to formal legal review before school rollout.

## 9. Requirements Specification
See [SRS.md](SRS.md) for complete functional requirements (`FR-1` to `FR-8`), non-functional requirements, RBAC matrix, and confirmed dependency versions.

## 10. System Architecture
See [ARCHITECTURE.md](ARCHITECTURE.md) for the three-tier component diagram and module breakdown.

## 11. Data Flow Diagrams
See [ARCHITECTURE.md](ARCHITECTURE.md) Section 2 for the Privacy-Minimized Text Analysis sequence and Safety Report workflow.

## 12. Use Case Overview
- **Child**: Register/login, run text/URL safety checks, read age-tiered guidance, submit reports + evidence, complete 8 safety lessons/quizzes, approve/decline guardian link requests, manage personal consents.
- **Parent**: Request/verify child link, monitor 7-day trend & category charts, review/acknowledge/escalate/resolve alerts, configure thresholds and retention days.
- **Teacher**: View assigned students/groups, triage incident reports (`submitted` → `resolved`), access educator guides.
- **Admin**: Manage users/schools/teacher-student assignments, review ML metrics and aggregated stats, inspect audit logs, trigger retention purge.

## 13. ER Diagram
See [DATABASE.md](DATABASE.md) Section 1 for the full 17-table Mermaid ER diagram.

## 14. Database Design
See [DATABASE.md](DATABASE.md) Section 2 for table definitions, foreign keys, check constraints, and Alembic migration details (`c8d5fe5f2860_initial_schema.py`).

## 15. Module Descriptions
1. **Authentication & RBAC** (`backend/app/api/v1/auth.py`, `backend/app/security/`): Argon2id, JWT access + rotated refresh tokens, password reset, soft-anonymized deletion.
2. **Child Dashboard & Tools** (`ChildDashboard.tsx`, `TextAnalyzerPage.tsx`, `UrlCheckerPage.tsx`).
3. **AI Cyberbullying Engine** (`ml-engine/`): 9-category classification, uncertainty flags, context-aware safeguarding.
4. **Safety Explanations** (`ml-engine/explanation/explainer.py`): 4 age tiers, zero victim-blaming.
5. **URL & Phishing Inspector** (`backend/app/services/url_analyzer.py`).
6. **Safety Reporting** (`backend/app/api/v1/reports.py`, `SafetyReportPage.tsx`).
7. **Parent Dashboard & Alerts** (`ParentDashboard.tsx`, `ParentAlertHistoryPage.tsx`, `alert_service.py`).
8. **Teacher & Incident Management** (`TeacherDashboard.tsx`, `IncidentManagementPage.tsx`).
9. **Digital Safety Learning** (`LearningPage.tsx`, `backend/app/api/v1/learning.py`).
10. **Admin & Analytics** (`AdminDashboard.tsx`, `backend/app/api/v1/admin.py`).
11. **Privacy & Retention** (`PrivacySettingsPage.tsx`, `backend/app/api/v1/privacy.py`).

## 16. Algorithms & ML Methodology
- **Preprocessing (`text_cleaner.py`)**: Unicode normalization, whitespace cleanup, leetspeak/obfuscation normalization, PII signal extraction, benign context cue detection (jokes, class assignments, quotes, fiction).
- **Feature Extraction (`features.py`)**: Combined word TF-IDF `(1, 2)` + char-wb TF-IDF `(3, 5)` + structural features (uppercase ratio, exclamation count, PII flags, URL indicator).
- **Model Selection (`train_and_evaluate.py`)**: Stratified train/test split (`170` train / `49` test synthetic examples) comparing `LogisticRegression(class_weight="balanced")` vs `CalibratedClassifierCV(LinearSVC)` (with optional Hugging Face Transformer benchmark slot).

## 17. Implementation Details
- `frontend/`: React 18 + Vite + Tailwind CSS + Recharts + Axios with silent refresh-token interceptor.
- `backend/`: FastAPI 0.115.6 + SQLAlchemy 2.0.37 + SlowAPI rate limiting + security response headers.
- `deployment/`: Dockerfiles, `docker-compose.yml` (PostgreSQL 16 + FastAPI + Nginx), `render.yaml`, and `vercel.json`.

## 18. Screenshots
Screenshots of the running application can be captured locally after starting backend and frontend dev servers (`http://localhost:5173`) across Landing, Child Dashboard, Text Analyzer, URL Checker, Parent Dashboard, Teacher Dashboard, and Admin Dashboard views.

## 19. Testing & Results
See [TESTING.md](TESTING.md) for observed test outputs (`ml-engine` 5/5 passed, `frontend` build passed, `frontend` Vitest 7/7 passed) and instructions for running `backend/tests` and Playwright E2E outside the sandbox.

## 20. Security & Privacy Considerations
See [SECURITY.md](SECURITY.md) for data minimization, SSRF protections, upload magic-byte checks, RBAC enforcement, audit logging, and DPDPA 2023 / COPPA / GDPR-K legal review items.

## 21. Deployment Instructions
See [README.md](../README.md) for local Docker Compose, Render (backend + managed PostgreSQL), and Vercel (frontend) deployment instructions.

## 22. Limitations
- Current ML classifier is trained on a curated synthetic development dataset (`219` total samples: `170` train / `49` test) rather than large-scale real-world labeled child-safety corpora.
- Optional live URL `HEAD` checking is disabled by default (`URL_ENABLE_LIVE_HEAD_CHECK=false`) and optional external threat intelligence requires configuring `THREAT_INTEL_API_KEY`.
- Automated model predictions are probabilistic aids, never proof of intent or sole grounds for disciplinary action.

## 23. Future Enhancements
- Fine-tune and evaluate multilingual/Indian-language Transformer classifiers (`transformers` + `torch` track) on ethically sourced, IRB/safeguarding-approved datasets.
- Add verified email/SMS delivery adapters for guardian digest notifications and school SSO (SAML/OIDC).
- Schedule automated background retention purge workers (`cron` / Celery).

## 24. Conclusion
KidShield delivers a complete, security-hardened, and child-centered digital safety platform that balances explainable AI assistance with strict privacy minimization, guardian consent governance, and human-in-the-loop safeguarding.

## 25. References
1. FastAPI Documentation — https://fastapi.tiangolo.com/
2. SQLAlchemy 2.0 & Alembic Documentation — https://docs.sqlalchemy.org/
3. Scikit-learn User Guide (Text Feature Extraction & Calibration) — https://scikit-learn.org/
4. OWASP Server-Side Request Forgery (SSRF) Prevention Cheat Sheet — https://cheatsheetseries.owasp.org/
5. Digital Personal Data Protection Act, 2023 (India) — Ministry of Electronics and Information Technology (MeitY).
