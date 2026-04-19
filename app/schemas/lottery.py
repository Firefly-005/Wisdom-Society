from pydantic import BaseModel
from typing import Optional

class SigninBonusResponse(BaseModel):
    points_gained: int
    total_points: int
    continuous_bonus: int
    has_lottery_chance: bool

class LotteryDrawResponse(BaseModel):
    prize_name: str
    prize_type: str
    points_gained: int
    total_points: int
    message: str

class PointsResponse(BaseModel):
    user_id: str
    username: str
    full_name: str
    total_points: int

class PointsHistoryItem(BaseModel):
    points: int
    reason: str
    description: str
    time: str