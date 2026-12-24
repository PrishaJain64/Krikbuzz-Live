
from fastapi import FastAPI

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
