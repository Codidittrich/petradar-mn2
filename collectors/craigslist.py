import feedparser, time
from db import SessionLocal, Post
from settings import settings
from util import geocode, parse_dt

CITY_BASES = [
    "https://minneapolis.craigslist.org",
    "https://rochester.craigslist.org",
    "https://duluth.craigslist.org",
    "https://mankato.craigslist.org",
    "https://stcloud.craigslist.org",
    "https://bemidji.craigslist.org",
    "https://brainerd.craigslist.org"
]
SEARCH_TERMS = ["dog","cat","pet","kitten","puppy","husky","lab","tabby"]

def run():
    session = SessionLocal()
    for base in CITY_BASES:
        for term in SEARCH_TERMS:
            url = f"{base}/search/laf?query={term}&format=rss&sort=date"
            try:
                d = feedparser.parse(url)
                for entry in d.entries:
                    source_id = entry.get("id") or entry.get("link")
                    title = entry.get("title","")
                    link = entry.get("link")
                    published = entry.get("published")
                    dt = parse_dt(published)

                    feed_title = d.feed.get("title", "") if hasattr(d, 'feed') else ""
                    city = feed_title.split()[0] if feed_title else base.split('//')[1].split('.')[0]

                    low = title.lower()
                    species = "dog" if any(k in low for k in ["dog","puppy","lab","husky"]) else "cat" if any(k in low for k in ["cat","kitten","tabby"]) else "unknown"
                    status = "lost" if "lost" in low else "found" if "found" in low else "unknown"

                    loc_text = f"{city}, Minnesota"
                    coords = geocode(loc_text) or geocode(settings.DEFAULT_CITY)
                    lat, lon = (coords if coords else (None, None))

                    exists = session.query(Post).filter_by(source="craigslist", source_id=source_id).first()
                    if not exists:
                        session.add(Post(
                            source="craigslist",
                            source_id=source_id,
                            title=title,
                            url=link,
                            image=None,
                            species=species,
                            status=status,
                            location_text=loc_text,
                            lat=lat, lon=lon,
                            post_time=dt if dt else None
                        ))
                        session.commit()
                time.sleep(1.0)
            except Exception:
                continue
    session.close()
