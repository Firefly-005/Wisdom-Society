from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.user import User
from app.models.club import Club
from app.models.event import Event
from app.models.checkin import Checkin
from app.models.member import Member
from datetime import datetime, timedelta


class DashboardService:
    @staticmethod
    def get_overview_stats(db: Session):
        now = datetime.now()
        month_ago = now - timedelta(days=30)

        total_users = db.query(User).count()
        total_clubs = db.query(Club).count()
        total_events = db.query(Event).count()
        total_checkins = db.query(Checkin).count()

        new_users_month = db.query(User).filter(User.created_at >= month_ago).count()
        new_events_month = db.query(Event).filter(Event.created_at >= month_ago).count()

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

    @staticmethod
    def get_club_ranking(db: Session, limit: int = 10):
        ranking = db.query(
            Club.id, Club.name, Club.category,
            func.count(Checkin.id).label('checkin_count')
        ).outerjoin(Event, Club.id == Event.club_id) \
            .outerjoin(Checkin, Event.id == Checkin.event_id) \
            .group_by(Club.id).order_by(func.count(Checkin.id).desc()).limit(limit).all()

        result = []
        for club in ranking:
            member_count = db.query(Member).filter(
                Member.club_id == club.id,
                Member.status == "approved"
            ).count()
            result.append({
                "id": club.id,
                "name": club.name,
                "category": club.category,
                "checkin_count": club.checkin_count,
                "member_count": member_count
            })
        return result