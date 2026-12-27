"""Kafka workers: commentary, summaries, stats and push. Run: python -m app.worker"""
import asyncio
import json
import logging
import time

from aiokafka import AIOKafkaConsumer

from app.core.config import settings
from app.engine.replay import run_job
from app.realtime.kafka_bus import TOPIC, KafkaBus
from app.realtime.redis_bus import RedisBus
from app.services import push_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("worker")


async def consume(group: str, handle):
    """Each group gets every event once and works through them independently."""
    while True:
        consumer = AIOKafkaConsumer(TOPIC, bootstrap_servers=settings.KAFKA_BOOTSTRAP,
                                    group_id=group, auto_offset_reset="earliest")
        try:
            await consumer.start()
            logger.info("%s worker ready", group)
            async for message in consumer:
                if time.time() - message.timestamp / 1000 > 120:
                    continue  # too old to matter in a live match
                try:
                    await handle(json.loads(message.value))
                except Exception:
                    logger.exception("%s worker failed on an event", group)
        except Exception:
            logger.exception("%s worker lost Kafka, retrying", group)
            await asyncio.sleep(5)
        finally:
            await consumer.stop()


async def main():
    redis_bus = RedisBus(settings.REDIS_URL)
    kafka = KafkaBus(settings.KAFKA_BOOTSTRAP)
    kafka.start()

    async def publish(event):
        await redis_bus.publish(event)  # reaches fans through both API servers
        if not await kafka.send(event):
            push_service.queue(event)

    def jobs(kind):
        async def handle(event):
            if event.get("type") == kind:
                await run_job(event, publish)
        return handle

    async def push(event):
        push_service.queue(event)

    await asyncio.gather(
        consume("commentary", jobs("job.commentary")),
        consume("summaries", jobs("job.summary")),
        consume("stats", jobs("job.stats")),
        consume("push-notifications", push),
    )


if __name__ == "__main__":
    asyncio.run(main())
