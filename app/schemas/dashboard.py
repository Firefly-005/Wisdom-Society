from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class OverviewStats(BaseModel):
    total_users: int
    total_clubs: int
    total_events: int
    total_checkins: int
    new_users_month: int
    new_events_month: int
    participation_rate: float
    update_time: str

class ClubRankingItem(BaseModel):
    id: str
    name: str
    category: str
    checkin_count: int
    member_count: int
    avg_per_member: float

class HeatmapData(BaseModel):
    hour: int
    count: int

class PointsRankingItem(BaseModel):
    user_id: str
    username: str
    full_name: str
    total_points: int