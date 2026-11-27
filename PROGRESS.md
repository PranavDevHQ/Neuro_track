# NeuroTrack — Build & Verification Progress

- **Repository**: `https://github.com/PranavDevHQ/Neuro_track.git`
- **Branch**: `backend-and-frontend`

## What Works
- **Backend (`/backend`)**:
  - FastAPI application (`app/main.py`) with `GET /health`, `POST /auth/login`, `GET /businesses`, `GET /businesses/{id}/explain`, `POST /whatif`, `POST /allocate`, `POST /decisions`, `GET /decisions`, and `GET /model-info`.
  - Configuration via environment variables (`DATABASE_URL`, `JWT_SECRET`, `CORS_ORIGINS`) with SQLite local fallback and PostgreSQL (`psycopg`) support.
  - SQLAlchemy models (`users`, `businesses`, `predictions`, `allocations`, `decisions`) + Alembic initial migration (`0001_initial`).
  - Idempotent `seed.py` importing all 8,000 rows from `2_model/outputs/neurotrack_dataset.csv` and creating demo user `analyst@neurotrack.demo` (`bcrypt`-hashed password).
  - Reuses the exact XGBoost + TreeSHAP + 0/1 knapsack DP + naive baseline logic from `2_model/` without altering the math.
- **Frontend (`/frontend`)**:
  - React + TypeScript + Vite + `react-router-dom` with `/api` dev proxy and `VITE_API_URL` support.
  - Pages verified end-to-end in the browser: Login, Portfolio (sortable/filterable table), Case Detail (SHAP risk drivers + live What-If sliders), Allocation (side-by-side Naive vs 0/1 Knapsack comparison + Approve/Override), and Decision Log.
  - Minimal calm design with dark green accent (`#1B5E3F`), `IBM Plex Sans`, 180ms fade transitions, no gradients/emojis, and required footer disclaimer.
- **Deployment Prep**:
  - `backend/Dockerfile`, `backend/start.sh` (runs `alembic upgrade head`, `python seed.py`, then `uvicorn`), `render.yaml`, `frontend/vercel.json`, and `DEPLOY.md`.
  - `npm run build` (`tsc && vite build`) passes cleanly.

## Issues Encountered & Resolved
- **macOS OpenMP runtime for XGBoost**: `seed.py` initially failed to load `libxgboost.dylib` (`libomp.dylib` missing); resolved by installing `libomp` via Homebrew (`brew install libomp`). (`backend/Dockerfile` installs `libgomp1` for Linux.)
- **TypeScript `import.meta.env` typing**: `npm run build` initially failed on `TS2339`; resolved by adding `frontend/src/vite-env.d.ts`.

## Known Limitations (Preserved from `2_model/`)
- Synthetic dataset generated from a latent health variable; no temporal validation split.
- Recovery probability (`clip(0.85 - 0.5*risk_score + 0.15*max(cash_flow_to_debt, 0), 0.05, 0.95)`) is an assumed formula, not learned from historical recovery outcomes.
- `2_model/train_models.py` selects Logistic Regression by F1 (0.889), whereas `explainability.py` and `allocation_optimizer.py` use XGBoost (F1 0.880) with TreeSHAP; the backend preserves XGBoost + TreeSHAP.
- 0/1 knapsack DP rounds `requested_capital_lakhs` to 0.5L increments (`scale=2`).

## What Is Left
- Create a free Neon or Supabase PostgreSQL database and deploy `backend/` to Render and `frontend/` to Vercel following `DEPLOY.md`.
- Docker daemon was not running on this Mac, so `docker build` was not executed locally (will be built by Render on deploy).

## Exact Local Run Commands

### Backend
```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/alembic upgrade head
.venv/bin/python seed.py
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173` and sign in with `analyst@neurotrack.demo` / `neurotrack-demo`.
