
import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from app.realtime.manager import manager
from app.engine.replay import load_deliveries, replay_engine


router = APIRouter()


@router.websocket("/ws")
async def match_websocket(
    websocket: WebSocket,
    matchId: str = Query(...),
    since: int = Query(0, ge=0),
):
    if matchId != "demo":
        await websocket.close(
            code=1008,
            reason="Unknown demo match",
        )
        return

    state = await manager.connect(websocket, since)

    try:
        try:
            # The connection lock is already held.
            current_seq = replay_engine.current_seq
            current_ball = replay_engine.current_ball

            # Catch up on the current replay only, never earlier cycles
            missed_deliveries = await asyncio.to_thread(
                load_deliveries,
                since,
                current_seq,
                current_ball["game_no"],
            ) if current_ball else []

            for delivery in missed_deliveries:
                if delivery["seq"] > state.last_seq:
                    await websocket.send_json(delivery)
                    state.last_seq = delivery["seq"]

        finally:
            # Allow live Redis events after catch-up.
            if state.lock.locked():
                state.lock.release()

        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        manager.disconnect(websocket)

    except Exception:
        manager.disconnect(websocket)
        raise
