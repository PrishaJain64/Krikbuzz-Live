
import asyncio

from fastapi import WebSocket


class ConnectionState:
    def __init__(self, since: int):
        self.last_seq = since
        self.lock = asyncio.Lock()


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[WebSocket, ConnectionState] = {}

    async def connect(self, websocket: WebSocket, since: int):
        await websocket.accept()

        state = ConnectionState(since)

        # Lock before registering the connection.
        # This prevents live events overtaking catch-up events.
        await state.lock.acquire()

        self.active_connections[websocket] = state
        return state

    def disconnect(self, websocket: WebSocket):
        self.active_connections.pop(websocket, None)

    async def broadcast(self, message: dict):
        disconnected = []

        for connection, state in list(self.active_connections.items()):
            try:
                async with state.lock:
                    if message.get("type") == "ball":
                        seq = message["seq"]

                        if seq <= state.last_seq:
                            continue

                        await connection.send_json(message)
                        state.last_seq = seq

                    else:
                        await connection.send_json(message)

                        if message.get("type") == "match_reset":
                            state.last_seq = 0

            except Exception:
                disconnected.append(connection)

        for connection in disconnected:
            self.disconnect(connection)


manager = ConnectionManager()
