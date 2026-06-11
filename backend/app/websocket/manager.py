import json
from typing import Optional
from fastapi import WebSocket, WebSocketDisconnect
from app.core.logging import get_logger

logger = get_logger()


class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[str, list[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, task_id: str):
        await websocket.accept()
        if task_id not in self.active_connections:
            self.active_connections[task_id] = []
        self.active_connections[task_id].append(websocket)
        logger.info(f"WebSocket connected for task: {task_id}")

    def disconnect(self, websocket: WebSocket, task_id: str):
        if task_id in self.active_connections:
            self.active_connections[task_id].remove(websocket)
            if not self.active_connections[task_id]:
                del self.active_connections[task_id]
        logger.info(f"WebSocket disconnected for task: {task_id}")

    async def send_status(self, task_id: str, status: str, progress: Optional[dict] = None):
        if task_id not in self.active_connections:
            return

        message = json.dumps({
            "task_id": task_id,
            "status": status,
            "progress": progress or {},
        })

        dead_connections = []
        for ws in self.active_connections[task_id]:
            try:
                await ws.send_text(message)
            except Exception:
                dead_connections.append(ws)

        for ws in dead_connections:
            self.disconnect(ws, task_id)

    async def broadcast(self, message: dict):
        dead_connections = []
        for task_id, connections in self.active_connections.items():
            for ws in connections:
                try:
                    await ws.send_json(message)
                except Exception:
                    dead_connections.append(ws)

        for ws in dead_connections:
            for task_id in list(self.active_connections.keys()):
                if ws in self.active_connections[task_id]:
                    self.disconnect(ws, task_id)


manager = ConnectionManager()
