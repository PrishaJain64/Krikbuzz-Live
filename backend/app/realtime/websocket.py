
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
        await websocket.close(code=1008, reason="Unknown demo match")
        return

    await manager.connect(websocket, since)

    try:
        state = manager.active_connections[websocket]

        # Hold this connection's lock during catch-up.
        # Live broadcasts must wait until catch-up is complete.
        async with state.lock:
            current_seq = replay_engine.current_seq

            missed_deliveries = await asyncio.to_thread(
                load_deliveries,
                since,
                current_seq,
            )

            for delivery in missed_deliveries:
                if delivery["seq"] > state.last_seq:
                    await websocket.send_json(delivery)
                    state.last_seq = delivery["seq"]

        # Keep the connection open.
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        manager.disconnect(websocket)

    except Exception:
        manager.disconnect(websocket)
        raise