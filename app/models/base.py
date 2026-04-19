from sqlalchemy import Column, DateTime, func
from sqlalchemy.dialects.mysql import CHAR
import uuid
from app.core.database import Base


class BaseModel(Base):
    """所有模型的基类"""
    __abstract__ = True

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)