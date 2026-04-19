from sqlalchemy import Column, String, Integer, Enum
from app.models.base import BaseModel


class PointsRecord(BaseModel):
    __tablename__ = "points_records"

    user_id = Column(String(36), index=True, nullable=False)
    points = Column(Integer, nullable=False)
    reason = Column(Enum("signin", "continuous_bonus", "lottery", "exchange"), default="signin")
    description = Column(String(200), default="")