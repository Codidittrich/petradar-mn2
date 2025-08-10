import httpx, re, time
from datetime import datetime, timezone
from db import SessionLocal, Post
from settings import settings
from util import geocode

SUBREDDITS = ["minnesota","Minneapolis","TwinCities","RochesterMN","Duluth","SaintPaul"]
SEARCH_TERMS = ["lost dog","lost cat","lost pet","found dog","found cat","found pet"]

def run():
    session = SessionLocal()
    headers = {"User-Agent": settings.USER_AGENT}
    for sub in SUBREDDITS:
        for term in SEARCH_TERMS:
            url = f"https://www.reddit.com/r/{sub}/search.json?q={term.replace(' ', '%20')}&restrict_sr=1&sort=new&t=week"
            try:
                r = httpx.get(url, headers=headers, timeout=20)
                if r.status_code != 200:
                    continue
                data = r.json()
                for child in data.get("data", {}).get("children", []):
                    d = child["data"]
                    source_id = f"r/{sub}:{d.get('id')}"
                    title = d.get("title") or ""
                    permalink = "https://www.reddit.com" + d.get("permalink","")
                    thumb = d.get("thumbnail")
                    created_utc = d.get("created_utc")
                    dt = datetime.fromtimestamp(created_utc, tz=timezone.utc) if created_utc else None

                    low = title.lower()
                    species = "dog" if "dog" in low else "cat" if "cat" in low else "unknown"
                    status = "found" if "found" in low else "lost" if "lost" in low else "unknown"

                    loc_guess = None
                    m = re.search(r"(in|near|around)\s+([A-Za-z\s]+,?\s*(MN|Minnesota))", title, flags=re.I)
                    if m:
                        loc_guess = m.group(0)
                    if not loc_guess:
                        loc_guess = f"{sub}, Minnesota"

                    coords = geocode(loc_guess) or geocode(settings.DEFAULT_CITY)
                    lat, lon = (coords if coords else (None, None))

                    exists = session.query(Post).filter_by(source="reddit", source_id=source_id).first()
                    if not exists:
                        session.add(Post(
                            source="reddit",
                            source_id=source_id,
                            title=title,
                            url=permalink,
                            image=thumb if thumb and thumb.startswith("http") else None,
                            species=species,
                            status=status,
                            location_text=loc_guess,
                            lat=lat, lon=lon,
                            post_time=dt
                        ))
                        session.commit()
                time.sleep(1.0)
            except Exception:
                continue
    session.close()
