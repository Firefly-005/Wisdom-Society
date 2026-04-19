from fastapi import WebSocket, WebSocketDisconnect, APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.event import Event
from app.models.checkin import Checkin
from datetime import datetime
from typing import Dict, Set
import json

router = APIRouter(tags=["WebSocket"])


class ConnectionManager:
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

    async def broadcast_checkin(self, event_id: str, message: dict):
        if event_id in self.active_connections:
            for connection in self.active_connections[event_id]:
                try:
                    await connection.send_json(message)
                except:
                    pass


manager = ConnectionManager()


@router.websocket("/ws/checkin/{event_id}")
async def websocket_checkin(
        websocket: WebSocket,
        event_id: str,
        db: Session = Depends(get_db)
):
    await manager.connect(websocket, event_id)

    try:
        event = db.query(Event).filter(Event.id == event_id).first()
        if event:
            total_checkins = db.query(Checkin).filter(Checkin.event_id == event_id).count()
            await websocket.send_json({
                "type": "init",
                "event_id": event_id,
                "event_title": event.title,
                "total_checkins": total_checkins,
                "max_participants": event.max_participants
            })

        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        manager.disconnect(websocket, event_id)