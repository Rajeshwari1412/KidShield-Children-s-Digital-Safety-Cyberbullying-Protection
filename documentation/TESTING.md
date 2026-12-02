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
- **Result**: **5 passed** (`3.01s`).
- Held-out synthetic evaluation (`ml-engine/saved_models/evaluation_report.json`, 170 train / 49 test samples):
  - Active model: `tfidf_logreg_v1`
  - Macro Precision: `0.8182`, Macro Recall: `0.7667`, Macro F1: `0.7673`
  - False Positive Rate: `0.10`, False Negative Rate: `0.1026`, Benign-Context FPR: `0.0`
  - *Note*: Trained on a curated synthetic development dataset; metrics reflect held-out synthetic performance, not real-world production accuracy.

### 2.2 Frontend TypeScript Build & Vitest (`frontend/`)
- `npm run build` (`tsc -b && vite build`): **Passed** (2082 modules bundled, 0 TypeScript errors).
- `npm test` (`vitest run` on `src/test/App.test.tsx`): **7 passed / 7 total** (`1.99s` test execution).

### 2.3 Backend Pytest Suite (`backend/tests`) & Environment Note
- **Important Environment Observation**: Inside the restricted Windows sandbox used during development, `starlette.testclient.TestClient` initializes an `anyio` blocking portal whose Windows `ProactorEventLoop` calls `socket.socketpair()` (`accept()` on loopback), which blocks inside the AppContainer sandbox when loopback sockets are restricted.
- Therefore, `backend/tests` (11 tests across 5 files) could not complete inside the restricted sandbox and **must be executed in a standard local/CI terminal** (outside the sandbox) with:
  ```powershell
  .\.venv\Scripts\python.exe -m pytest backend\tests -v
  ```
- Similarly, Playwright E2E tests (`npm run test:e2e`) require running backend + frontend servers locally outside the sandbox.
