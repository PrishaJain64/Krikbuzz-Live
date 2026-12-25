import json
import time
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_current_user, require_admin
from app.core.config import settings
from app.models.user import User

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.match import Match
from app.schemas.prediction import PredictionRequest
from app.services.prediction_service import submit_prediction

from sqlalchemy import func
from app.models.prediction import Prediction
from app.schemas.leaderboard import LeaderboardEntry, LeaderboardResponse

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


@router.post("/{match_id}/predictions", status_code=201)
def create_prediction(
    match_id: str,
    data: PredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    match = db.query(Match).filter(Match.id == match_id).first()

    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")

    if data.innings not in (1, 2) or data.over < 0:
        raise HTTPException(status_code=422, detail="Invalid innings or over")

    try:
        prediction = submit_prediction(
            db=db,
            user_id=current_user.id,
            match_id=match_id,
            game_no=match.current_game_no,
            innings=data.innings,
            over_index=data.over,
            bucket=data.bucket,
        )

        return {
            "message": "Prediction submitted successfully",
            "prediction": {
                "id": prediction.id,
                "match_id": prediction.match_id,
                "game_no": prediction.game_no,
                "innings": prediction.innings,
                "over": prediction.over_index,
                "bucket": prediction.bucket,
                "status": prediction.status,
            },
        }

    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))

@router.post("/{match_id}/simulate")
def simulate_match(match_id: str, admin: User = Depends(require_admin)):
    return {
        "message": "Simulation authorized",
        "match_id": match_id,
        "admin": admin.email,
    }


@router.get("/{match_id}/leaderboard", response_model=LeaderboardResponse)
def get_leaderboard(
    match_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    match = db.query(Match).filter(Match.id == match_id).first()

    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")

    results = (
        db.query(
            User.id.label("user_id"),
            User.name.label("name"),
            func.sum(Prediction.points).label("points"),
        )
        .join(Prediction, Prediction.user_id == User.id)
        .filter(
            Prediction.match_id == match_id,
            Prediction.status == "scored",
        )
        .group_by(User.id, User.name)
        .order_by(
            func.sum(Prediction.points).desc(),
            User.id.asc(),
        )
        .all()
    )

    leaderboard = [
        LeaderboardEntry(
            rank=index,
            user_id=result.user_id,
            name=result.name,
            points=result.points,
        )
        for index, result in enumerate(results, start=1)
    ]

    return LeaderboardResponse(
        match_id=match_id,
        leaderboard=leaderboard,
    )