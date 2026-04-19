from sqlalchemy.orm import Session
from app.models.event import Event
from app.schemas.event import EventCreate, EventUpdate
from typing import Optional, List
from datetime import datetime
import hashlib


class EventService:
    @staticmethod
    def generate_checkin_code(event_id: str, club_id: str) -> str:
        data = f"{event_id}:{club_id}:{datetime.now().timestamp()}"
        return hashlib.md5(data.encode()).hexdigest()[:16]

    @staticmethod
    def create_event(db: Session, event_data: EventCreate) -> Event:
        db_event = Event(
            club_id=event_data.club_id,
            title=event_data.title,
            description=event_data.description,
            location=event_data.location,
            start_time=event_data.start_time,
            end_time=event_data.end_time,
            max_participants=event_data.max_participants,
            status="published"
        )
        db.add(db_event)
        db.flush()

        db_event.checkin_code = EventService.generate_checkin_code(db_event.id, event_data.club_id)

        db.commit()
        db.refresh(db_event)
        return db_event

    @staticmethod
    def get_events_by_club(db: Session, club_id: str, skip: int = 0, limit: int = 50) -> List[Event]:
        return db.query(Event).filter(Event.club_id == club_id).order_by(Event.start_time.desc()).offset(skip).limit(
            limit).all()

    @staticmethod
    def get_upcoming_events(db: Session, limit: int = 20) -> List[Event]:
        now = datetime.now()
        return db.query(Event).filter(Event.start_time > now, Event.status == "published").order_by(
            Event.start_time).limit(limit).all()