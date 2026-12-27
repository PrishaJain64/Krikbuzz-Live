import asyncio
import json
import logging
import re
from collections import Counter
from urllib.request import Request, urlopen

from sqlalchemy.exc import IntegrityError

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.ball import Ball
from app.models.innings_summary import InningsSummary

logger = logging.getLogger(__name__)
NOT_BOWLER = {"run out", "retired hurt", "retired out", "obstructing the field"}
PROMPT = ("Write a 2 to 3 sentence cricket innings summary using only these facts. "
          "Write numbers as digits, copy them exactly and calculate nothing new. "
          "Return only the summary.")


def pick_facts(balls):
    runs, wickets = Counter(), Counter()
    for b in balls:
        runs[b.batter] += b.batter_runs
        if b.is_wicket and b.dismissal_type not in NOT_BOWLER:
            wickets[b.bowler] += 1
    last = balls[-1]
    batter, scored = runs.most_common(1)[0]
    facts = {
        "innings": last.innings,
        "score": f"{last.cumulative_runs}/{last.cumulative_wickets}",
        "overs": f"{last.cumulative_legal_balls // 6}.{last.cumulative_legal_balls % 6}",
        "top_batter": f"{batter}, {scored} runs",
    }
    if wickets:
        name, taken = wickets.most_common(1)[0]
        facts["top_bowler"] = f"{name}, {taken} wickets"
    # Three biggest moments (wicket, six, four, then most runs), shown in match order
    weight = lambda b: 3 if b.is_wicket else {6: 2, 4: 1}.get(b.batter_runs, 0)
    best = sorted(balls, key=lambda b: (weight(b), b.total_runs), reverse=True)[:3]
    highlights = [{
        "seq": b.seq,
        "text": f"{b.over_index}.{b.ball_in_over} " + (
            f"{b.player_out} out, bowler {b.bowler}" if b.is_wicket
            else f"{b.batter} scores {b.batter_runs} off {b.bowler}"),
    } for b in sorted(best, key=lambda b: b.seq)]
    return facts, highlights


def template(f):
    text = f"Innings {f['innings']} ended on {f['score']} after {f['overs']} overs. Top batter: {f['top_batter']}."
    return text + (f" Top bowler: {f['top_bowler']}." if "top_bowler" in f else "")


def word(facts):
    body = {"model": settings.GROQ_MODEL, "temperature": 0.3, "messages": [
        {"role": "system", "content": PROMPT}, {"role": "user", "content": json.dumps(facts)}]}
    request = Request(
        "https://api.groq.com/openai/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}",
                 "Content-Type": "application/json", "User-Agent": "KrikbuzzLive/1.0"},
    )
    with urlopen(request, timeout=20) as response:
        text = json.load(response)["choices"][0]["message"]["content"].strip()
    # Reject any number that is not in the facts
    if not text or not set(re.findall(r"\d+", text)) <= set(re.findall(r"\d+", json.dumps(facts))):
        raise ValueError("Unusable summary")
    return text


def build(match_id, game_no, innings):
    """Return this replay's stored summary, creating it once."""
    with SessionLocal() as db:
        row = db.query(InningsSummary).filter_by(match_id=match_id, game_no=game_no, innings=innings).first()
        if row is None:
            balls = (db.query(Ball)
                     .filter_by(match_id=match_id, game_no=game_no, innings=innings)
                     .order_by(Ball.seq).all())
            facts, highlights = pick_facts(balls)
            try:
                text = word(facts)
            except Exception:
                logger.warning("Using template summary", exc_info=True)
                text = template(facts)
            row = InningsSummary(match_id=match_id, game_no=game_no, innings=innings, text=text, highlights=highlights)
            db.add(row)
            try:
                db.commit()
            except IntegrityError:
                # Another request saved it first
                db.rollback()
                row = db.query(InningsSummary).filter_by(match_id=match_id, game_no=game_no, innings=innings).one()
        return {"innings": innings, "text": row.text, "highlights": row.highlights}


async def publish_summary(match_id, game_no, innings, publish):
    try:
        summary = await asyncio.to_thread(build, match_id, game_no, innings)
        await publish({"type": "innings_summary", "match_id": match_id, "game_no": game_no, **summary})
    except Exception:
        logger.exception("Innings summary failed")
