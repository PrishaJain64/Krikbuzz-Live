"""Kafka event log. One consumer group across all servers sends the push alerts."""
import asyncio
import json
import logging
import time

from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

from app.services import push_service

logger = logging.getLogger(__name__)
TOPIC = "match-events"


class KafkaBus:
    def __init__(self, servers: str):
        self.servers = servers
        self.producer = None
        self.task = None

    def start(self):
        if self.servers:
            self.task = asyncio.create_task(self._run())

    async def publish(self, event: dict):
        if self.producer:
            try:
                await asyncio.wait_for(
                    self.producer.send_and_wait(TOPIC, json.dumps(event).encode(), key=b"demo"), 2)
                return
            except Exception:
                logger.warning("Kafka publish failed; sending the alert directly")
        push_service.queue(event)

    async def _run(self):
        while True:
            producer = AIOKafkaProducer(bootstrap_servers=self.servers)
            consumer = AIOKafkaConsumer(TOPIC, bootstrap_servers=self.servers, group_id="push-notifications")
            try:
                await producer.start()
                await consumer.start()
                self.producer = producer
                logger.info("Kafka connected")
                async for message in consumer:
                    # Old match events are not worth a notification
                    if time.time() - message.timestamp / 1000 < 120:
                        push_service.queue(json.loads(message.value))
            except Exception:
                logger.exception("Kafka unavailable, retrying")
                await asyncio.sleep(5)
            finally:
                self.producer = None
                await consumer.stop()
                await producer.stop()

    async def stop(self):
        if self.task:
            self.task.cancel()
            await asyncio.gather(self.task, return_exceptions=True)
