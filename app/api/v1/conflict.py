from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api import deps
from app.core.database import get_db
from app.models.user import User
from app.models.event import Event
from app.models.checkin import Checkin
from app.models.club import Club
from datetime import datetime
from typing import List, Dict

router = APIRouter(prefix="/conflict", tags=["冲突检测"])


@router.get("/user-check")
def check_user_conflict(
        start_time: str,
        end_time: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    try:
        start = datetime.fromisoformat(start_time)
        end = datetime.fromisoformat(end_time)
    except ValueError:
        raise HTTPException(status_code=400, detail="时间格式错误，请使用 ISO 格式")

    # 获取用户已签到的活动
    user_events = db.query(Event).join(
        Checkin, Event.id == Checkin.event_id
    ).filter(
        Checkin.user_id == current_user.id,
        Event.status == "published"
    ).all()

    conflicts = []
    for event in user_events:
        if not (end <= event.start_time or start >= event.end_time):
            conflicts.append({
                "event_id": event.id,
                "title": event.title,
                "start_time": event.start_time.isoformat(),
                "end_time": event.end_time.isoformat(),
                "location": event.location,
                "conflict_type": "time"
            })

    return {
        "has_conflict": len(conflicts) > 0,
        "conflicts": conflicts,
        "conflict_count": len(conflicts)
    }


@router.get("/venue-check")
def check_venue_conflict(
        club_id: str,
        location: str,
        start_time: str,
        end_time: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    try:
        start = datetime.fromisoformat(start_time)
        end = datetime.fromisoformat(end_time)
    except ValueError:
        raise HTTPException(status_code=400, detail="时间格式错误")

    # 检查该场地的其他活动
    conflicts = db.query(Event).filter(
        Event.club_id != club_id,
        Event.location == location,
        Event.status == "published",
        Event.start_time < end,
        Event.end_time > start
    ).all()

    return {
        "location": location,
        "has_conflict": len(conflicts) > 0,
        "conflicts": [
            {
                "event_id": e.id,
                "title": e.title,
                "club_id": e.club_id,
                "start_time": e.start_time.isoformat(),
                "end_time": e.end_time.isoformat()
            }
            for e in conflicts
        ]
    }


@router.get("/suggest-time")
def suggest_alternative_time(
        club_id: str,
        duration_hours: int = Query(2, ge=1, le=8),
        days_range: int = Query(14, ge=1, le=30),
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    from datetime import timedelta

    now = datetime.now()
    end_date = now + timedelta(days=days_range)

    # 获取社团已有的活动
    existing_events = db.query(Event).filter(
        Event.club_id == club_id,
        Event.start_time >= now,
        Event.start_time <= end_date,
        Event.status == "published"
    ).all()

    # 构建被占用的时间段
    occupied = [(e.start_time, e.end_time) for e in existing_events]

    # 推荐时间段（推荐上午10点或下午2点）
    suggestions = []
    time_slots = [10, 14]  # 上午10点，下午2点

    for day_offset in range(1, days_range + 1):
        if len(suggestions) >= 5:
            break

        for hour in time_slots:
            slot_start = now.replace(hour=hour, minute=0, second=0, microsecond=0) + timedelta(days=day_offset)
            slot_end = slot_start + timedelta(hours=duration_hours)

            # 检查是否冲突
            has_conflict = False
            for occ_start, occ_end in occupied:
                if not (slot_end <= occ_start or slot_start >= occ_end):
                    has_conflict = True
                    break

            if not has_conflict and slot_start > now:
                suggestions.append({
                    "start_time": slot_start.isoformat(),
                    "end_time": slot_end.isoformat(),
                    "duration_hours": duration_hours,
                    "is_available": True
                })
                break

    return {
        "club_id": club_id,
        "duration_hours": duration_hours,
        "suggestions": suggestions,
        "message": f"为您推荐了{len(suggestions)}个可用时间段"
    }