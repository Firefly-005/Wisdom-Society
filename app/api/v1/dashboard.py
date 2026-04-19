from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.api import deps
from app.core.database import get_db
from app.models.user import User
from app.models.club import Club
from app.models.event import Event
from app.models.checkin import Checkin
from app.models.member import Member
from app.models.points import PointsRecord
from datetime import datetime, timedelta
from typing import List, Dict

router = APIRouter(prefix="/dashboard", tags=["数据看板"])


@router.get("/overview")
def get_overview_stats(
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    now = datetime.now()
    month_ago = now - timedelta(days=30)

    total_users = db.query(User).count()
    total_clubs = db.query(Club).count()
    total_events = db.query(Event).count()
    total_checkins = db.query(Checkin).count()

    new_users_month = db.query(User).filter(User.created_at >= month_ago).count()
    new_events_month = db.query(Event).filter(Event.created_at >= month_ago).count()

    # 整体参与率
    total_capacity = db.query(func.sum(Event.max_participants)).scalar() or 1
    participation_rate = round((total_checkins / total_capacity) * 100, 2)

    return {
        "total_users": total_users,
        "total_clubs": total_clubs,
        "total_events": total_events,
        "total_checkins": total_checkins,
        "new_users_month": new_users_month,
        "new_events_month": new_events_month,
        "participation_rate": participation_rate,
        "update_time": now.isoformat()
    }


@router.get("/club-ranking")
def get_club_ranking(
        limit: int = Query(10, ge=1, le=50),
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    ranking = db.query(
        Club.id,
        Club.name,
        Club.category,
        func.count(Checkin.id).label('checkin_count')
    ).outerjoin(
        Event, Club.id == Event.club_id
    ).outerjoin(
        Checkin, Event.id == Checkin.event_id
    ).group_by(
        Club.id
    ).order_by(
        func.count(Checkin.id).desc()
    ).limit(limit).all()

    result = []
    for club in ranking:
        member_count = db.query(Member).filter(Member.club_id == club.id, Member.status == "approved").count()
        result.append({
            "id": club.id,
            "name": club.name,
            "category": club.category,
            "checkin_count": club.checkin_count,
            "member_count": member_count,
            "avg_per_member": round(club.checkin_count / member_count, 2) if member_count > 0 else 0
        })
    return result


@router.get("/checkin-heatmap")
def get_checkin_heatmap(
        days: int = Query(7, ge=1, le=30),
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    start_date = datetime.now() - timedelta(days=days)

    heatmap_data = db.query(
        extract('hour', Checkin.checkin_time).label('hour'),
        func.count(Checkin.id).label('count')
    ).filter(
        Checkin.checkin_time >= start_date
    ).group_by(
        'hour'
    ).order_by(
        'hour'
    ).all()

    return [{"hour": int(h), "count": c} for h, c in heatmap_data]


@router.get("/points-ranking")
def get_points_ranking(
        limit: int = Query(10, ge=1, le=50),
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    ranking = db.query(
        User.id,
        User.username,
        User.full_name,
        func.sum(PointsRecord.points).label('total_points')
    ).join(
        PointsRecord, User.id == PointsRecord.user_id
    ).group_by(
        User.id
    ).order_by(
        func.sum(PointsRecord.points).desc()
    ).limit(limit).all()

    return [
        {
            "user_id": r.id,
            "username": r.username,
            "full_name": r.full_name,
            "total_points": r.total_points or 0
        }
        for r in ranking
    ]