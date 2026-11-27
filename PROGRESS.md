# NeuroTrack — Build & Verification Progress

- **Repository**: `https://github.com/PranavDevHQ/Neuro_track.git`
- **Branch**: `backend-and-frontend`

## What Works
- **Backend (`/backend`)**:
  - FastAPI application (`app/main.py`) with `GET /health`, `POST /auth/login`, `GET /businesses`, `GET /businesses/{id}/explain`, `POST /whatif`, `POST /businesses/{id}/counterfactual`, `POST /allocate`, `POST /decisions`, `GET /decisions`, `GET /decisions/summary`, `GET /sentinel`, and `GET /model-info`.
  - Configuration via environment variables (`DATABASE_URL`, `JWT_SECRET`, `CORS_ORIGINS`) with SQLite local fallback and PostgreSQL (`psycopg`) support.
  - SQLAlchemy models (`users`, `businesses`, `predictions`, `allocations`, `decisions`) + Alembic migrations (`0001_initial`, `0002_decision_recommended_action`).
  - Idempotent `seed.py` importing all 8,000 rows from `2_model/outputs/neurotrack_dataset.csv` and creating demo user `analyst@neurotrack.demo` (`bcrypt`-hashed password).
  - Reuses the exact XGBoost + TreeSHAP + 0/1 knapsack DP + naive baseline logic from `2_model/` without altering the math.
  - Allocation handles edge cases cleanly (`budget <= 0` returns HTTP 400, `budget >= total_candidate_capital` funds all candidates without DP memory bloat, empty `businesses` table returns HTTP 400).
- **Frontend (`/frontend`)**:
  - React + TypeScript + Vite + `react-router-dom` with `/api` dev proxy (`vite.config.ts`) and `VITE_API_URL` support.
  - Pages verified: Login, Portfolio (sortable/filterable table + Sentinel quarterly timeline), Case Detail (SHAP risk drivers + live What-If sliders + Budget Court counterfactuals & error-cost sliders), Rank vs Allocate (side-by-side comparison + skipped/picked diff with reasons), Allocation (side-by-side Naive vs 0/1 Knapsack + Approve/Override), Decision Log (audit trail + override rate & top override reasons), and How It Differs (`/difference`).
  - Minimal calm design with dark green accent (`#1B5E3F`), `IBM Plex Sans`, 180ms fade transitions, no gradients/emojis, and required footer disclaimer.
- **Deployment Prep**:
  - `backend/Dockerfile`, `backend/start.sh`, `render.yaml`, `frontend/vercel.json`, `DEPLOY.md`, and `run_local.md`.

## Honest Scoring Comparison (Feature 4: 5-Fold Out-of-Fold + Label-Free Capital)
Switching from in-sample risk scores + label-leaked `requested_capital` (`1.3 if distress else 0.4`) to honest 5-fold out-of-fold risk scores + sector/size-only `requested_capital` reduced metrics as expected (without tuning to recover old numbers):

| Metric (8,000 SMEs, Budget = Rs 150L) | Old (In-Sample + Label-Leaked Capital) | New (5-Fold OOF + Sector/Size Capital) |
|---|---|---|
| Classification Accuracy | `0.9607` | `0.9064` |
| F1 Score | `0.9481` | `0.8763` |
| ROC-AUC | `0.9949` | `0.9722` |
| Flagged Candidates (`risk > 0.5`) | `3,014` | `3,017` |
| Naive Baseline Expected Value | `Rs 52.5L` | `Rs 52.5L` |
| 0/1 Knapsack Optimizer Expected Value | `Rs 97.5L` | `Rs 96.7L` |
| Optimization Uplift | `+85.6%` | `+84.1%` |

## Known Limitations (Preserved from `2_model/`)
- Synthetic dataset generated from a latent health variable; no temporal validation split.
- Recovery probability (`clip(0.85 - 0.5*risk_score + 0.15*max(cash_flow_to_debt, 0), 0.05, 0.95)`) is an assumed formula, not learned from historical recovery outcomes.
- `2_model/train_models.py` selects Logistic Regression by F1 (0.889), whereas `explainability.py` and `allocation_optimizer.py` use XGBoost (F1 0.880) with TreeSHAP; the backend preserves XGBoost + TreeSHAP.
- 0/1 knapsack DP rounds `requested_capital_lakhs` to 0.5L increments (`scale=2`).

## Dependencies Added
- Backend: `fastapi`, `uvicorn[standard]`, `sqlalchemy`, `alembic`, `psycopg[binary]`, `python-dotenv`, `PyJWT`, `bcrypt`, `numpy`, `pandas`, `scikit-learn`, `xgboost`, `shap`.
- Frontend: `react`, `react-dom`, `react-router-dom`, `typescript`, `vite`.

## What Is Left
- Provision a free Neon or Supabase PostgreSQL database and deploy `backend/` to Render and `frontend/` to Vercel following `DEPLOY.md`.

## Exact Local Run Commands
See `run_local.md`.
