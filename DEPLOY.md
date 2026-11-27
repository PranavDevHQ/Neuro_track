# Deploying NeuroTrack

Target branch: `backend-and-frontend`

---

## 1. Database (Neon or Supabase PostgreSQL)

### Option A: Neon (Recommended)
1. Sign in at https://console.neon.tech and click **New Project**.
2. Name the project `neurotrack`, select a region, and click **Create Project**.
3. Open **Connection Details**, select **Connection string**, and copy the PostgreSQL URI (`postgresql://USER:PASSWORD@ep-....neon.tech/neondb?sslmode=require`).

### Option B: Supabase
1. Sign in at https://supabase.com/dashboard and click **New project**.
2. Choose a name (`neurotrack`), generate a database password, and wait for provisioning.
3. Click **Connect** → **URI** → copy the **Session pooler** or **Direct connection** string and replace `[YOUR-PASSWORD]` with your database password.

---

## 2. Backend (Render Docker Web Service)

1. Sign in at https://dashboard.render.com.
2. Click **New +** → **Web Service** (or **Blueprint** using `render.yaml`).
3. Connect `PranavDevHQ/Neuro_track` and select branch **`backend-and-frontend`**.
4. Configure the service:
   - **Language / Runtime**: `Docker`
   - **Root Directory**: `backend`
   - **Dockerfile Path**: `Dockerfile`
   - **Health Check Path**: `/health`
5. Add the required **Environment Variables** in the Render dashboard:
   - `DATABASE_URL` = your Neon or Supabase PostgreSQL connection string
   - `JWT_SECRET` = a long random secret string (or auto-generated via `render.yaml`)
   - `CORS_ORIGINS` = `http://localhost:5173` (you will add your Vercel URL here right after Step 3)
6. Click **Create Web Service**. On startup, `start.sh` automatically runs `alembic upgrade head`, runs `python seed.py`, and launches `uvicorn` on `$PORT`.
7. Copy your live Render URL (e.g., `https://neurotrack-api.onrender.com`) and verify `https://neurotrack-api.onrender.com/health` returns `{"status":"ok","database":"ok"}`.

---

## 3. Frontend (Vercel)

1. Sign in at https://vercel.com/new and import `PranavDevHQ/Neuro_track`.
2. Set **Branch** to `backend-and-frontend` (in Project Settings → Git if needed) and **Root Directory** to `frontend`.
3. Framework Preset: **Vite** (`npm run build`, output directory `dist`). `frontend/vercel.json` handles SPA client-side routing.
4. Add the environment variable:
   - `VITE_API_URL` = your Render backend URL (e.g. `https://neurotrack-api.onrender.com`)
5. Click **Deploy** and copy your live Vercel URL (e.g. `https://neuro-track.vercel.app`).

---

## 4. Connect CORS

1. Go back to **Render → your `neurotrack-api` service → Environment**.
2. Update `CORS_ORIGINS` to include your Vercel URL (comma-separated, no trailing slash):
   ```
   https://neuro-track.vercel.app,http://localhost:5173
   ```
3. Save changes so Render redeploys with the updated CORS allowlist.

---

## 5. Live Verification Checklist

- [ ] `GET https://<render-url>/health` returns `{"status":"ok","database":"ok"}`
- [ ] Login works on `https://<vercel-url>/login` (`analyst@neurotrack.demo` / `neurotrack-demo`)
- [ ] Portfolio table loads and sorts
- [ ] Case detail shows SHAP bars and what-if sliders update risk score
- [ ] Allocation runs for budget `150` and shows baseline vs optimizer side-by-side
- [ ] Approving or overriding records a decision and it appears in Decision Log
