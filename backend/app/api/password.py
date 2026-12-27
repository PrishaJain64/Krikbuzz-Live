import hashlib
import hmac
import logging
import secrets

import redis
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import hash_password
from app.models.user import User
from app.services.email_service import send_otp

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/auth", tags=["Password reset"])
store = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

CODE_SECONDS = 600
MAX_ATTEMPTS = 5


class EmailRequest(BaseModel):
    email: EmailStr


class CodeRequest(EmailRequest):
    otp: str = Field(pattern=r"^\d{6}$")


class ResetRequest(CodeRequest):
    password: str = Field(min_length=8, max_length=128)


def eligible_user(email: str, db: Session) -> User:
    user = db.query(User).filter(func.lower(User.email) == email.lower()).first()
    if user is None:
        raise HTTPException(404, "No account uses this email")
    if user.uses_google:
        raise HTTPException(400, "This account uses Google. Use the Google button to sign in.")
    return user


def digest(code: str) -> str:
    return hmac.new(settings.JWT_SECRET_KEY.encode(), code.encode(), hashlib.sha256).hexdigest()


def check_code(user: User, code: str) -> None:
    key, tries = f"otp:{user.id}", f"otp:tries:{user.id}"
    saved = store.get(key)
    if saved is None:
        raise HTTPException(400, "The code has expired. Request a new one.")
    attempts = store.incr(tries)
    store.expire(tries, CODE_SECONDS)
    if attempts > MAX_ATTEMPTS:
        store.delete(key)
        raise HTTPException(429, "Too many attempts. Request a new code.")
    if not hmac.compare_digest(saved, digest(code)):
        raise HTTPException(400, "Incorrect code")


@router.post("/forgot-password")
def forgot_password(data: EmailRequest, db: Session = Depends(get_db)):
    user = eligible_user(data.email, db)
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        raise HTTPException(503, "Email is not set up on the server")

    if not store.set(f"otp:wait:{user.id}", 1, nx=True, ex=60):
        raise HTTPException(429, "Wait a minute before asking for another code")
    sent = f"otp:sent:{user.id}"
    count = store.incr(sent)
    if count == 1:
        store.expire(sent, 3600)
    if count > 5:
        raise HTTPException(429, "Too many codes requested. Try again in an hour.")

    code = f"{secrets.randbelow(1_000_000):06d}"
    try:
        send_otp(user.email, code)
    except Exception:
        logger.exception("Could not send the reset email")
        store.delete(f"otp:wait:{user.id}")
        raise HTTPException(502, "Could not send the email. Try again.")

    store.set(f"otp:{user.id}", digest(code), ex=CODE_SECONDS)
    store.delete(f"otp:tries:{user.id}")
    return {"message": "Code sent"}


@router.post("/verify-otp")
def verify_otp(data: CodeRequest, db: Session = Depends(get_db)):
    check_code(eligible_user(data.email, db), data.otp)
    return {"message": "Code verified"}


@router.post("/reset-password")
def reset_password(data: ResetRequest, db: Session = Depends(get_db)):
    user = eligible_user(data.email, db)
    check_code(user, data.otp)
    # Deleting first makes the code work only once
    if not store.delete(f"otp:{user.id}"):
        raise HTTPException(400, "The code has expired. Request a new one.")
    user.password_hash = hash_password(data.password)
    db.commit()
    return {"message": "Password updated"}
