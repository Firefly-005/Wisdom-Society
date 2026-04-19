from sqlalchemy import Column, String, Text
from app.models.base import BaseModel


class Club(BaseModel):
    __tablename__ = "clubs"

    name = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(Text)
    logo = Column(String(500), default="")
    category = Column(String(50), default="综合")
    president_id = Column(String(36), index=True, nullable=False)