import asyncio
import json
import logging

from pywebpush import WebPushException, webpush

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.notification_preference import NotificationPreference
from app.models.push_subscription import PushSubscription

logger = logging.getLogger(__name__)
TEAMS = ["India", "Australia"]
pending = set()


def alert_for(event: dict):
    """(preference, text) for events worth interrupting someone for."""
    kind = event.get("type")
    if kind == "ball" and event.get("is_wicket"):
        score = f"{TEAMS[event['innings'] - 1]} {event['score']}/{event['wickets']}"
        return "wicket_notifications", f"Wicket! {event.get('player_out') or event['batter']} is out. {score}"
    if kind == "innings_summary":
        return "live_ticker_alerts", f"{TEAMS[event['innings'] - 1]} innings is over"
    if kind == "match_reset":
        return "live_ticker_alerts", "A new match has started"
    return None


def send(preference: str, text: str) -> None:
    with SessionLocal() as db:
        rows = (
            db.query(PushSubscription, NotificationPreference)
            .outerjoin(NotificationPreference, NotificationPreference.user_id == PushSubscription.user_id)
            .all()
        )
        for sub, prefs in rows:
            # No saved preferences means the defaults, which are all on
            if prefs and not (prefs.push_notifications and getattr(prefs, preference)):
                continue
            try:
                webpush(
                    {"endpoint": sub.endpoint, "keys": {"p256dh": sub.p256dh, "auth": sub.auth}},
                    json.dumps({"title": "Krikbuzz Live", "body": text}),
                    vapid_private_key=settings.VAPID_PRIVATE_KEY,
                    vapid_claims={"sub": settings.VAPID_SUBJECT},
                    ttl=120,
                    headers={"Urgency": "high"},
                    timeout=10,
                )
            except WebPushException as error:
                if error.response is not None and error.response.status_code in (404, 410):
                    db.delete(sub)  # the device unsubscribed
                else:
                    logger.warning("Push failed: %s", error)
            except Exception:
                logger.exception("Push failed")
        db.commit()


def queue(event: dict) -> None:
    """Send in the background so the live feed never waits."""
    alert = alert_for(event)
    if alert and settings.VAPID_PRIVATE_KEY:
        task = asyncio.create_task(asyncio.to_thread(send, *alert))
        pending.add(task)
        task.add_done_callback(pending.discard)
