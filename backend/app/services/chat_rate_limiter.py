
import time
import uuid

from redis.asyncio import Redis

from app.core.config import settings


WINDOW_SECONDS = 10
MAX_MESSAGES = 5

RATE_LIMIT_SCRIPT = """
local key = KEYS[1]
local now = tonumber(ARGV[1])
local cutoff = now - tonumber(ARGV[2])
local message_id = ARGV[3]
local max_messages = tonumber(ARGV[4])

redis.call("ZREMRANGEBYSCORE", key, "-inf", cutoff)

local count = redis.call("ZCARD", key)

if count >= max_messages then
    return 0
end

redis.call("ZADD", key, now, message_id)
redis.call("EXPIRE", key, tonumber(ARGV[2]) + 1)

return 1
"""


async def check_chat_rate_limit(user_id: int, match_id: str) -> bool:
    redis = Redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
    )

    key = f"chat:rate:{match_id}:{user_id}"

    try:
        result = await redis.eval(
            RATE_LIMIT_SCRIPT,
            1,
            key,
            time.time(),
            WINDOW_SECONDS,
            str(uuid.uuid4()),
            MAX_MESSAGES,
        )

        return result == 1

    finally:
        await redis.aclose()
