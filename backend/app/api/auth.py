
import secrets

from google.auth.exceptions import GoogleAuthError
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from sqlalchemy import func
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.models.user import User

from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    GoogleLoginRequest,
    TokenResponse,
    UserResponse
)


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post(
    "/signup",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED
)
def signup(
    data: SignupRequest,
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.email == data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user = User(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password),
        role="fan"
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id)

    return {
        "token": token,
        "user": user
    }


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == data.email
    ).first()

    if not user or not verify_password(
        data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = create_access_token(user.id)

    return {
        "token": token,
        "user": user
    }


@router.post("/google", response_model=TokenResponse)
def google_login(
    data: GoogleLoginRequest,
    db: Session = Depends(get_db)
):
    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(503, "GOOGLE_CLIENT_ID is not set on the server")

    try:
        # Checks the signature, expiry, issuer and that the token is for this app
        claims = id_token.verify_oauth2_token(
            data.credential,
            google_requests.Request(),
            settings.GOOGLE_CLIENT_ID
        )
    except GoogleAuthError:
        raise HTTPException(401, "Google sign-in failed")
    except ValueError:
        raise HTTPException(401, "Invalid Google token")

    email = claims.get("email", "")

    # Google is only authoritative for Gmail and Workspace addresses
    if not claims.get("email_verified") or not (
        email.endswith("@gmail.com") or claims.get("hd")
    ):
        raise HTTPException(
            403,
            "Use a Gmail or Google Workspace account, or sign up with a password"
        )

    user = db.query(User).filter(
        func.lower(User.email) == email.lower()
    ).first()

    is_new = user is None

    if is_new:
        user = User(
            name=(claims.get("name") or email.split("@")[0])[:100],
            email=email,
            # The column is required, so store an unguessable password
            password_hash=hash_password(secrets.token_urlsafe(32)),
            role="fan",
            uses_google=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    elif not user.uses_google:
        user.uses_google = True
        db.commit()

    return {
        "token": create_access_token(user.id),
        "user": user,
        "is_new": is_new
    }
