from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.api import deps
from app.core.database import get_db
from app.models.user import User
from app.models.points import PointsRecord
from datetime import datetime, timedelta
import random
from typing import Optional

router = APIRouter(prefix="/lottery", tags=["签到抽奖"])


@router.post("/signin-bonus")
def signin_bonus(
        event_id: Optional[str] = None,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    base_points = 5

    # 检查连续签到
    yesterday = datetime.now() - timedelta(days=1)
    yesterday_signin = db.query(PointsRecord).filter(
        PointsRecord.user_id == current_user.id,
        PointsRecord.created_at >= yesterday,
        PointsRecord.reason == "signin"
    ).first()

    bonus = 3 if yesterday_signin else 0
    total_gained = base_points + bonus

    record = PointsRecord(
        user_id=current_user.id,
        points=total_gained,
        reason="signin",
        description=f"签到获得{total_gained}积分" + (", 连续签到奖励+3" if bonus else "")
    )
    db.add(record)
    db.commit()

    total_points = db.query(PointsRecord).filter(
        PointsRecord.user_id == current_user.id
    ).with_entities(func.sum(PointsRecord.points)).scalar() or 0

    return {
        "points_gained": total_gained,
        "total_points": total_points,
        "continuous_bonus": bonus,
        "has_lottery_chance": True
    }


@router.post("/draw")
def lottery_draw(
        event_id: Optional[str] = None,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    prizes = [
        {"name": "10积分", "value": 10, "prob": 0.30},
        {"name": "5积分", "value": 5, "prob": 0.40},
        {"name": "2积分", "value": 2, "prob": 0.20},
        {"name": "谢谢参与", "value": 0, "prob": 0.10},
    ]

    rand = random.random()
    cumulative = 0
    prize = prizes[0]

    for p in prizes:
        cumulative += p["prob"]
        if rand <= cumulative:
            prize = p
            break

    if prize["value"] > 0:
        record = PointsRecord(
            user_id=current_user.id,
            points=prize["value"],
            reason="lottery",
            description=f"抽中获得{prize['name']}"
        )
        db.add(record)
        db.commit()

    total_points = db.query(PointsRecord).filter(
        PointsRecord.user_id == current_user.id
    ).with_entities(func.sum(PointsRecord.points)).scalar() or 0

    return {
        "prize_name": prize["name"],
        "prize_type": "points",
        "points_gained": prize["value"],
        "total_points": total_points,
        "message": f"恭喜获得{prize['name']}！" if prize["value"] > 0 else "很遗憾，没有中奖"
    }


@router.get("/points")
def get_my_points(
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    total_points = db.query(PointsRecord).filter(
        PointsRecord.user_id == current_user.id
    ).with_entities(func.sum(PointsRecord.points)).scalar() or 0

    return {
        "user_id": current_user.id,
        "username": current_user.username,
        "full_name": current_user.full_name,
        "total_points": total_points
    }


@router.get("/points-history")
def get_points_history(
        limit: int = 20,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    records = db.query(PointsRecord).filter(
        PointsRecord.user_id == current_user.id
    ).order_by(
        PointsRecord.created_at.desc()
    ).limit(limit).all()

    return [
        {
            "points": r.points,
            "reason": r.reason,
            "description": r.description,
            "time": r.created_at.isoformat()
        }
        for r in records
    ]