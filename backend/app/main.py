
from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.matches import router as matches_router


app = FastAPI(
    title="Krikbuzz Live API",
    description="Real-time cricket match centre",
    version="1.0.0"
)


@app.get("/api/health")
def health_check():

    return {
        "status": "ok"
    }


app.include_router(auth_router)
app.include_router(matches_router)
