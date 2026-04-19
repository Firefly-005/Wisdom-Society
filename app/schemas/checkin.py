from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CheckinCreate(BaseModel):
    event_id: str
    qr_code_data: str


class CheckinInDB(BaseModel):
    id: str
    event_id: str
    user_id: str
    checkin_time: datetime

    class Config:
        from_attributes = True


class CheckinStats(BaseModel):
    total: int
    checked_in: int
    rate: float