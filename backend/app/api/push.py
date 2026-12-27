from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.models.push_subscription import PushSubscription
from app.models.user import User

router = APIRouter(prefix="/api/push", tags=["Push"])

# Only real push services, so the server cannot be pointed at other addresses
HOSTS = ("fcm.googleapis.com", ".push.services.mozilla.com", ".push.apple.com", ".notify.windows.com")


class Keys(BaseModel):
    p256dh: str = Field(max_length=200)
    auth: str = Field(max_length=100)


class Subscription(BaseModel):
    endpoint: str = Field(max_length=1000)
    keys: Keys


@router.get("/key")
def public_key():
    if not settings.VAPID_PUBLIC_KEY or not settings.VAPID_PRIVATE_KEY:
        raise HTTPException(503, "Push notifications are not set up on the server")
    return {"key": settings.VAPID_PUBLIC_KEY}


@router.post("/subscribe")
def subscribe(data: Subscription, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    url = urlparse(data.endpoint)
    host = url.hostname or ""
    if url.scheme != "https" or not any(host == h or (h.startswith(".") and host.endswith(h)) for h in HOSTS):
        raise HTTPException(400, "Unknown push service")
    db.merge(PushSubscription(endpoint=data.endpoint, user_id=user.id,
                              p256dh=data.keys.p256dh, auth=data.keys.auth))
    db.commit()
    return {"message": "Subscribed"}
