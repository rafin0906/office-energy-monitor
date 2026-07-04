from __future__ import annotations

from typing import Set

from fastapi import WebSocket
from pydantic import BaseModel


class WebSocketManager:
    def __init__(self):
        self._connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self._connections.discard(websocket)

    async def broadcast(self, payload: BaseModel | dict) -> None:
        if not self._connections:
            return
        if isinstance(payload, BaseModel):
            text = payload.model_dump_json()
        else:
            import json
            text = json.dumps(payload, default=str)
        dead = []
        for connection in list(self._connections):
            try:
                await connection.send_text(text)
            except Exception:
                dead.append(connection)
        for connection in dead:
            self.disconnect(connection)
