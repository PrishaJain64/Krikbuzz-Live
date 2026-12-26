import json
import logging
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import and_, case, func
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.cloudinary import delete_image, upload_image
from app.core.database import get_db
from app.models.match import Match
from app.models.notification_preference import NotificationPreference
from app.models.prediction import Prediction
from app.models.user import User
from app.schemas.auth import UserResponse
from app.schemas.profile import (
    NotificationPreferencesResponse,
    NotificationPreferencesUpdate,
    ProfileStatsResponse,
    ProfileUpdateRequest,
    RecentMatchResponse,
    RecentPredictionResponse,
)
router = APIRouter(
    prefix="/api/profile",
    tags=["User Profile"]
)


@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user

@router.get("/avatars")
def get_avatar_gallery():

    catalog_path = (
        Path(__file__).resolve().parents[2]
        / "data"
        / "avatar_catalog.json"
    )

    if not catalog_path.exists():
        raise HTTPException(
            status_code=500,
            detail="Avatar catalog not found"
        )

    with open(catalog_path, "r", encoding="utf-8") as file:
        catalog = json.load(file)

    return [
        {
            "id": avatar_id,
            "url": avatar_data["url"]
        }
        for avatar_id, avatar_data in catalog.items()
    ]


@router.patch("/me", response_model=UserResponse)
def update_my_profile(
    data: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No profile changes provided"
        )

    if "name" in updates:
        if updates["name"] is None:
            raise HTTPException(
                status_code=400,
                detail="Name cannot be empty"
            )

        current_user.name = updates["name"]

    if "avatar_id" in updates:
        avatar_id = updates["avatar_id"]

        if not avatar_id:
            raise HTTPException(
                status_code=400,
                detail="A valid avatar ID is required"
            )

        catalog_path = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "avatar_catalog.json"
        )

        if not catalog_path.exists():
            raise HTTPException(
                status_code=500,
                detail="Avatar catalog not found"
            )

        with open(catalog_path, "r", encoding="utf-8") as file:
            catalog = json.load(file)

        avatar = catalog.get(avatar_id)

        if not avatar:
            raise HTTPException(
                status_code=404,
                detail="Avatar not found"
            )

        old_avatar_type = current_user.avatar_type
        old_avatar_public_id = current_user.avatar_public_id

        current_user.avatar_type = "preset"
        current_user.avatar_id = avatar_id
        current_user.avatar_url = avatar["url"]
        current_user.avatar_public_id = avatar["public_id"]

    else:
        old_avatar_type = None
        old_avatar_public_id = None

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update profile"
        )

    db.refresh(current_user)

    # Delete an old custom avatar only after the database update succeeds.
    if (
        old_avatar_type == "custom"
        and old_avatar_public_id
    ):
        try:
            delete_image(old_avatar_public_id)
        except Exception:
            import logging
            logging.exception("Failed to delete old custom avatar")

    return current_user


@router.post("/avatar", response_model=UserResponse)
def upload_custom_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    MAX_SIZE = 5 * 1024 * 1024

    allowed_types = {
        "image/jpeg": "jpeg",
        "image/png": "png",
        "image/webp": "webp"
    }

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG, PNG and WebP images are allowed"
        )

    image_data = file.file.read(MAX_SIZE + 1)

    if len(image_data) > MAX_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 5 MB"
        )

    # Verify actual image format using its file signature.
    valid_image = (
        (
            file.content_type == "image/jpeg"
            and image_data.startswith(b"\xff\xd8\xff")
        )
        or (
            file.content_type == "image/png"
            and image_data.startswith(b"\x89PNG\r\n\x1a\n")
        )
        or (
            file.content_type == "image/webp"
            and image_data.startswith(b"RIFF")
            and image_data[8:12] == b"WEBP"
        )
    )

    if not valid_image:
        raise HTTPException(
            status_code=400,
            detail="Invalid image file"
        )

    try:
        uploaded = upload_image(
            image_data,
            folder="krikbuzz/user-avatars"
        )
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Image upload failed"
        )

    old_avatar_type = current_user.avatar_type
    old_avatar_public_id = current_user.avatar_public_id

    current_user.avatar_type = "custom"
    current_user.avatar_id = None
    current_user.avatar_url = uploaded["url"]
    current_user.avatar_public_id = uploaded["public_id"]

    try:
        db.commit()
        db.refresh(current_user)
    except Exception:
        db.rollback()

        try:
            delete_image(uploaded["public_id"])
        except Exception:
            import logging
            logging.exception("Failed to clean up uploaded avatar")

        raise HTTPException(
            status_code=500,
            detail="Could not save profile image"
        )

    # Delete previous custom image only after database commit.
    if old_avatar_type == "custom" and old_avatar_public_id:
        try:
            delete_image(old_avatar_public_id)
        except Exception:
            import logging
            logging.exception("Failed to delete previous avatar")

    return current_user


@router.post("/backdrop", response_model=UserResponse)
def upload_profile_backdrop(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    MAX_SIZE = 5 * 1024 * 1024

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/webp"
    }

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG, PNG and WebP images are allowed"
        )

    image_data = file.file.read(MAX_SIZE + 1)

    if len(image_data) > MAX_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image size must not exceed 5 MB"
        )

    valid_image = (
        (
            file.content_type == "image/jpeg"
            and image_data.startswith(b"\xff\xd8\xff")
        )
        or (
            file.content_type == "image/png"
            and image_data.startswith(b"\x89PNG\r\n\x1a\n")
        )
        or (
            file.content_type == "image/webp"
            and image_data.startswith(b"RIFF")
            and image_data[8:12] == b"WEBP"
        )
    )

    if not valid_image:
        raise HTTPException(
            status_code=400,
            detail="Invalid image file"
        )

    try:
        uploaded = upload_image(
            image_data,
            folder="krikbuzz/user-backdrops"
        )
    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Backdrop upload failed"
        )

    old_public_id = current_user.backdrop_public_id

    current_user.backdrop_url = uploaded["url"]
    current_user.backdrop_public_id = uploaded["public_id"]

    try:
        db.commit()
        db.refresh(current_user)
    except Exception:
        db.rollback()

        try:
            delete_image(uploaded["public_id"])
        except Exception:
            import logging
            logging.exception("Failed to clean up uploaded backdrop")

        raise HTTPException(
            status_code=500,
            detail="Could not save profile backdrop"
        )

    if old_public_id:
        try:
            delete_image(old_public_id)
        except Exception:
            import logging
            logging.exception("Failed to delete previous backdrop")

    return current_user


@router.delete("/backdrop", response_model=UserResponse)
def remove_profile_backdrop(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    old_public_id = current_user.backdrop_public_id

    if not current_user.backdrop_url:
        raise HTTPException(
            status_code=404,
            detail="No profile backdrop exists"
        )

    current_user.backdrop_url = None
    current_user.backdrop_public_id = None

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to remove backdrop"
        )

    db.refresh(current_user)

    if old_public_id:
        try:
            delete_image(old_public_id)
        except Exception:
            import logging
            logging.exception("Failed to delete removed backdrop")

    return current_user


@router.get("/stats", response_model=ProfileStatsResponse)
def get_profile_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Aggregate scored predictions for every registered user.
    total_points = func.coalesce(func.sum(Prediction.points), 0)

    rankings = (
        db.query(
            User.id.label("user_id"),
            total_points.label("points")
        )
        .outerjoin(
            Prediction,
            and_(
                Prediction.user_id == User.id,
                Prediction.status == "scored"
            )
        )
        .group_by(User.id)
        .order_by(total_points.desc(), User.id.asc())
        .all()
    )

    global_rank = next(
        (
            index
            for index, row in enumerate(rankings, start=1)
            if row.user_id == current_user.id
        ),
        None
    )

    # Calculate this user's prediction statistics.
    stats = db.query(
        func.count(Prediction.id).label("total_predictions"),

        func.sum(
            case(
                (Prediction.status == "scored", 1),
                else_=0
            )
        ).label("scored_predictions"),

        func.sum(
            case(
                (
                    and_(
                        Prediction.status == "scored",
                        Prediction.points == 10
                    ),
                    1
                ),
                else_=0
            )
        ).label("correct_predictions"),

        func.coalesce(
            func.sum(
                case(
                    (Prediction.status == "scored", Prediction.points),
                    else_=0
                )
            ),
            0
        ).label("total_points"),

        func.count(
            func.distinct(Prediction.match_id)
        ).label("matches_participated")

    ).filter(
        Prediction.user_id == current_user.id
    ).one()

    scored = stats.scored_predictions or 0
    correct = stats.correct_predictions or 0

    accuracy = (
        round((correct / scored) * 100, 2)
        if scored else 0.0
    )

    return ProfileStatsResponse(
        total_points=stats.total_points,
        total_predictions=stats.total_predictions,
        correct_predictions=correct,
        scored_predictions=scored,
        accuracy=accuracy,
        matches_participated=stats.matches_participated,
        global_rank=global_rank
    )


@router.get(
    "/recent-predictions",
    response_model=list[RecentPredictionResponse]
)
def get_recent_predictions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    predictions = (
        db.query(
            Prediction,
            Match.name.label("match_name")
        )
        .join(Match, Prediction.match_id == Match.id)
        .filter(Prediction.user_id == current_user.id)
        .order_by(Prediction.id.desc())
        .limit(10)
        .all()
    )

    return [
        RecentPredictionResponse(
            match_id=prediction.match_id,
            match_name=match_name,
            game_no=prediction.game_no,
            innings=prediction.innings,
            over_index=prediction.over_index,
            bucket=prediction.bucket,
            actual_runs=prediction.actual_runs,
            actual_bucket=prediction.actual_bucket,
            points=prediction.points,
            status=prediction.status,
            scored_at=prediction.scored_at
        )
        for prediction, match_name in predictions
    ]


@router.get(
    "/recent-matches",
    response_model=list[RecentMatchResponse]
)
def get_recent_matches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    results = (
        db.query(
            Match.id.label("match_id"),
            Match.name.label("match_name"),
            Match.competition,
            Match.venue,
            Match.match_date,

            func.count(Prediction.id).label("total_predictions"),

            func.coalesce(
                func.sum(
                    case(
                        (Prediction.status == "scored", Prediction.points),
                        else_=0
                    )
                ),
                0
            ).label("total_points"),

            func.coalesce(
                func.sum(
                    case(
                        (
                            and_(
                                Prediction.status == "scored",
                                Prediction.points == 10
                            ),
                            1
                        ),
                        else_=0
                    )
                ),
                0
            ).label("correct_predictions")
        )
        .join(Prediction, Prediction.match_id == Match.id)
        .filter(Prediction.user_id == current_user.id)
        .group_by(
            Match.id,
            Match.name,
            Match.competition,
            Match.venue,
            Match.match_date
        )
        .order_by(func.max(Prediction.id).desc())
        .limit(10)
        .all()
    )

    return [
        RecentMatchResponse(**row._mapping)
        for row in results
    ]


@router.get(
    "/notifications",
    response_model=NotificationPreferencesResponse
)
def get_notification_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    preferences = db.query(NotificationPreference).filter(
        NotificationPreference.user_id == current_user.id
    ).first()

    if not preferences:
        preferences = NotificationPreference(
            user_id=current_user.id
        )
        db.add(preferences)
        db.commit()
        db.refresh(preferences)

    return preferences


@router.patch(
    "/notifications",
    response_model=NotificationPreferencesResponse
)
def update_notification_preferences(
    data: NotificationPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    preferences = db.query(NotificationPreference).filter(
        NotificationPreference.user_id == current_user.id
    ).first()

    if not preferences:
        preferences = NotificationPreference(
            user_id=current_user.id
        )
        db.add(preferences)

    updates = data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        if value is not None:
            setattr(preferences, field, value)

    db.commit()
    db.refresh(preferences)

    return preferences
