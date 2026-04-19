from sqlalchemy import Column, String, Boolean, Enum
from app.models.base import BaseModel


class User(BaseModel):
    __tablename__ = "users"

    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)
    full_name = Column(String(50), nullable=False)
    avatar = Column(String(500), default="")
    role = Column(Enum("student", "teacher", "admin"), default="student")
    is_active = Column(Boolean, default=True)