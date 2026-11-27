# Running NeuroTrack Locally

## 1. Backend (SQLite default, port 8000)

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/alembic upgrade head
.venv/bin/python seed.py
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Health check: `http://127.0.0.1:8000/health`
- Swagger docs: `http://127.0.0.1:8000/docs`
- To use PostgreSQL locally, copy `backend/.env.example` to `backend/.env` and set `DATABASE_URL`.

## 2. Frontend (Vite dev proxy `/api` -> `127.0.0.1:8000`, port 5173)

```bash
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

Open `http://127.0.0.1:5173` and sign in with `analyst@neurotrack.demo` / `neurotrack-demo`.
