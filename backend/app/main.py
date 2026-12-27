from app.engine.replay import replay_engine, run_job
from app.api.push import router as push_router
from app.services import push_service
from app.realtime.cluster import Cluster
from app.realtime.kafka_bus import KafkaBus
from app.api.password import router as password_router

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.matches import router as matches_router
from app.core.config import settings
from app.realtime.redis_bus import RedisBus
from app.realtime.websocket import router as websocket_router
from app.api.profile import router as profile_router

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_bus = RedisBus(settings.REDIS_URL)

    # Establish the Redis subscription before replay begins.
    await redis_bus.start()
    app.state.redis_bus = redis_bus

    publish_event = redis_bus.publish
    kafka = KafkaBus(settings.KAFKA_BOOTSTRAP)
    kafka.start()

    async def publish(event):
        await cluster.remember(event)
        await publish_event(event)  # Redis fans out to every server's WebSockets
        if event.get("type") != "chat" and not await kafka.send(event):
            push_service.queue(event)

    async def dispatch(job, send):
        if not await kafka.send(job):
            await run_job(job, send)

    redis_bus.publish = publish
    replay_engine.dispatch = dispatch
    cluster = Cluster(redis_bus.redis, publish)
    redis_bus.on_event = cluster.on_event
    app.state.cluster = cluster
    await cluster.start()

    yield

    await cluster.stop()
    await kafka.stop()
    await redis_bus.stop()


app = FastAPI(
    title="Krikbuzz Live API",
    description="Real-time cricket match centre",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


app.include_router(password_router)
app.include_router(push_router)
app.include_router(auth_router)
app.include_router(matches_router)
app.include_router(websocket_router)
app.include_router(profile_router)
