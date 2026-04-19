from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api import deps
from app.core.database import get_db
from app.models.user import User
from app.models.event import Event
from app.models.checkin import Checkin
from app.models.club import Club
from datetime import datetime
from typing import List, Dict

router = APIRouter(prefix="/recommend", tags=["智能推荐"])


@router.get("/events")
def recommend_events(
        limit: int = Query(5, ge=1, le=20),
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    # 获取用户签到过的活动
    user_checkins = db.query(Checkin).filter(Checkin.user_id == current_user.id).all()
    event_ids = [c.event_id for c in user_checkins]

    if event_ids:
        # 获取这些活动的社团类别
        events = db.query(Event).filter(Event.id.in_(event_ids)).all()
        club_ids = list(set([e.club_id for e in events]))
        clubs = db.query(Club).filter(Club.id.in_(club_ids)).all()

        if clubs:
            # 找出最常参与的社团类别
            category_count = {}
            for club in clubs:
                category_count[club.category] = category_count.get(club.category, 0) + 1
            top_category = max(category_count, key=category_count.get)

            # 推荐同类别的即将开始的活动
            recommended = db.query(Event).join(
                Club, Event.club_id == Club.id
            ).filter(
                Club.category == top_category,
                Event.start_time > datetime.now(),
                Event.status == "published"
            ).order_by(
                Event.start_time
            ).limit(limit).all()

            return [
                {
                    "id": e.id,
                    "title": e.title,
                    "club_id": e.club_id,
                    "location": e.location,
                    "start_time": e.start_time.isoformat(),
                    "description": e.description,
                    "reason": f"根据你对{top_category}的兴趣推荐"
                }
                for e in recommended
            ]

    # 冷启动：推荐热门活动
    hot_events = db.query(Event).filter(
        Event.start_time > datetime.now(),
        Event.status == "published"
    ).order_by(
        Event.created_at.desc()
    ).limit(limit).all()

    return [
        {
            "id": e.id,
            "title": e.title,
            "club_id": e.club_id,
            "location": e.location,
            "start_time": e.start_time.isoformat(),
            "description": e.description,
            "reason": "热门活动推荐"
        }
        for e in hot_events
    ]


@router.get("/hot-events")
def get_hot_events(
        limit: int = Query(5, ge=1, le=20),
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    hot_events = db.query(
        Event,
        func.count(Checkin.id).label('checkin_count')
    ).outerjoin(
        Checkin, Event.id == Checkin.event_id
    ).filter(
        Event.start_time > datetime.now(),
        Event.status == "published"
    ).group_by(
        Event.id
    ).order_by(
        func.count(Checkin.id).desc()
    ).limit(limit).all()

    return [
        {
            "id": e.id,
            "title": e.title,
            "location": e.location,
            "start_time": e.start_time.isoformat(),
            "checkin_count": count,
            "reason": "热门活动推荐"
        }
        for e, count in hot_events
    ]