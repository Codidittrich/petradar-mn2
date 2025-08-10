from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter
from math import radians, sin, cos, sqrt, atan2
from dateutil import parser as dateparser
from settings import settings

_geolocator = None
_geocode = None

def get_geocoder():
    global _geolocator, _geocode
    if _geolocator is None:
        user_agent = settings.USER_AGENT or "PetRadarMN/1.0"
        _geolocator = Nominatim(user_agent=user_agent, timeout=10)
        _geocode = RateLimiter(_geolocator.geocode, min_delay_seconds=1)
    return _geocode

def geocode(text: str):
    g = get_geocoder()
    try:
        loc = g(text)
        if loc:
            return (loc.latitude, loc.longitude)
    except Exception:
        return None
    return None

def parse_dt(s: str):
    try:
        return dateparser.parse(s)
    except Exception:
        return None

def haversine(lat1, lon1, lat2, lon2):
    R = 6371000.0
    phi1, phi2 = radians(lat1), radians(lat2)
    dphi = radians(lat2 - lat1)
    dlambda = radians(lon2 - lon1)
    a = sin(dphi/2)**2 + cos(phi1) * cos(phi2) * sin(dlambda/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return R * c
