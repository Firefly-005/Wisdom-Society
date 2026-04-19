from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ClubBase(BaseModel):
    name: str
    description: Optional[str] = None
    category: str = "综合"


class ClubCreate(ClubBase):
    pass


class ClubUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    logo: Optional[str] = None
    category: Optional[str] = None


class ClubInDB(ClubBase):
    id: str
    logo: str
    president_id: str
    created_at: datetime

    class Config:
        from_attributes = True