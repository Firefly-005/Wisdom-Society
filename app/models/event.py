from sqlalchemy import Column, String, Text, DateTime, Integer, Enum
from app.models.base import BaseModel


class Event(BaseModel):
    __tablename__ = "events"

    club_id = Column(String(36), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    location = Column(String(200))
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    max_participants = Column(Integer, default=0)
    checkin_code = Column(String(100), unique=True)
    status = Column(Enum("draft", "published", "ongoing", "ended", "cancelled"), default="draft")