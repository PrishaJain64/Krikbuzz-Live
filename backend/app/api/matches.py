import json
import time
import logging
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request as UrlRequest, urlopen

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_current_user, require_admin
from app.core.config import settings
from app.models.user import User

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.match import Match
from app.schemas.prediction import PredictionRequest
from app.services.prediction_service import submit_prediction

from sqlalchemy import and_, case, func
from app.engine.replay import MATCH_ID, replay_engine
from app.models.ball import Ball
from app.models.prediction import Prediction
from app.models.prediction_window import PredictionWindow
from app.schemas.leaderboard import LeaderboardEntry, LeaderboardResponse
from app.models.commentary import Commentary
from app.models.innings_summary import InningsSummary

from fastapi import Request
from app.models.chat import ChatMessage
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_rate_limiter import check_chat_rate_limit
from app.services.chat_moderation import moderate_chat_message

from app.services.summary_service import build
from app.schemas.ask_match import AskMatchRequest, AskMatchResponse
from app.services.ask_match_service import answer_question
from app.services.groq_match_analyst import analyse_match

router = APIRouter(prefix="/api/matches", tags=["Matches"])

CACHE_SECONDS = 4 * 60 * 60  # the free plan has a small daily request limit
_cache = {"expires": 0.0, "matches": []}


def fetch_page(offset: int, path: str = "matches") -> list:
    query = urlencode({"apikey": settings.CRICKET_API_KEY, "offset": offset})
    request = UrlRequest(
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

def next_window(db: Session, match: Match):
    """The over after the one being replayed, if it still takes predictions."""

    query = (
        db.query(PredictionWindow)
        .filter(
            PredictionWindow.match_id == match.id,
            PredictionWindow.game_no == match.current_game_no,
        )
        .order_by(PredictionWindow.innings, PredictionWindow.over_index)
    )
    ball = replay_engine.current_ball

    if ball is None or ball["game_no"] != match.current_game_no:
        return query.filter(PredictionWindow.status == "open").first()

    # Only the very next over: a restart can leave later windows open
    window = next(
        (w for w in query.all()
         if (w.innings, w.over_index) > (ball["innings"], ball["over_index"])),
        None,
    )
    return window if window and window.status == "open" else None


@router.get("/{match_id}/predictions/me")
def my_predictions(
    match_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    match = db.query(Match).filter(Match.id == match_id).first()

    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")

    mine = db.query(Prediction).filter(
        Prediction.match_id == match_id,
        Prediction.user_id == current_user.id,
    )
    window = next_window(db, match)
    current = None

    if window:
        over = dict(
            game_no=window.game_no,
            innings=window.innings,
            over_index=window.over_index,
        )
        picked = mine.filter_by(**over).first()
        current = {
            "innings": window.innings,
            "over": window.over_index,
            "entries": db.query(Prediction).filter_by(match_id=match_id, **over).count(),
            "my_bucket": picked.bucket if picked else None,
        }

    history = []

    for p in mine.order_by(Prediction.id.desc()).limit(20):
        bowler = None

        # Name the bowler only once the over is over, so nothing is revealed early
        if p.status == "scored":
            bowler = (
                db.query(Ball.bowler)
                .filter_by(match_id=match_id, game_no=p.game_no,
                           innings=p.innings, over_index=p.over_index)
                .order_by(Ball.seq)
                .limit(1)
                .scalar()
            )

        history.append({
            "id": p.id,
            "innings": p.innings,
            "over": p.over_index,
            "bucket": p.bucket,
            "status": p.status,
            "actual_runs": p.actual_runs,
            "points": p.points,
            "bowler": bowler,
        })

    return {"window": current, "history": history}


@router.post("/{match_id}/simulate")
async def simulate_match(match_id: str, request: Request, admin: User = Depends(require_admin)):
    if match_id != MATCH_ID:
        raise HTTPException(404, "Only the demo match can be simulated")

    game_no = await request.app.state.cluster.request_restart()
    if game_no is None:
        raise HTTPException(503, "The replay server did not respond. Try again.")
    if not game_no:
        raise HTTPException(409, "Could not start a new replay")

    return {
        "message": "Simulation started",
        "match_id": match_id,
        "game_no": game_no,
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

    total_points = func.coalesce(func.sum(Prediction.points), 0)

    # Every registered user is ranked, with 0 points until an over is scored
    results = (
        db.query(
            User.id.label("user_id"),
            User.name.label("name"),
            total_points.label("points"),
            func.count(Prediction.id).label("played"),
            func.sum(case((Prediction.points == 10, 1), else_=0)).label("correct"),
        )
        .outerjoin(Prediction, and_(
            Prediction.user_id == User.id,
            Prediction.match_id == match_id,
            Prediction.status == "scored",
        ))
        .group_by(User.id, User.name)
        .order_by(
            total_points.desc(),
            User.id.asc(),
        )
        .all()
    )

    # Compare with the standings before the most recently scored over
    scored = db.query(Prediction).filter(
        Prediction.match_id == match_id,
        Prediction.status == "scored",
    )
    latest = scored.order_by(Prediction.scored_at.desc(), Prediction.id.desc()).first()
    last_points = {}

    if latest:
        for p in scored.filter(
            Prediction.game_no == latest.game_no,
            Prediction.innings == latest.innings,
            Prediction.over_index == latest.over_index,
        ):
            last_points[p.user_id] = p.points

    before = sorted(
        results,
        key=lambda r: (-(r.points - last_points.get(r.user_id, 0)), r.user_id),
    )
    old_rank = {r.user_id: index for index, r in enumerate(before, start=1)}

    leaderboard = [
        LeaderboardEntry(
            rank=index,
            user_id=result.user_id,
            name=result.name,
            points=result.points,
            correct=result.correct,
            played=result.played,
            last_points=last_points.get(result.user_id),
            movement=old_rank.get(result.user_id, index) - index,
        )
        for index, result in enumerate(results, start=1)
    ]

    return LeaderboardResponse(
        match_id=match_id,
        leaderboard=leaderboard,
    )


@router.post("/{match_id}/chat", response_model=ChatResponse, status_code=201)
async def send_chat_message(
    match_id: str,
    data: ChatRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Verify match exists.
    match = db.query(Match).filter(Match.id == match_id).first()

    if match is None:
        raise HTTPException(status_code=404, detail="Match not found")

    # 2. Check Redis rate limit.
    allowed = await check_chat_rate_limit(current_user.id, match_id)

    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Maximum 5 messages allowed in 10 seconds",
        )

    # 3. Run word-list and LLM moderation.
    try:
        approved = await moderate_chat_message(data.text)
    except Exception:
        logger.exception("Chat moderation failed")
        raise HTTPException(
            status_code=503,
            detail="Chat moderation is temporarily unavailable",
        )

    if not approved:
        raise HTTPException(
            status_code=422,
            detail="Message rejected by chat moderation",
        )

    # 4. Save approved message.
    message = ChatMessage(
        match_id=match_id,
        user_id=current_user.id,
        text=data.text,
        moderation_status="approved",
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    # 5. Publish through Redis Pub/Sub.
    event = {
        "type": "chat",
        "id": message.id,
        "match_id": match_id,
        "user_id": current_user.id,
        "name": current_user.name,
        "text": message.text,
    }

    redis_bus = request.app.state.redis_bus
    await redis_bus.publish(event)

    # 6. Return saved message.
    return {
        "id": message.id,
        "match_id": match_id,
        "user_id": current_user.id,
        "name": current_user.name,
        "text": message.text,
        "moderation_status": message.moderation_status,
    }

@router.get("/{match_id}/chat")
def chat_history(
    match_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(ChatMessage.id, ChatMessage.user_id, ChatMessage.text, User.name)
        .join(User, User.id == ChatMessage.user_id)
        .filter(ChatMessage.match_id == match_id,
                ChatMessage.moderation_status == "approved")
        .order_by(ChatMessage.id.desc())
        .limit(50)
        .all()
    )
    return [dict(row._mapping) for row in reversed(rows)]


@router.get("/{match_id}/summaries")
def innings_summaries(
    match_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Summaries of innings already finished in the current replay."""
    ball = replay_engine.current_ball
    if ball is None or ball["match_id"] != match_id:
        return []

    left = db.query(Ball.id).filter(
        Ball.match_id == match_id, Ball.game_no == ball["game_no"],
        Ball.innings == ball["innings"], Ball.seq > ball["seq"],
    ).first()
    done = ball["innings"] - 1 if left else ball["innings"]

    return [build(match_id, ball["game_no"], n) for n in range(1, done + 1)]


@router.get("/{match_id}/completed-summaries")
def completed_summaries(
    match_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Both innings of the latest replay that finished."""
    latest = (
        db.query(InningsSummary.game_no)
        .filter(InningsSummary.match_id == match_id)
        .group_by(InningsSummary.game_no)
        .having(func.count(InningsSummary.id) == 2)
        .order_by(InningsSummary.game_no.desc())
        .first()
    )
    if latest is None:
        return {"game_no": None, "innings": []}

    rows = (
        db.query(InningsSummary)
        .filter_by(match_id=match_id, game_no=latest.game_no)
        .order_by(InningsSummary.innings)
        .all()
    )
    return {
        "game_no": latest.game_no,
        "innings": [
            {"innings": r.innings, "text": r.text, "highlights": r.highlights}
            for r in rows
        ],
    }


@router.get("/{match_id}/commentary")
def get_commentary(
    match_id: str,
    since: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if since < 0:
        raise HTTPException(
            status_code=422,
            detail="since must be non-negative",
        )

    if not 1 <= limit <= 100:
        raise HTTPException(
            status_code=422,
            detail="limit must be between 1 and 100",
        )

    match = db.query(Match).filter(Match.id == match_id).first()

    if match is None:
        raise HTTPException(
            status_code=404,
            detail="Match not found",
        )

    results = (
        db.query(
            Ball.seq,
            Ball.innings,
            Ball.over_index,
            Commentary.text,
        )
        .join(
            Commentary,
            and_(
                Commentary.match_id == Ball.match_id,
                Commentary.source_seq == Ball.source_seq,
            ),
        )
        .filter(
            Ball.match_id == match_id,
            Ball.game_no == match.current_game_no,
            Ball.seq > since,
            Ball.seq <= replay_engine.current_seq,
        )
        .order_by(Ball.seq.asc())
        .limit(limit)
        .all()
    )

    return {
        "match_id": match_id,
        "game_no": match.current_game_no,
        "commentary": [
            {
                "seq": row.seq,
                "innings": row.innings,
                "over": row.over_index,
                "text": row.text,
            }
            for row in results
        ],
    }



@router.post("/{match_id}/ask", response_model=AskMatchResponse)
async def ask_match(
    match_id: str,
    data: AskMatchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if match is None:
        raise HTTPException(
            status_code=404,
            detail="Match not found",
        )

    answer = await answer_question(
        db=db,
        match=match,
        question=data.question,
    )

    return {"answer": answer}



logger = logging.getLogger(__name__)