from sqlalchemy import Column, String, Integer
from app.models.base import BaseModel


class File(BaseModel):
    __tablename__ = "files"

    filename = Column(String(200), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)
    mime_type = Column(String(100))
    uploader_id = Column(String(36), index=True, nullable=False)
    related_type = Column(String(50))
    related_id = Column(String(36), index=True)