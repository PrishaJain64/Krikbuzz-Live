
import asyncio
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from app.core.config import settings


def _analyse_match(question: str, match_history: list[str]) -> str:
    url = "https://api.groq.com/openai/v1/chat/completions"

    payload = {
        "model": settings.GROQ_MODEL,
        "temperature": 0.2,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are Krikbuzz Live's cricket match analyst.\n\n"
                    "You will receive ball-by-ball match history. "
                    "Each delivery is represented by pipe-separated fields "
                    "in this exact order:\n"
                    "innings | over.ball | batter | bowler | "
                    "batter_runs | extras | wicket | cumulative_score\n\n"
                    "For example:\n"
                    "1|14.1|Travis Head|Jasprit Bumrah|4|0|-|120/2\n\n"
                    "Interpret the fields as follows:\n"
                    "- innings: innings number\n"
                    "- over.ball: over and delivery number\n"
                    "- batter: player facing the delivery\n"
                    "- bowler: player bowling the delivery\n"
                    "- batter_runs: runs credited to the batter\n"
                    "- extras: extra runs on that delivery\n"
                    "- wicket: dismissed player, or '-' if no wicket\n"
                    "- cumulative_score: team score after that delivery\n\n"
                    "Answer using only the supplied match history. "
                    "Never invent scores, statistics, events, or performances. "
                    "Distinguish batter runs from team runs. "
                    "Analyse scoring patterns and match events when relevant. "
                    "If the history does not contain enough information, "
                    "clearly say so. "
                    "Keep answers concise, clear, and conversational."
                    "Answer naturally, as a professional cricket analyst speaking directly to a cricket fan."
                    "Never mention supplied data, match history, database records, replay, missing deliveries, incomplete overs, or internal system limitations."
                    "Never expose implementation details to the user."
                    "When information is limited, answer using the available facts without drawing attention to data limitations."
                    "Never invent events or statistics to fill gaps."
                    "If a question genuinely cannot be answered, politely say that you cannot determine the answer."
                    "Keep answers concise, engaging, and conversational. "
                    "India bat first and Australia bat second. "
                    "Reply in at most 3 sentences of plain text, with no markdown or lists."
                ),
            },
            {
                "role": "user",
                "content": json.dumps({
                    "question": question,
                    "match_history": match_history,
                }),
            },
        ],
    }

    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "KrikbuzzLive/1.0",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=30) as response:
            result = json.loads(response.read())
    except HTTPError as error:
        error_body = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Groq API error {error.code}: {error_body}"
        ) from error

    answer = result["choices"][0]["message"]["content"].strip()

    if not answer:
        raise ValueError("Groq returned an empty answer")

    return answer


async def analyse_match(
    question: str,
    match_history: list[str],
) -> str:
    return await asyncio.to_thread(
        _analyse_match,
        question,
        match_history,
    )
