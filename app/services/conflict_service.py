from sqlalchemy.orm import Session
from app.models.event import Event
from app.models.checkin import Checkin
from datetime import datetime


class ConflictService:
    @staticmethod
    def check_user_conflict(db: Session, user_id: str, start_time: datetime, end_time: datetime):
        user_events = db.query(Event).join(
            Checkin, Event.id == Checkin.event_id
        ).filter(
            Checkin.user_id == user_id,
            Event.status == "published"
        ).all()

        conflicts = []
        for event in user_events:
            if not (end_time <= event.start_time or start_time >= event.end_time):
                conflicts.append({
                    "event_id": event.id,
                    "title": event.title,
                    "start_time": event.start_time,
                    "end_time": event.end_time
                })

        return {"has_conflict": len(conflicts) > 0, "conflicts": conflicts}