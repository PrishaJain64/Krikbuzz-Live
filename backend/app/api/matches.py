
from fastapi import APIRouter, Depends

from app.models.user import User
from app.api.dependencies import require_admin


router = APIRouter(
    prefix="/api/matches",
    tags=["Matches"]
)


@router.post("/{match_id}/simulate")
def simulate_match(
    match_id: str,
    admin: User = Depends(require_admin)
):

    return {
        "message": "Simulation authorized",
        "match_id": match_id,
        "admin": admin.email
    }
