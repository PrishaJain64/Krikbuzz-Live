
import asyncio
import logging

from app.core.database import SessionLocal
from app.models.ball import Ball


logger = logging.getLogger(__name__)

MATCH_ID = "demo"
BALL_INTERVAL = 2.5


def serialize_ball(ball):
    return {
        "type": "ball",
        "match_id": ball.match_id,
        "seq": ball.seq,
        "innings": ball.innings,
        "over_index": ball.over_index,
        "actual_delivery": ball.actual_delivery,
        "ball_in_over": ball.ball_in_over,
        "batter": ball.batter,
        "non_striker": ball.non_striker,
        "bowler": ball.bowler,
        "total_runs": ball.total_runs,
        "batter_runs": ball.batter_runs,
        "extras": ball.extras,
        "extra_type": ball.extra_type,
        "extras_detail": ball.extras_detail,
        "is_legal": ball.is_legal,
        "is_wicket": ball.is_wicket,
        "player_out": ball.player_out,
        "dismissal_type": ball.dismissal_type,
        "fielders": ball.fielders,
        "wickets_detail": ball.wickets_detail,
        "score": ball.cumulative_runs,
        "wickets": ball.cumulative_wickets,
        "legal_balls": ball.cumulative_legal_balls,
        "crr": ball.crr,
        "rrr": ball.rrr,
    }


def load_deliveries(since=0, upto=None):
    """Load deliveries after a sequence number, optionally up to a limit."""

    db = SessionLocal()

    try:
        query = (
            db.query(Ball)
            .filter(
                Ball.match_id == MATCH_ID,
                Ball.seq > since,
            )
            .order_by(Ball.seq)
        )

        if upto is not None:
            query = query.filter(Ball.seq <= upto)

        return [serialize_ball(ball) for ball in query.all()]

    finally:
        db.close()


class ReplayEngine:
    def __init__(self):
        self.current_seq = 0
        self.current_ball = None

    async def run(self, publish):
        """
        Replay saved deliveries and publish each event through Redis.

        `publish` is supplied by the RedisBus instance.
        """

        logger.info("Krikbuzz replay engine started.")

        while True:
            try:
                deliveries = await asyncio.to_thread(load_deliveries)

                if not deliveries:
                    logger.warning("No demo deliveries found. Retrying...")
                    await asyncio.sleep(5)
                    continue

                logger.info(
                    "Loaded %s deliveries for match %s",
                    len(deliveries),
                    MATCH_ID,
                )

                for delivery in deliveries:
                    await asyncio.sleep(BALL_INTERVAL)

                    self.current_seq = delivery["seq"]
                    self.current_ball = delivery

                    # Publish the ball through Redis Pub/Sub.
                    await publish(delivery)

                # The replay has finished. Reset the live state.
                self.current_seq = 0
                self.current_ball = None

                # Notify subscribers that the replay is restarting.
                await publish({
                    "type": "match_reset",
                    "match_id": MATCH_ID,
                    "message": "Match replay restarting.",
                })

                logger.info("Replay completed. Restarting.")

            except asyncio.CancelledError:
                logger.info("Krikbuzz replay engine stopped.")
                raise

            except Exception:
                logger.exception(
                    "Replay engine encountered an error."
                )
                await asyncio.sleep(5)


replay_engine = ReplayEngine()
