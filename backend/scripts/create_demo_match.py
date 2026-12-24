
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.models.match import Match
from app.models.innings import Innings
from app.models.ball import Ball


SOURCE_ID = "india-australia-t20wc-2024"
DEMO_ID = "demo"


def main():
    db = SessionLocal()

    try:
        source = db.query(Match).filter(
            Match.id == SOURCE_ID
        ).first()

        if not source:
            raise ValueError("Historical source match not found.")

        existing = db.query(Match).filter(
            Match.id == DEMO_ID
        ).first()

        if existing:
            print("Demo match already exists. No changes made.")
            return

        demo = Match(
            id=DEMO_ID,
            name="India vs Australia - Live Demo",
            status="LIVE",
            current_game_no=1,
            match_date=source.match_date,
            competition=source.competition,
            venue=source.venue,
            toss_winner=source.toss_winner,
            toss_decision=source.toss_decision,
            winner=source.winner,
            result_margin_runs=source.result_margin_runs,
        )

        db.add(demo)
        db.flush()

        source_innings = (
            db.query(Innings)
            .filter(Innings.match_id == SOURCE_ID)
            .order_by(Innings.innings_number)
            .all()
        )

        for innings in source_innings:
            values = {
                column.name: getattr(innings, column.name)
                for column in Innings.__table__.columns
                if column.name not in ("id", "match_id")
            }

            db.add(Innings(match_id=DEMO_ID, **values))

        source_balls = (
            db.query(Ball)
            .filter(Ball.match_id == SOURCE_ID)
            .order_by(Ball.seq)
            .all()
        )

        for ball in source_balls:
            values = {
                column.name: getattr(ball, column.name)
                for column in Ball.__table__.columns
                if column.name not in ("id", "match_id")
            }

            db.add(Ball(match_id=DEMO_ID, **values))

        db.commit()

        print("Demo match created successfully.")
        print(f"Match ID: {DEMO_ID}")
        print(f"Innings copied: {len(source_innings)}")
        print(f"Deliveries copied: {len(source_balls)}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
