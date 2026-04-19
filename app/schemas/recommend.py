from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class RecommendEvent(BaseModel):
    id: str
    title: str
    club_id: str
    location: str
    start_time: str
    description: Optional[str] = None
    reason: str

class HotEvent(BaseModel):
    id: str
    title: str
    location: str
    start_time: str
    checkin_count: int
    reason: str