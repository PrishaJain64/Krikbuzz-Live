
from sqlalchemy.orm import Session

from app.engine.replay import replay_engine
from app.models.ball import Ball
from app.models.match import Match
from app.services.groq_match_analyst import analyse_match


def get_match_history(
    db: Session,
    match: Match,
) -> list[str]:

    current_seq = replay_engine.current_seq

    if current_seq == 0:
        return []

    deliveries = (
        db.query(Ball)
        .filter(
            Ball.match_id == match.id,
            Ball.game_no == match.current_game_no,
            Ball.seq <= current_seq,
        )
        .order_by(Ball.seq.asc())
        .all()
    )

    history = []

    for ball in deliveries:
        wicket = (
            f"W:{ball.player_out or 'unknown'}"
            if ball.is_wicket
            else "-"
        )

        history.append(
            f"{ball.innings}|"
            f"{ball.over_index}.{ball.ball_in_over}|"
            f"{ball.batter}|"
            f"{ball.bowler}|"
            f"{ball.batter_runs}|"
            f"{ball.extras}|"
            f"{wicket}|"
            f"{ball.cumulative_runs}/{ball.cumulative_wickets}"
        )

    return history


async def answer_question(
    db: Session,
    match: Match,
    question: str,
) -> str:

    history = get_match_history(db, match)

    if not history:
        return "No ball data is available yet."

    return await analyse_match(
        question=question,
        match_history=history,
    )
