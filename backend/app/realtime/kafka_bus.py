"""Kafka producer. The worker process consumes what is sent here."""
import asyncio
import json
import logging

from aiokafka import AIOKafkaProducer

logger = logging.getLogger(__name__)
TOPIC = "match-events"


class KafkaBus:
    def __init__(self, servers: str):
        self.servers = servers
        self.producer = None
        self.task = None

    def start(self):
        if self.servers:
            self.task = asyncio.create_task(self._connect())

    async def _connect(self):
        while True:
            producer = AIOKafkaProducer(bootstrap_servers=self.servers)
            try:
                await producer.start()
                self.producer = producer
                logger.info("Kafka connected")
                return
            except Exception:
                logger.warning("Kafka unavailable, retrying")
                await producer.stop()
                await asyncio.sleep(5)

    async def send(self, event: dict) -> bool:
        """False means Kafka did not take it, so the caller must do the work."""
        if not self.producer:
            return False
        try:
            await asyncio.wait_for(
                self.producer.send_and_wait(TOPIC, json.dumps(event).encode(), key=b"demo"), 2)
            return True
        except Exception:
            logger.warning("Kafka publish failed")
            return False

    async def stop(self):
        if self.task:
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
        if self.producer:
            await self.producer.stop()
