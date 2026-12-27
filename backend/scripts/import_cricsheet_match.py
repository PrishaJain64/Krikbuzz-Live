
import sys
import json
from pathlib import Path
from datetime import date

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.models.match import Match
from app.models.innings import Innings
from app.models.ball import Ball


MATCH_ID = "india-australia-t20wc-2024"
FILE_PATH = Path(__file__).resolve().parents[1] / "data" / "india_vs_australia.json"


def get_total_runs(innings_data):
    return sum(
        delivery["runs"]["total"]
        for over in innings_data["overs"]
        for delivery in over["deliveries"]
    )


def import_match():
    if not FILE_PATH.exists():
        raise FileNotFoundError(f"Match JSON not found: {FILE_PATH}")

    with FILE_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    info = data["info"]
    innings_data = data["innings"]
    teams = info["teams"]

    db = SessionLocal()

    try:
        existing = db.query(Match).filter(Match.id == MATCH_ID).first()

        if existing:
            print("Match already exists. Import cancelled to prevent duplicates.")
            return

        first_innings_total = get_total_runs(innings_data[0])

        match_outcome = info.get("outcome", {})
        toss = info.get("toss", {})

        match = Match(
            id=MATCH_ID,
            name=f"{teams[0]} vs {teams[1]} - ICC Men's T20 World Cup 2024",
            status="COMPLETED",
            current_game_no=1,
            match_date=date.fromisoformat(info["dates"][0]),
            competition=info.get("event", {}).get("name"),
            venue=info.get("venue"),
            toss_winner=toss.get("winner"),
            toss_decision=toss.get("decision"),
            winner=match_outcome.get("winner"),
            result_margin_runs=match_outcome.get("by", {}).get("runs"),
        )

        db.add(match)
        db.flush()

        global_seq = 0

        for innings_index, innings_data_item in enumerate(innings_data):
            innings_number = innings_index + 1
            batting_team = innings_data_item["team"]
            bowling_team = next(team for team in teams if team != batting_team)

            target_info = innings_data_item.get("target", {})
            target = None

            if innings_number == 2:
                target = target_info.get("runs", first_innings_total + 1)

            innings_record = Innings(
                match_id=MATCH_ID,
                game_no=1,
                innings_number=innings_number,
                batting_team=batting_team,
                bowling_team=bowling_team,
                target=target,
                runs=0,
                wickets=0,
                legal_balls=0,
            )

            db.add(innings_record)
            db.flush()

            cumulative_runs = 0
            cumulative_wickets = 0
            cumulative_legal_balls = 0

            for over_data in innings_data_item["overs"]:
                over_index = over_data["over"]
                ball_in_over = 0

                for actual_index, delivery in enumerate(over_data["deliveries"], start=1):
                    global_seq += 1

                    runs = delivery["runs"]
                    batter_runs = runs["batter"]
                    extras = runs["extras"]
                    total_runs = runs["total"]

                    extras_detail = delivery.get("extras", {})
                    extra_type = (
                        ",".join(extras_detail.keys())
                        if extras_detail else None
                    )

                    # Wides and no-balls do not count as legal deliveries.
                    is_legal = not any(
                        extra in extras_detail
                        for extra in ("wides", "noballs")
                    )

                    if is_legal:
                        ball_in_over += 1
                        cumulative_legal_balls += 1

                    cumulative_runs += total_runs

                    wickets = delivery.get("wickets", [])
                    cumulative_wickets += len(wickets)

                    crr = (
                        cumulative_runs * 6 / cumulative_legal_balls
                        if cumulative_legal_balls else 0.0
                    )

                    rrr = None

                    if target is not None:
                        runs_required = max(target - cumulative_runs, 0)
                        balls_remaining = max(
                            120 - cumulative_legal_balls, 0
                        )

                        if runs_required == 0:
                            rrr = 0.0
                        elif balls_remaining > 0:
                            rrr = runs_required * 6 / balls_remaining

                    first_wicket = wickets[0] if wickets else {}
                    actual_delivery = delivery.get(
                        "actual_delivery", f"{over_index}.{actual_index}"
                    )

                    fielders = first_wicket.get("fielders", [])

                    ball = Ball(
                        match_id=MATCH_ID,
                        game_no=1,
                        seq=global_seq,
                        source_seq=global_seq,
                        innings=innings_number,
                        over_index=over_index,
                        actual_delivery=actual_delivery,
                        ball_in_over=ball_in_over,
                        batter=delivery["batter"],
                        non_striker=delivery["non_striker"],
                        bowler=delivery["bowler"],
                        total_runs=total_runs,
                        batter_runs=batter_runs,
                        extras=extras,
                        extra_type=extra_type,
                        extras_detail=extras_detail,
                        is_legal=is_legal,
                        is_wicket=bool(wickets),
                        wickets_detail=wickets or None,
                        player_out=first_wicket.get("player_out"),
                        dismissal_type=first_wicket.get("kind"),
                        fielders=fielders,
                        cumulative_runs=cumulative_runs,
                        cumulative_wickets=cumulative_wickets,
                        cumulative_legal_balls=cumulative_legal_balls,
                        crr=crr,
                        rrr=rrr,
                    )

                    db.add(ball)

            innings_record.runs = cumulative_runs
            innings_record.wickets = cumulative_wickets
            innings_record.legal_balls = cumulative_legal_balls

            print(
                f"Innings {innings_number}: {batting_team} "
                f"{cumulative_runs}/{cumulative_wickets} "
                f"({cumulative_legal_balls // 6}."
                f"{cumulative_legal_balls % 6} overs)"
            )

        db.commit()

        print("\nMatch imported successfully!")
        print(f"Match ID: {MATCH_ID}")
        print(f"Total deliveries saved: {global_seq}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_match()
