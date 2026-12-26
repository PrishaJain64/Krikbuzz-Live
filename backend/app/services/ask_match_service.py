import logging
import re
from collections import Counter

from sqlalchemy.orm import Session

from app.engine.replay import replay_engine
from app.models.ball import Ball
from app.models.match import Match
from app.services.groq_match_analyst import analyse_match

logger = logging.getLogger(__name__)
TEAMS = ["India", "Australia"]  # batting order of the demo match
UNKNOWN = "I can't call that one. Ask me about the score, batters, bowlers, wickets, run rate or the chase."
LEAK = re.compile(r"\b(data|history|provided|supplied|shared|records?|database|replay)\b", re.I)
NOT_BOWLER = {"run out", "retired hurt", "retired out", "obstructing the field"}


def overs(legal):
    return f"{legal // 6}.{legal % 6}"


def quick_answer(question, balls):
    """Common questions are answered by code, so every number is exact."""
    q = re.sub(r"[^a-z ]", "", question.lower()).strip()
    last = balls[-1]
    now = [b for b in balls if b.innings == last.innings]
    team = TEAMS[last.innings - 1]
    score = f"{last.cumulative_runs}/{last.cumulative_wickets}"
    done = overs(last.cumulative_legal_balls)

    if re.search(r"\btarget\b|(required|need|needed).*\bwin\b", q):
        if last.innings == 1:
            return f"{team} are batting first, so there's no target yet. They're {score} after {done} overs."
        first = [b for b in balls if b.innings == 1][-1]
        need = first.cumulative_runs + 1 - last.cumulative_runs
        if need <= 0:
            return f"{team} have reached the target."
        left = max(120 - last.cumulative_legal_balls, 0)
        return f"{team} need {need} runs from {left} balls to win."
    if q == "who is the top scorer":
        runs = Counter()
        for b in now:
            runs[b.batter] += b.batter_runs
        name, scored = runs.most_common(1)[0]
        return f"{name} is {team}'s top scorer with {scored} runs."
    if q == "how many wickets have fallen":
        return f"{team} have lost {last.cumulative_wickets} wickets. The score is {score}."
    if q == "what is the current run rate":
        return f"{team}'s run rate is {last.crr:.2f} after {done} overs."
    if q == "who is bowling":
        mine = [b for b in now if b.bowler == last.bowler]
        taken = sum(b.is_wicket and b.dismissal_type not in NOT_BOWLER for b in mine)
        return f"{last.bowler} is bowling and has {taken} wicket(s) this innings."
    if q == "how has the innings progressed":
        by_over = Counter()
        for b in now:
            by_over[b.over_index + 1] += b.total_runs
        best, runs = by_over.most_common(1)[0]
        return (f"{team} are {score} after {done} overs at {last.crr:.2f} an over. "
                f"Their biggest over so far is over {best}, worth {runs} runs.")
    return None


async def answer_question(db: Session, match: Match, question: str) -> str:
    seq = replay_engine.current_seq
    balls = (
        db.query(Ball)
        .filter(Ball.match_id == match.id, Ball.game_no == match.current_game_no, Ball.seq <= seq)
        .order_by(Ball.seq)
        .all()
    )
    if not balls:
        return "The match is about to start. Ask me again after the first ball."

    answer = quick_answer(question, balls)
    if answer:
        return answer

    history = [
        f"{b.innings}|{b.over_index}.{b.ball_in_over}|{b.batter}|{b.bowler}|{b.batter_runs}|"
        f"{b.extras}|{(b.player_out or 'unknown') if b.is_wicket else '-'}|"
        f"{b.cumulative_runs}/{b.cumulative_wickets}"
        for b in balls
    ]
    try:
        answer = await analyse_match(question=question, match_history=history)
    except Exception:
        logger.exception("Ask the match failed")
        return UNKNOWN

    answer = re.sub(r"\*\*|__|^#+\s*", "", answer, flags=re.M)
    return UNKNOWN if LEAK.search(answer) else answer
