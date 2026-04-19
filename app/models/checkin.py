from sqlalchemy import Column, String, DateTime
from app.models.base import BaseModel


class Checkin(BaseModel):
    __tablename__ = "checkins"

    event_id = Column(String(36), index=True, nullable=False)
    user_id = Column(String(36), index=True, nullable=False)
    checkin_time = Column(DateTime, nullable=False)
    qr_code_data = Column(String(500))