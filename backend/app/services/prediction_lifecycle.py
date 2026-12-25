from app.core.database import SessionLocal
from app.services.prediction_service import (
    open_prediction_window,
    lock_prediction_window,
    score_over_predictions,
)

def prepare_prediction_window(
    match_id: str,
    game_no: int,
    innings: int,
    over_index: int,
):
    db = SessionLocal()

    try:
        open_prediction_window(
            db=db,
            match_id=match_id,
            game_no=game_no,
            innings=innings,
            over_index=over_index,
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

def start_prediction_over(
    match_id: str,
    game_no: int,
    innings: int,
    over_index: int,
):
    db = SessionLocal()

    try:
        lock_prediction_window(
            db=db,
            match_id=match_id,
            game_no=game_no,
            innings=innings,
            over_index=over_index,
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

def complete_prediction_over(
    match_id: str,
    game_no: int,
    innings: int,
    over_index: int,
    actual_runs: int,
):
    db = SessionLocal()

    try:
        score_over_predictions(
            db=db,
            match_id=match_id,
            game_no=game_no,
            innings=innings,
            over_index=over_index,
            actual_runs=actual_runs,
        )

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

def process_completed_over(
    match_id: str,
    game_no: int,
    innings: int,
    over_index: int,
    actual_runs: int,
):
    complete_prediction_over(
        match_id=match_id,
        game_no=game_no,
        innings=innings,
        over_index=over_index,
        actual_runs=actual_runs,
    )