
import logging

from sqlalchemy.exc import IntegrityError

from app.core.database import SessionLocal
from app.models.commentary import Commentary
from app.services.groq_commentary import generate_commentary

logger = logging.getLogger(__name__)


def generate_fallback_commentary(ball: dict) -> str:
    bowler = ball.get("bowler") or "The bowler"
    batter = ball.get("batter") or "the batter"

    batter_runs = ball.get("batter_runs", 0) or 0
    extra_type = (ball.get("extra_type") or "").lower()

    # Wicket commentary
    if ball.get("is_wicket"):
        player_out = ball.get("player_out") or batter
        dismissal = ball.get("dismissal_type") or "dismissed"

        return (
            f"WICKET! {bowler} to {batter}, "
            f"{player_out} is out. "
            f"Dismissal: {dismissal}."
        )

    # Extras
    if extra_type in ("wides", "wide"):
        return f"{bowler} to {batter}, wide. An extra run for the batting side."

    if extra_type in ("noballs", "no_ball", "no-ball"):
        if batter_runs:
            return (
                f"{bowler} to {batter}, no-ball! "
                f"{batter_runs} run(s) scored off the bat."
            )
        return f"{bowler} to {batter}, no-ball. Free hit coming up."

    if extra_type in ("byes", "bye"):
        return f"{bowler} to {batter}, {ball.get('total_runs', 0)} bye(s)."

    if extra_type in ("legbyes", "leg_byes", "leg-byes"):
        return (
            f"{bowler} to {batter}, "
            f"{ball.get('total_runs', 0)} leg-bye(s)."
        )

    if extra_type in ("penalty", "penalty_runs"):
        return f"{bowler} to {batter}, penalty runs awarded."

    # Batter runs
    if batter_runs == 0:
        return f"{bowler} to {batter}, no run. A dot ball."

    if batter_runs == 1:
        return f"{bowler} to {batter}, worked away for a single."

    if batter_runs == 2:
        return f"{bowler} to {batter}, quick running between the wickets. Two runs."

    if batter_runs == 3:
        return f"{bowler} to {batter}, they come back for three."

    if batter_runs == 4:
        return f"{bowler} to {batter}, four runs!"

    if batter_runs == 6:
        return f"{bowler} to {batter}, six! Into the stands!"

    return (
        f"{bowler} to {batter}, "
        f"{ball.get('total_runs', 0)} runs from the delivery."
    )


def requires_groq(ball: dict) -> bool:
    batter_runs = ball.get("batter_runs", 0) or 0

    # Wickets always get priority.
    if ball.get("is_wicket"):
        return True

    # Boundaries scored off the bat.
    if batter_runs in (4, 6):
        return True

    return False


def get_existing_commentary(ball: dict) -> str | None:
    db = SessionLocal()

    try:
        existing = (
            db.query(Commentary)
            .filter(
                Commentary.match_id == ball["match_id"],
                Commentary.source_seq == ball["source_seq"],
            )
            .first()
        )

        return existing.text if existing else None

    finally:
        db.close()


async def create_commentary(ball: dict) -> str | None:
    # Reuse commentary if it already exists.
    existing = get_existing_commentary(ball)

    if existing:
        return existing

    # Generate ordinary delivery commentary locally.
    if not requires_groq(ball):
        text = generate_fallback_commentary(ball)

    else:
        # Use Groq for important deliveries.
        try:
            text = await generate_commentary(ball)

        except Exception:
            logger.exception(
                "Groq commentary failed for source_seq %s. "
                "Using fallback commentary.",
                ball.get("source_seq"),
            )

            text = generate_fallback_commentary(ball)

    # Save commentary.
    db = SessionLocal()

    try:
        commentary = Commentary(
            match_id=ball["match_id"],
            source_seq=ball["source_seq"],
            text=text,
        )

        db.add(commentary)
        db.commit()

        return text

    except IntegrityError:
        db.rollback()

        existing = (
            db.query(Commentary)
            .filter(
                Commentary.match_id == ball["match_id"],
                Commentary.source_seq == ball["source_seq"],
            )
            .first()
        )

        return existing.text if existing else text

    except Exception:
        db.rollback()

        logger.exception(
            "Failed to save commentary for source_seq %s",
            ball.get("source_seq"),
        )

        # Still return commentary to the live publisher.
        return text

    finally:
        db.close()
