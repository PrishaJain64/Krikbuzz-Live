from pydantic import BaseModel


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: int
    name: str
    avatar_url: str | None = None
    points: int
    correct: int
    played: int
    last_points: int | None = None
    movement: int = 0


class LeaderboardResponse(BaseModel):
    match_id: str
    leaderboard: list[LeaderboardEntry]
