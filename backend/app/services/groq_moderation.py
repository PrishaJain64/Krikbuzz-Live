
import asyncio
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from app.core.config import settings


def _check_message(text: str) -> bool:
    url = "https://api.groq.com/openai/v1/chat/completions"

    payload = {
        "model": settings.GROQ_MODEL,
        "temperature": 0,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a chat moderation classifier. "
                    "Identify targeted harassment, hate speech, threats, "
                    "and abusive personal attacks. "
                    "Ordinary cricket banter, criticism, and disagreement "
                    "are allowed. "
                    "Reply with exactly SAFE or UNSAFE."
                ),
            },
            {
                "role": "user",
                "content": text,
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

    decision = (
        result["choices"][0]["message"]["content"].strip().upper()
    )

    if decision not in {"SAFE", "UNSAFE"}:
        raise ValueError("Unexpected moderation response")

    return decision == "SAFE"


async def moderate_with_llm(text: str) -> bool:
    return await asyncio.to_thread(_check_message, text)
