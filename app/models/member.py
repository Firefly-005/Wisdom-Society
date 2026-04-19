from sqlalchemy import Column, String, Enum
from app.models.base import BaseModel


class Member(BaseModel):
    __tablename__ = "members"

    user_id = Column(String(36), index=True, nullable=False)
    club_id = Column(String(36), index=True, nullable=False)
    role = Column(Enum("president", "vice_president", "member"), default="member")
    status = Column(Enum("pending", "approved", "rejected"), default="pending")