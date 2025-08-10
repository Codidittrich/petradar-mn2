# PetRadar MN (API) — v0.2.0

Find lost/found pet posts around Minnesota. Sources: Reddit MN subs + Craigslist MN Lost+Found.

## Local run (optional)
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python run_collectors.py
uvicorn api:app --host 0.0.0.0 --port 8000
# http://localhost:8000/health
# http://localhost:8000/search?near=Owatonna%2C%20MN&radius_mi=35&species=dog&since_hours=168
```

## Render deploy (via GitHub; works from a phone)
1. Make a GitHub repo (github.com → + → New repository).
2. Upload these files from your phone (Add file → Upload files). Repeat for `collectors/`.
3. On render.com → New → Web Service → Connect your GitHub repo.
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `uvicorn api:app --host 0.0.0.0 --port $PORT`
6. Add env vars (optional): USER_AGENT, DEFAULT_CITY, GEOCODER_EMAIL, REFRESH_TOKEN.
7. Deploy. Open `https://YOUR-RENDER-URL/health` → should return `{"ok": true}`.
8. To update data on demand: POST `https://YOUR-RENDER-URL/refresh?token=letmein`

## Railway deploy
1. Create a project at railway.app, connect your GitHub repo.
2. It detects Procfile/railway.json.
3. After deploy, check `/health`.

## Hook to Custom GPT (Actions)
1. In ChatGPT → Create a GPT → Actions → Add Action → Import from file.
2. Upload `openapi-gpt-action.json` and set your live base URL.
3. Try: “lost dogs within 25 miles of Owatonna in the last 72 hours.”
