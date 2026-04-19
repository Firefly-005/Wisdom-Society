from pydantic import BaseModel
from typing import Optional

class WebSocketMessage(BaseModel):
    type: str
    event_id: Optional[str] = None
    event_title: Optional[str] = None
    user_name: Optional[str] = None
    checkin_time: Optional[str] = None
    total_checkins: Optional[int] = None
    max_participants: Optional[int] = None