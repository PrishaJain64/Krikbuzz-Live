import json
import time
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_current_user, require_admin
from app.core.config import settings
from app.models.user import User


router = APIRouter(prefix="/api/matches", tags=["Matches"])

CACHE_SECONDS = 4 * 60 * 60  # the free plan has a small daily request limit
_cache = {"expires": 0.0, "matches": []}


def fetch_page(offset: int, path: str = "matches") -> list:
    query = urlencode({"apikey": settings.CRICKET_API_KEY, "offset": offset})
    request = Request(
        f"https://api.cricapi.com/v1/{path}?{query}",
        headers={"User-Agent": "krikbuzz-live"},
    )
    with urlopen(request, timeout=10) as response:
        body = json.load(response)
    if body.get("status") != "success":
        raise ValueError(body.get("reason", "Cricket API request failed"))
    return body.get("data") or []


def start_time(match: dict) -> datetime:
    value = datetime.fromisoformat(match["dateTimeGMT"].replace("Z", ""))
    return value.replace(tzinfo=timezone.utc)


@router.get("/upcoming")
def upcoming_matches(user: User = Depends(get_current_user)):
    if not settings.CRICKET_API_KEY:
        raise HTTPException(503, "CRICKET_API_KEY is not set on the server")

    if time.time() >= _cache["expires"]:
        try:
            matches = [m for offset in (0, 25, 50) for m in fetch_page(offset)]
        except Exception:
            # Do not echo the error: it may contain the API key
            raise HTTPException(502, "Could not load matches from the cricket API")
        _cache.update(expires=time.time() + CACHE_SECONDS, matches=matches)

    now = datetime.now(timezone.utc)
    upcoming = [
        m for m in _cache["matches"]
        if not m.get("matchStarted") and m.get("dateTimeGMT") and start_time(m) > now
    ]
    return sorted(upcoming, key=start_time)


# 20 minutes keeps both endpoints within 100 requests a day
_current = {"expires": 0.0, "matches": []}


@router.get("/current")
def current_matches(user: User = Depends(get_current_user)):
    if not settings.CRICKET_API_KEY:
        raise HTTPException(503, "CRICKET_API_KEY is not set on the server")

    if time.time() >= _current["expires"]:
        try:
            matches = fetch_page(0, "currentMatches")
        except Exception:
            raise HTTPException(502, "Could not load live matches from the cricket API")
        _current.update(expires=time.time() + 20 * 60, matches=matches)

    return _current["matches"]


@router.post("/{match_id}/simulate")
def simulate_match(match_id: str, admin: User = Depends(require_admin)):
    return {
        "message": "Simulation authorized",
        "match_id": match_id,
        "admin": admin.email,
    }
