
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.auth import UserResponse
import json
from pathlib import Path
from app.core.cloudinary import delete_image
from app.schemas.profile import ProfileUpdateRequest
from fastapi import File, UploadFile
from app.core.cloudinary import upload_image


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

    db.commit()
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

    db.commit()
    db.refresh(current_user)

    if old_public_id:
        try:
            delete_image(old_public_id)
        except Exception:
            import logging
            logging.exception("Failed to delete removed backdrop")

    return current_user
