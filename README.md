# KidShield – Universal Digital Safety & Cyber Threat Protection

KidShield is a full-stack, privacy-preserving digital safety platform for children (`7–12`), teenagers (`13–17`), young adults (`18–25`), adults (`26–59`), senior citizens (`60+`), parents/guardians, teachers, working professionals, and school administrators. It combines a 15-category explainable NLP threat detector, an interactive AI Digital Safety Assistant, an SSRF-hardened URL inspector, Senior/Accessible Readable Mode, voluntary incident reporting, consent-governed guardian alerts, 14 safety learning modules, and role-scoped dashboards.

## Architecture & Directory Structure
- `frontend/`: React 18 + TypeScript + Vite + Tailwind CSS + Recharts + Axios SPA (`18` pages, role-protected routes).
- `backend/`: FastAPI + SQLAlchemy 2.0 + Alembic + PostgreSQL/SQLite REST API (`/api/v1`) with Argon2id, JWT refresh rotation, SlowAPI rate limiting, and audit logs.
- `ml-engine/`: Preprocessing, TF-IDF + structural feature extraction, stratified model training/comparison (`LogisticRegression` vs calibrated `LinearSVC`), and age-tiered explanation engine.
- `documentation/`: [SRS](documentation/SRS.md), [Architecture](documentation/ARCHITECTURE.md), [Database Design](documentation/DATABASE.md), [API Docs](documentation/API_DOCUMENTATION.md), [Security & Privacy](documentation/SECURITY.md), [Testing Report](documentation/TESTING.md), [Full Project Report](documentation/PROJECT_REPORT.md), and [Postman Collection](documentation/KidShield.postman_collection.json).
- `deployment/`: `Dockerfile.backend`, `Dockerfile.frontend`, `docker-compose.yml`, `render.yaml`, and `vercel.json`.

---

## Local Development Setup

### 1. Environment Variables
Copy `.env.example` to `.env` at the project root and set a strong `JWT_SECRET_KEY`.

### 2. Backend & ML Engine (Python 3.12)
```powershell
python -m venv .venv
.\.venv\Scripts\pip.exe install -r backend\requirements.txt

# (Optional) Re-train & evaluate the NLP model
.\.venv\Scripts\python.exe ml-engine\training\train_and_evaluate.py

# Run database migrations & seed initial lessons/school/model version
cd backend
..\.venv\Scripts\alembic.exe upgrade head
..\.venv\Scripts\python.exe -m app.database.seed

# Start FastAPI backend on http://localhost:8000
..\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

### 3. Frontend (Node 20+)
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

---

## Running Automated Tests
```powershell
# ML engine unit & context tests
.\.venv\Scripts\python.exe -m pytest ml-engine\tests -v

# Backend API, RBAC, SSRF, upload & security tests (run in local terminal)
.\.venv\Scripts\python.exe -m pytest backend\tests -v

# Frontend TypeScript check, production build & Vitest unit tests
cd frontend
npm run build
npm test

# Playwright E2E tests (with backend + frontend running)
npm run test:e2e
```

---

## Production Deployment
- **Docker Compose (Full Stack + PostgreSQL 16)**:
  ```bash
  JWT_SECRET_KEY="$(openssl rand -hex 32)" docker compose -f deployment/docker-compose.yml up --build -d
  ```
- **Render (Backend + Managed PostgreSQL)**: Use `deployment/render.yaml`, configure `ALLOWED_ORIGINS` to your Vercel URL, and verify `/health`.
- **Vercel (Frontend)**: Set Root Directory to `frontend`, configure `VITE_API_BASE_URL` to your Render API URL (`https://<service>.onrender.com/api/v1`), and use `deployment/vercel.json`.
