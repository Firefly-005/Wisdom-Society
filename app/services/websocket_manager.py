from fastapi import WebSocket
from typing import Dict, Set
import asyncio


class WebSocketManager:
    """WebSocket 连接管理器"""

    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, event_id: str):
        await websocket.accept()
        if event_id not in self.active_connections:
            self.active_connections[event_id] = set()
        self.active_connections[event_id].add(websocket)

    def disconnect(self, websocket: WebSocket, event_id: str):
        if event_id in self.active_connections:
            self.active_connections[event_id].discard(websocket)
            if len(self.active_connections[event_id]) == 0:
                del self.active_connections[event_id]

    async def broadcast(self, event_id: str, message: dict):
        if event_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[event_id]:
                try:
                    await connection.send_json(message)
                except:
                    disconnected.add(connection)
            for conn in disconnected:
                self.disconnect(conn, event_id)

    async def broadcast_to_all(self, message: dict):
        for event_id in list(self.active_connections.keys()):
            await self.broadcast(event_id, message)


# 全局实例
ws_manager = WebSocketManager()