from pydantic import BaseModel, Field
from datetime import datetime,date  

class ProfileUpdateRequest(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    avatar_id: str | None = Field(
        default=None,
        max_length=50
    )


class ProfileStatsResponse(BaseModel):
    total_points: int
    total_predictions: int
    correct_predictions: int
    scored_predictions: int
    accuracy: float
    matches_participated: int
    global_rank: int | None = None

class RecentPredictionResponse(BaseModel):
    match_id: str
    match_name: str
    game_no: int
    innings: int
    over_index: int
    bucket: str
    actual_runs: int | None
    actual_bucket: str | None
    points: int
    status: str
    scored_at: datetime | None

class RecentMatchResponse(BaseModel):
    match_id: str
    match_name: str
    competition: str | None
    venue: str | None
    match_date: date | None
    total_predictions: int
    total_points: int
    correct_predictions: int

class NotificationPreferencesResponse(BaseModel):
    push_notifications: bool
    live_ticker_alerts: bool
    wicket_notifications: bool


class NotificationPreferencesUpdate(BaseModel):
    push_notifications: bool | None = None
    live_ticker_alerts: bool | None = None
    wicket_notifications: bool | None = None