
import re
from app.services.groq_moderation import moderate_with_llm

ABUSIVE_WORDS = {
    "fuck",
    "fucking",
    "shit",
    "bullshit",
    "bitch",
    "bastard",
    "asshole",
    "motherfucker",
    "idiot",
    "moron",
    "retard",
}


def contains_abusive_words(text: str) -> bool:
    words = re.findall(r"[a-zA-Z]+", text.lower())

    return any(word in ABUSIVE_WORDS for word in words)

async def moderate_chat_message(text: str) -> bool:
    # Layer 1: Fast local word-list check
    if contains_abusive_words(text):
        return False

    # Layer 2: Groq LLM moderation
    return await moderate_with_llm(text)