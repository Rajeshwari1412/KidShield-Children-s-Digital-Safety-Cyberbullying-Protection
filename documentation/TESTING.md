# Testing & Quality Assurance Report — KidShield

## 1. Test Suites Included

| Suite | Location | Scope |
| --- | --- | --- |
| ML Engine Unit & Context Tests | `ml-engine/tests/test_ml_engine.py` | Preprocessor validation & de-obfuscation, stratified train/eval metrics, canonical threat detection, age-tiered explanations, benign educational/joke context false-positive guard, PII & secrecy manipulation detection |
| Frontend Unit & Integration Tests (Vitest + RTL) | `frontend/src/test/App.test.tsx` | Landing render, registration validation, unauthenticated redirect, RBAC route isolation, text analyzer flow, URL checker flow, safety report submission |
| Backend API & Security Tests (Pytest) | `backend/tests/test_auth_rbac.py`, `test_analysis_url.py`, `test_reports_alerts.py`, `test_dashboards_privacy.py`, `test_security.py` | Auth/JWT rotation/reset/deletion, data minimization, SSRF & query stripping, guardian consent & teacher scoping, upload magic-byte validation, IDOR & SQLi rejection |
| End-to-End Browser Tests (Playwright) | `frontend/e2e/kidshield.spec.ts` | Registration → Child dashboard → Text analyzer → URL checker → Report submission |
| Postman Collection | `documentation/KidShield.postman_collection.json` | Manual/CI REST verification across auth, analyze, reports, learning, and privacy endpoints |

---

## 2. Observed Execution Results

### 2.1 ML Engine (`pytest ml-engine\tests -v`)
- **Result**: **6 passed / 6 total**.
- Held-out 15-category synthetic evaluation (`ml-engine/saved_models/evaluation_report.json`, 234 train / 67 test samples):
  - Active model: `tfidf_logreg_v1`
  - Macro Precision: `0.7785`, Macro Recall: `0.76`, Macro F1: `0.7353`
  - False Positive Rate: `0.2`, False Negative Rate: `0.0175`, Benign-Context FPR: `0.2`
  - *Note*: Trained on a curated synthetic development dataset; metrics reflect held-out synthetic performance, not real-world production accuracy.

### 2.2 Frontend TypeScript Build & Vitest (`frontend/`)
- `npm run build` (`tsc -b && vite build`): **Passed** (2,084 modules bundled, 0 TypeScript errors).
- `npm test` (`vitest run` on `src/test/App.test.tsx`): **12 passed / 12 total** (landing, registration validation, auth redirect, RBAC route isolation, text analyzer, URL checker, safety report submission, parent/teacher/admin dashboards, senior universal dashboard + readable mode toggle, and AI Safety Assistant Q&A).

### 2.3 Backend Pytest Suite (`backend/tests`)
- `.\.venv\Scripts\python.exe -m pytest backend\tests ml-engine\tests -v`: **13 passed / 13 total** (`6.85s` — 7 backend integration/security/universal tests + 6 ML engine tests).
- Verified behaviors:
  - Registration, Argon2id hashing, JWT refresh rotation, logout revocation, password reset, and account deletion (PII anonymization, guardian/teacher link revocation, and attachment cleanup).
  - Data minimization (`safety_analysis` stores `SHA-256` hash + metadata only, never raw child text).
  - SSRF protection blocking `localhost`, RFC1918, cloud metadata (`169.254.169.254`), IPv4-mapped IPv6 (`::ffff:127.0.0.1`, `::ffff:169.254.169.254`), decimal/hex IP literals (`2130706433`), unsafe schemes, and query-parameter stripping.
  - Guardian verification, `alert_sharing` & `report_evidence_retention` consent enforcement, teacher assignment scoping, duplicate assignment conflict handling, admin self-deactivation prevention, `weekly_trend` / `monthly_trend` analytics, and `/admin/retention/purge`.
  - Malicious upload rejection (`.exe`, spoofed PNG magic bytes), IDOR protection, security headers, and SQLi resistance.
- *Environment Note*: On Windows, `starlette.testclient.TestClient` creates an `asyncio` self-pipe via `socket.socketpair()`, which requires running outside restricted sandboxes (or in standard local/CI terminals). Playwright E2E (`npm run test:e2e`) likewise requires live local backend and frontend servers.
