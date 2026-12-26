
import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.matches import router as matches_router
from app.core.config import settings
from app.engine.replay import replay_engine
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

    replay_task = asyncio.create_task(
        replay_engine.run(redis_bus.publish)
    )

    logger.info("Krikbuzz Redis replay service started.")

    yield

    replay_task.cancel()

    try:
        await replay_task
    except asyncio.CancelledError:
        pass

    await redis_bus.stop()

    logger.info("Krikbuzz Redis replay service stopped.")


app = FastAPI(
    title="Krikbuzz Live API",
    description="Real-time cricket match centre",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


app.include_router(auth_router)
app.include_router(matches_router)
app.include_router(websocket_router)
app.include_router(profile_router)
