
import asyncio
import logging

from sqlalchemy import func

from app.core.database import SessionLocal
from app.models.ball import Ball
from app.models.match import Match
from app.models.prediction_window import PredictionWindow
from app.services.prediction_lifecycle import (
    prepare_prediction_window,
    start_prediction_over,
    process_completed_over,
)
from app.services.commentary_service import create_commentary
from app.services.summary_service import publish_summary
from app.services import leaderboard_service


logger = logging.getLogger(__name__)

MATCH_ID = "demo"
BALL_INTERVAL = 2.5
SUMMARY_PAUSE = 15  # lets fans read the last summary before the loop restarts


def serialize_ball(ball):
    return {
        "type": "ball",
        "match_id": ball.match_id,
        "seq": ball.seq,
        "source_seq": ball.source_seq,
        "game_no": ball.game_no,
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


def same_over(first: dict, second: dict) -> bool:
    return (
        first["game_no"] == second["game_no"]
        and first["innings"] == second["innings"]
        and first["over_index"] == second["over_index"]
    )


def calculate_over_runs(deliveries: list[dict]) -> int:
    return sum(delivery["total_runs"] for delivery in deliveries)


def group_deliveries_by_over(deliveries: list[dict]) -> list[list[dict]]:
    groups = []

    for delivery in deliveries:
        if not groups or not same_over(groups[-1][0], delivery):
            groups.append([])

        groups[-1].append(delivery)

    return groups


async def run_prediction_action(action, *args):
    await asyncio.to_thread(action, *args)


async def generate_and_publish_commentary(delivery, publish):
    try:
        text = await create_commentary(delivery)

        if not text:
            return

        await publish({
            "type": "commentary",
            "match_id": delivery["match_id"],
            "seq": delivery["seq"],
            "source_seq": delivery["source_seq"],
            "game_no": delivery["game_no"],
            "innings": delivery["innings"],
            "over_index": delivery["over_index"],
            "actual_delivery": delivery["actual_delivery"],
            "text": text,
        })

        logger.info(
            "Commentary published for match %s, source_seq %s",
            delivery["match_id"],
            delivery["source_seq"],
        )

    except Exception:
        logger.exception(
            "Commentary generation failed for source_seq %s",
            delivery.get("source_seq"),
        )


async def run_job(job: dict, publish):
    """Slow work. Normally done by the worker process, or here if Kafka is down."""
    if job["type"] == "job.commentary":
        await generate_and_publish_commentary(job["ball"], publish)
    elif job["type"] == "job.summary":
        await publish_summary(job["match_id"], job["game_no"], job["innings"], publish)
    elif job["type"] == "job.stats":
        try:
            await asyncio.to_thread(leaderboard_service.refresh, job["match_id"])
        except Exception:
            logger.exception("Leaderboard refresh failed")


def load_deliveries(since=0, upto=None, game_no=None):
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

        if game_no is not None:
            query = query.filter(Ball.game_no == game_no)

        if upto is not None:
            query = query.filter(Ball.seq <= upto)

        return [serialize_ball(ball) for ball in query.all()]

    finally:
        db.close()


def get_current_game_no():
    db = SessionLocal()
    try:
        match = db.query(Match).filter(Match.id == MATCH_ID).first()
        if match is None:
            raise ValueError("Demo match not found")
        return match.current_game_no
    finally:
        db.close()


def get_last_scored_over(game_no):
    """(innings, over_index) of the furthest over already scored, if any."""

    db = SessionLocal()
    try:
        row = (
            db.query(PredictionWindow.innings, PredictionWindow.over_index)
            .filter(
                PredictionWindow.match_id == MATCH_ID,
                PredictionWindow.game_no == game_no,
                PredictionWindow.status == "scored",
            )
            .order_by(
                PredictionWindow.innings.desc(),
                PredictionWindow.over_index.desc(),
            )
            .first()
        )
        return tuple(row) if row else None
    finally:
        db.close()


def create_next_replay_cycle():
    """Create a new replay cycle using the original match deliveries."""

    db = SessionLocal()

    try:
        match = (
            db.query(Match)
            .filter(Match.id == MATCH_ID)
            .with_for_update()
            .first()
        )

        if match is None:
            raise ValueError("Demo match not found")

        next_game_no = match.current_game_no + 1

        existing = (
            db.query(Ball)
            .filter(
                Ball.match_id == MATCH_ID,
                Ball.game_no == next_game_no,
            )
            .first()
        )

        if existing:
            raise ValueError(
                f"Replay cycle {next_game_no} already exists"
            )

        original_balls = (
            db.query(Ball)
            .filter(
                Ball.match_id == MATCH_ID,
                Ball.game_no == 1,
            )
            .order_by(Ball.seq)
            .all()
        )

        if not original_balls:
            raise ValueError("No original deliveries found")

        max_seq = (
            db.query(func.max(Ball.seq))
            .filter(Ball.match_id == MATCH_ID)
            .scalar()
            or 0
        )

        for index, ball in enumerate(original_balls, start=1):
            values = {
                column.name: getattr(ball, column.name)
                for column in Ball.__table__.columns
                if column.name != "id"
            }

            values["game_no"] = next_game_no
            values["seq"] = max_seq + index
            values["source_seq"] = (
                ball.source_seq if ball.source_seq is not None else ball.seq
            )

            db.add(Ball(**values))

        match.current_game_no = next_game_no

        db.commit()

        logger.info(
            "Created replay cycle %s with %s deliveries. Sequence range: %s-%s",
            next_game_no,
            len(original_balls),
            max_seq + 1,
            max_seq + len(original_balls),
        )

        return next_game_no

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


class ReplayEngine:
    def __init__(self):
        self.current_seq = 0
        self.current_ball = None
        self.commentary_tasks = set()
        self.task = None
        self.restart_lock = asyncio.Lock()
        self.dispatch = run_job

    def start(self, publish):
        self.task = asyncio.create_task(self.run(publish))

    async def stop(self):
        if self.task is None:
            return
        tasks = [self.task, *self.commentary_tasks]
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        self.task = None

    async def restart(self, publish):
        """Abandon the current replay and start again from the first ball."""
        async with self.restart_lock:
            await self.stop()
            try:
                game_no = await asyncio.to_thread(create_next_replay_cycle)
                self.current_seq = 0
                self.current_ball = None
                await publish({
                    "type": "match_reset",
                    "match_id": MATCH_ID,
                    "game_no": game_no,
                    "message": "Match simulation started.",
                })
            finally:
                # Keep the feed running even if the new cycle could not be created
                self.start(publish)
            return game_no

    async def run(self, publish):
        """Replay saved deliveries and publish each event through Redis."""

        logger.info("Krikbuzz replay engine started.")

        while True:
            try:
                game_no = await asyncio.to_thread(get_current_game_no)

                deliveries = await asyncio.to_thread(
                    load_deliveries,
                    game_no=game_no,
                )

                if deliveries and self.current_seq == 0:
                    self.current_seq = deliveries[0]["seq"] - 1

                if not deliveries:
                    logger.warning("No demo deliveries found. Retrying...")
                    await asyncio.sleep(5)
                    continue

                logger.info(
                    "Loaded %s deliveries for match %s",
                    len(deliveries),
                    MATCH_ID,
                )

                groups = group_deliveries_by_over(deliveries)

                scored = await asyncio.to_thread(get_last_scored_over, game_no)

                if scored:
                    done = [
                        d for d in deliveries
                        if (d["innings"], d["over_index"]) <= scored
                    ]
                    groups = [
                        g for g in groups
                        if (g[0]["innings"], g[0]["over_index"]) > scored
                    ]
                    self.current_ball = done[-1]
                    self.current_seq = done[-1]["seq"]

                for index, over_deliveries in enumerate(groups):
                    first = over_deliveries[0]

                    await run_prediction_action(
                        prepare_prediction_window,
                        MATCH_ID,
                        game_no,
                        first["innings"],
                        first["over_index"],
                    )

                    if index + 1 < len(groups):
                        next_over = groups[index + 1][0]

                        await run_prediction_action(
                            prepare_prediction_window,
                            MATCH_ID,
                            game_no,
                            next_over["innings"],
                            next_over["over_index"],
                        )

                    for delivery_index, delivery in enumerate(over_deliveries):
                        await asyncio.sleep(BALL_INTERVAL)

                        if delivery_index == 0:
                            await run_prediction_action(
                                start_prediction_over,
                                MATCH_ID,
                                game_no,
                                first["innings"],
                                first["over_index"],
                            )

                        self.current_seq = delivery["seq"]
                        self.current_ball = delivery

                        await publish(delivery)

                        # Generate commentary without blocking ball replay.
                        task = asyncio.create_task(self.dispatch(
                            {"type": "job.commentary", "ball": delivery}, publish))

                        self.commentary_tasks.add(task)
                        task.add_done_callback(self.commentary_tasks.discard)

                    await run_prediction_action(
                        process_completed_over,
                        MATCH_ID,
                        game_no,
                        first["innings"],
                        first["over_index"],
                        calculate_over_runs(over_deliveries),
                    )
                    await self.dispatch({"type": "job.stats", "match_id": MATCH_ID}, publish)

                    # Last over of an innings: summarise without blocking the feed
                    if index + 1 == len(groups) or groups[index + 1][0]["innings"] != first["innings"]:
                        task = asyncio.create_task(self.dispatch(
                            {"type": "job.summary", "match_id": MATCH_ID, "game_no": game_no,
                             "innings": first["innings"]}, publish))
                        self.commentary_tasks.add(task)
                        task.add_done_callback(self.commentary_tasks.discard)

                await asyncio.sleep(SUMMARY_PAUSE)

                next_game_no = await asyncio.to_thread(
                    create_next_replay_cycle
                )

                await publish({
                    "type": "match_reset",
                    "match_id": MATCH_ID,
                    "game_no": next_game_no,
                    "message": "Match replay restarting.",
                })

                logger.info("Replay completed. Restarting.")

            except asyncio.CancelledError:
                logger.info("Krikbuzz replay engine stopped.")
                raise

            except Exception:
                logger.exception("Replay engine encountered an error.")
                await asyncio.sleep(5)


replay_engine = ReplayEngine()
