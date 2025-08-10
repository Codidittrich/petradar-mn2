from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from db import init_db, SessionLocal, Post
from util import geocode, haversine
from datetime import datetime, timedelta, timezone
from settings import settings

from collectors.reddit import run as run_reddit
from collectors.craigslist import run as run_craigslist

app = FastAPI(title="PetRadar MN", version="0.2.0")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/refresh")
def refresh(token: str | None = None):
    if settings.REFRESH_TOKEN and token != settings.REFRESH_TOKEN:
        raise HTTPException(status_code=401, detail="bad token")
    run_reddit()
    run_craigslist()
    return {"status": "refreshed"}

@app.get("/search")
def search(
    near: str | None = Query(None),
    radius_mi: float = Query(50, ge=1, le=300),
    species: str | None = Query(None),
    status: str | None = Query(None),
    since_hours: int = Query(168, ge=1, le=720)
):
    session: Session = SessionLocal()
    cutoff = datetime.datetime.now(tz=timezone.utc) - timedelta(hours=since_hours)
    q = select(Post).where((Post.post_time == None) | (Post.post_time >= cutoff))
    if species:
        q = q.where(Post.species == species)
    if status:
        q = q.where(Post.status == status)
    posts = session.execute(q).scalars().all()
    center = None
    if near:
        coords = geocode(near)
        if coords:
            center = coords
    results = []
    for p in posts:
        dist_m = None
        if center and p.lat is not None and p.lon is not None:
            dist_m = haversine(center[0], center[1], p.lat, p.lon)
        if center:
            if dist_m is None or dist_m > radius_mi * 1609.34:
                continue
        results.append({
            "source": p.source,
            "title": p.title,
            "url": p.url,
            "image": p.image,
            "species": p.species,
            "status": p.status,
            "location": p.location_text,
            "lat": p.lat,
            "lon": p.lon,
            "post_time": p.post_time.isoformat() if p.post_time else None,
            "distance_m": dist_m
        })
    results.sort(key=lambda r: (r["distance_m"] if r["distance_m"] is not None else 1e12, r["post_time"] or ""))
    session.close()
    return JSONResponse(results)
