# Deploying ResolveX for a public prototype link

This gets you a real, clickable URL for a Devpost submission (or any judge to try) instead of `localhost`.
Two free services, ~15 minutes total, no code changes needed beyond what's already in this repo.

## 0. Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit: ResolveX"
```

Create a new empty repo on [github.com/new](https://github.com/new) (don't initialize it with a README), then:

```bash
git remote add origin https://github.com/<your-username>/<repo-name>.git
git branch -M main
git push -u origin main
```

## 1. Deploy the backend on Render

1. Go to [render.com](https://render.com) → sign in with GitHub → **New +** → **Blueprint**.
2. Pick this repo. Render will detect `render.yaml` at the root and configure the service automatically
   (root dir `backend`, build/start commands, `DEMO_MODE=true`, `MOCK_FRESHWORKS=true`).
3. Leave `FRONTEND_URL` and `OPENAI_API_KEY` blank for now — you'll set `FRONTEND_URL` after step 2.
4. Click **Apply**. First deploy takes 2-3 minutes. You'll get a URL like `https://resolvex-backend.onrender.com`.
5. Confirm it's alive: open `https://resolvex-backend.onrender.com/api/health` — should return
   `{"status":"ok","demo_mode":true,...}`.

**Free-tier note:** the service spins down after 15 minutes idle and takes ~30-60s to wake up on the next
request (and reseeds fresh demo data on cold start, since free-tier disk is ephemeral). That's fine for a
hackathon demo — just hit `/api/health` once before you present so it's warm.

## 2. Deploy the frontend on Vercel

1. Go to [vercel.com](https://vercel.com) → sign in with GitHub → **Add New** → **Project**.
2. Import the same repo.
3. Under **Root Directory**, click **Edit** and select `frontend`.
4. Under **Environment Variables**, add:
   - `NEXT_PUBLIC_API_URL` = the Render URL from step 1 (e.g. `https://resolvex-backend.onrender.com`)
5. Click **Deploy**. You'll get a URL like `https://resolvex-<you>.vercel.app` — this is your prototype link.

## 3. Close the loop: tell the backend about the frontend

1. Back in the Render dashboard → your service → **Environment** → set `FRONTEND_URL` to your Vercel URL
   (e.g. `https://resolvex-<you>.vercel.app`).
2. Save — Render will redeploy automatically. This lets the backend's CORS policy accept requests from your
   live frontend (it already allows `localhost` for local dev, this just adds the production origin).

## 4. Verify end-to-end

Open your Vercel URL, select `EMP001`, send *"My VPN isn't working and I can't access payroll."* — you should
see the same flow as local: VPN auto-resolves, payroll access pauses in the Approval Center, approve it, both
show resolved and verified.

## Submitting to Devpost

Use the **Vercel URL** as the prototype link. Mention in the submission notes that the backend free tier may
take ~30-60s to wake from idle on the very first request of a session.
