"""Leaderboard, cached in Redis. The stats worker refreshes it after each over."""
import json
import logging

import redis
from sqlalchemy import and_, case, func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.prediction import Prediction
from app.models.user import User

logger = logging.getLogger(__name__)
store = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True, socket_timeout=2)
TTL = 30


def compute(db: Session, match_id: str) -> list[dict]:
    total_points = func.coalesce(func.sum(Prediction.points), 0)
    # Every registered fan is ranked, with 0 points until an over is scored. Admins are left out.
    results = (
        db.query(
            User.id.label("user_id"),
            User.name.label("name"),
            User.avatar_url.label("avatar_url"),
            total_points.label("points"),
            func.count(Prediction.id).label("played"),
            func.sum(case((Prediction.points == 10, 1), else_=0)).label("correct"),
        )
        .outerjoin(Prediction, and_(
            Prediction.user_id == User.id,
            Prediction.match_id == match_id,
            Prediction.status == "scored",
        ))
        .filter(User.role != "admin")
        .group_by(User.id, User.name, User.avatar_url)
        .order_by(total_points.desc(), User.id.asc())
        .all()
    )

    # Compare with the standings before the most recently scored over
    scored = db.query(Prediction).filter(Prediction.match_id == match_id, Prediction.status == "scored")
    latest = scored.order_by(Prediction.scored_at.desc(), Prediction.id.desc()).first()
    last_points = {}
    if latest:
        for p in scored.filter(Prediction.game_no == latest.game_no, Prediction.innings == latest.innings,
                               Prediction.over_index == latest.over_index):
            last_points[p.user_id] = p.points

    before = sorted(results, key=lambda r: (-(r.points - last_points.get(r.user_id, 0)), r.user_id))
    old_rank = {r.user_id: index for index, r in enumerate(before, start=1)}

    return [
        {"rank": index, "user_id": r.user_id, "name": r.name, "avatar_url": r.avatar_url, "points": int(r.points),
         "correct": int(r.correct or 0), "played": r.played, "last_points": last_points.get(r.user_id),
         "movement": old_rank.get(r.user_id, index) - index}
        for index, r in enumerate(results, start=1)
    ]


def save(match_id: str, rows: list[dict]) -> None:
    try:
        store.set(f"leaderboard:{match_id}", json.dumps(rows), ex=TTL)
    except redis.RedisError:
        logger.warning("Could not cache the leaderboard")


def get(db: Session, match_id: str, user_id: int) -> list[dict]:
    try:
        cached = store.get(f"leaderboard:{match_id}")
    except redis.RedisError:
        cached = None
    if cached:
        rows = json.loads(cached)
        # Someone who has just signed up is not in an older copy
        if any(r["user_id"] == user_id for r in rows):
            return rows
    rows = compute(db, match_id)
    save(match_id, rows)
    return rows


def refresh(match_id: str) -> None:
    with SessionLocal() as db:
        save(match_id, compute(db, match_id))
