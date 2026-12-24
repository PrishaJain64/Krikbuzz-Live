
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.matches import router as matches_router
from app.engine.replay import replay_engine

from app.realtime.websocket import router as websocket_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    replay_task = asyncio.create_task(replay_engine.run())

    await asyncio.sleep(0.1)

    yield

    replay_task.cancel()

    try:
        await replay_task
    except asyncio.CancelledError:
        pass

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