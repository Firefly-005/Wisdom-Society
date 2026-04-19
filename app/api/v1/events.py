from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.api import deps
from app.core.database import get_db
from app.models.user import User
from app.models.event import Event
from app.models.club import Club
from datetime import datetime
import hashlib
from pydantic import BaseModel

router = APIRouter(prefix="/events", tags=["活动管理"])


class EventCreate(BaseModel):
    club_id: str
    title: str
    description: Optional[str] = None
    location: str
    start_time: datetime
    end_time: datetime
    max_participants: int = 0


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: Optional[str] = None


class EventResponse(BaseModel):
    id: str
    club_id: str
    title: str
    description: Optional[str]
    location: str
    start_time: datetime
    end_time: datetime
    max_participants: int
    checkin_code: Optional[str]
    status: str
    created_at: datetime


@router.post("/", response_model=EventResponse)
def create_event(
        event_data: EventCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    club = db.query(Club).filter(Club.id == event_data.club_id).first()
    if not club:
        raise HTTPException(status_code=404, detail="社团不存在")
    if club.president_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="只有社长可以创建活动")

    event = Event(
        club_id=event_data.club_id,
        title=event_data.title,
        description=event_data.description,
        location=event_data.location,
        start_time=event_data.start_time,
        end_time=event_data.end_time,
        max_participants=event_data.max_participants,
        status="published"
    )
    db.add(event)
    db.flush()

    # 生成签到码
    sign_data = f"{event.id}:{event.club_id}:{datetime.now().timestamp()}"
    event.checkin_code = hashlib.md5(sign_data.encode()).hexdigest()[:16]

    db.commit()
    db.refresh(event)

    return EventResponse(
        id=event.id,
        club_id=event.club_id,
        title=event.title,
        description=event.description,
        location=event.location,
        start_time=event.start_time,
        end_time=event.end_time,
        max_participants=event.max_participants,
        checkin_code=event.checkin_code,
        status=event.status,
        created_at=event.created_at
    )


@router.get("/upcoming", response_model=List[EventResponse])
def get_upcoming_events(
        limit: int = Query(20, ge=1, le=50),
        db: Session = Depends(get_db)
):
    now = datetime.now()
    events = db.query(Event).filter(
        Event.start_time > now,
        Event.status == "published"
    ).order_by(Event.start_time).limit(limit).all()

    return [
        EventResponse(
            id=e.id,
            club_id=e.club_id,
            title=e.title,
            description=e.description,
            location=e.location,
            start_time=e.start_time,
            end_time=e.end_time,
            max_participants=e.max_participants,
            checkin_code=e.checkin_code,
            status=e.status,
            created_at=e.created_at
        )
        for e in events
    ]


@router.get("/club/{club_id}", response_model=List[EventResponse])
def get_club_events(
        club_id: str,
        skip: int = Query(0, ge=0),
        limit: int = Query(50, ge=1, le=100),
        db: Session = Depends(get_db)
):
    events = db.query(Event).filter(
        Event.club_id == club_id
    ).order_by(Event.start_time.desc()).offset(skip).limit(limit).all()

    return [
        EventResponse(
            id=e.id,
            club_id=e.club_id,
            title=e.title,
            description=e.description,
            location=e.location,
            start_time=e.start_time,
            end_time=e.end_time,
            max_participants=e.max_participants,
            checkin_code=e.checkin_code,
            status=e.status,
            created_at=e.created_at
        )
        for e in events
    ]