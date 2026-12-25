
import asyncio
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from app.core.config import settings


def _generate_commentary(ball: dict) -> str:
    url = "https://api.groq.com/openai/v1/chat/completions"

    payload = {
        "model": settings.GROQ_MODEL,
        "temperature": 0.7,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a professional live cricket commentator. "
                    "Write one concise, engaging commentary line for "
                    "the delivery described. Use only the supplied facts. "
                    "Never invent events, player reactions, or match details. "
                    "Keep the commentary natural and suitable for a live "
                    "cricket broadcast. Return only the commentary line."
                ),
            },
            {
                "role": "user",
                "content": json.dumps(ball),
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
        with urlopen(request, timeout=15) as response:
            result = json.loads(response.read())
    except HTTPError as error:
        error_body = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Groq API error {error.code}: {error_body}"
        ) from error

    commentary = (
        result["choices"][0]["message"]["content"].strip()
    )

    if not commentary:
        raise ValueError("Groq returned empty commentary")
    return commentary


async def generate_commentary(ball: dict) -> str:
    return await asyncio.to_thread(_generate_commentary, ball)
