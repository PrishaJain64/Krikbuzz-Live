
from sqlalchemy.orm import Session

from app.models.prediction_window import PredictionWindow
from datetime import datetime, timezone
from app.models.prediction import Prediction

PREDICTION_BUCKETS = [
    "0-5",
    "6-10",
    "11-15",
    "16-20",
    "21-25",
    "26+",
]


def get_bucket(total_runs: int) -> str:
    """Convert total runs in an over into a prediction bucket."""

    if total_runs < 0:
        raise ValueError("Total runs cannot be negative")

    if total_runs <= 5:
        return "0-5"
    elif total_runs <= 10:
        return "6-10"
    elif total_runs <= 15:
        return "11-15"
    elif total_runs <= 20:
        return "16-20"
    elif total_runs <= 25:
        return "21-25"
    else:
        return "26+"


def calculate_points(predicted_bucket: str, actual_bucket: str) -> int:
    """Award points based on exact or neighbouring bucket."""

    if predicted_bucket not in PREDICTION_BUCKETS:
        raise ValueError("Invalid predicted bucket")

    if actual_bucket not in PREDICTION_BUCKETS:
        raise ValueError("Invalid actual bucket")

    predicted_index = PREDICTION_BUCKETS.index(predicted_bucket)
    actual_index = PREDICTION_BUCKETS.index(actual_bucket)

    difference = abs(predicted_index - actual_index)

    if difference == 0:
        return 10

    if difference == 1:
        return 3

    return 0

def open_prediction_window(
    db: Session,
    match_id: str,
    game_no: int,
    innings: int,
    over_index: int,
):
    """Create an open prediction window for an upcoming over."""

    existing_window = (
        db.query(PredictionWindow)
        .filter(
            PredictionWindow.match_id == match_id,
            PredictionWindow.game_no == game_no,
            PredictionWindow.innings == innings,
            PredictionWindow.over_index == over_index,
        )
        .first()
    )

    if existing_window:
        return existing_window

    window = PredictionWindow(
        match_id=match_id,
        game_no=game_no,
        innings=innings,
        over_index=over_index,
        status="open",
    )

    db.add(window)
    db.flush()

    return window

def lock_prediction_window(
    db: Session,
    match_id: str,
    game_no: int,
    innings: int,
    over_index: int,
):
    """Lock the prediction window when an over begins."""

    window = (
        db.query(PredictionWindow)
        .filter(
            PredictionWindow.match_id == match_id,
            PredictionWindow.game_no == game_no,
            PredictionWindow.innings == innings,
            PredictionWindow.over_index == over_index,
        )
        .with_for_update()
        .first()
    )

    if window is None:
        return None

    if window.status == "open":
        window.status = "locked"
        db.flush()

    return window


def score_over_predictions(
    db: Session,
    match_id: str,
    game_no: int,
    innings: int,
    over_index: int,
    actual_runs: int,
):
    """Score all pending predictions for a completed over."""

    window = (
        db.query(PredictionWindow)
        .filter(
            PredictionWindow.match_id == match_id,
            PredictionWindow.game_no == game_no,
            PredictionWindow.innings == innings,
            PredictionWindow.over_index == over_index,
        )
        .with_for_update()
        .first()
    )

    if window is None or window.status == "scored":
        return

    actual_bucket = get_bucket(actual_runs)

    predictions = (
        db.query(Prediction)
        .filter(
            Prediction.match_id == match_id,
            Prediction.game_no == game_no,
            Prediction.innings == innings,
            Prediction.over_index == over_index,
            Prediction.status == "pending",
        )
        .all()
    )

    for prediction in predictions:
        prediction.actual_runs = actual_runs
        prediction.actual_bucket = actual_bucket
        prediction.points = calculate_points(
            prediction.bucket,
            actual_bucket,
        )
        prediction.status = "scored"
        prediction.scored_at = datetime.now(timezone.utc)

    window.actual_runs = actual_runs
    window.actual_bucket = actual_bucket
    window.status = "scored"

    db.flush()