from sqlalchemy.orm import Session
from app.models.event import Event
from app.models.checkin import Checkin
from app.models.club import Club
from datetime import datetime


class RecommendService:
    @staticmethod
    def recommend_for_user(db: Session, user_id: str, limit: int = 5):
        user_checkins = db.query(Checkin).filter(Checkin.user_id == user_id).all()
        event_ids = [c.event_id for c in user_checkins]

        if event_ids:
            events = db.query(Event).filter(Event.id.in_(event_ids)).all()
            club_ids = list(set([e.club_id for e in events]))
            clubs = db.query(Club).filter(Club.id.in_(club_ids)).all()

            if clubs:
                category_count = {}
                for club in clubs:
                    category_count[club.category] = category_count.get(club.category, 0) + 1
                top_category = max(category_count, key=category_count.get)

                recommended = db.query(Event).join(Club).filter(
                    Club.category == top_category,
                    Event.start_time > datetime.now(),
                    Event.status == "published"
                ).order_by(Event.start_time).limit(limit).all()

                return [
                    {"id": e.id, "title": e.title, "reason": f"根据你对{top_category}的兴趣推荐"}
                    for e in recommended
                ]

        hot = db.query(Event).filter(
            Event.start_time > datetime.now(),
            Event.status == "published"
        ).order_by(Event.created_at.desc()).limit(limit).all()

        return [{"id": e.id, "title": e.title, "reason": "热门活动推荐"} for e in hot]