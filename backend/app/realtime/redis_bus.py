
import asyncio
import json
import logging

from redis.asyncio import Redis

from app.realtime.manager import manager

logger = logging.getLogger(__name__)

CHANNEL = "krikbuzz:match:demo:balls"


class RedisBus:
    def __init__(self, redis_url: str):
        self.redis = Redis.from_url(
            redis_url,
            decode_responses=True,
        )
        self.pubsub = None
        self.listener_task = None
        self.on_event = lambda event: None

    async def start(self):
        """Connect and subscribe before the replay starts."""

        await self.redis.ping()

        self.pubsub = self.redis.pubsub()
        await self.pubsub.subscribe(CHANNEL)

        self.listener_task = asyncio.create_task(
            self._listen()
        )

        logger.info("Redis subscribed to %s", CHANNEL)

    async def publish(self, event: dict):
        """Publish one match event to Redis."""

        await self.redis.publish(
            CHANNEL,
            json.dumps(event),
        )

    async def _listen(self):
        """Receive Redis events and distribute them to WebSockets."""

        while True:
            try:
                message = await self.pubsub.get_message(
                    ignore_subscribe_messages=True,
                    timeout=1.0,
                )

                if message and message["type"] == "message":
                    event = json.loads(message["data"])
                    self.on_event(event)
                    await manager.broadcast(event)

                else:
                    await asyncio.sleep(0.01)

            except asyncio.CancelledError:
                raise

            except Exception:
                logger.exception("Redis subscriber error")
                await asyncio.sleep(2)

    async def stop(self):
        """Cleanly close Redis connections."""

        if self.listener_task:
            self.listener_task.cancel()

            try:
                await self.listener_task
            except asyncio.CancelledError:
                pass

        if self.pubsub:
            await self.pubsub.aclose()

        await self.redis.aclose()
