from sqlalchemy.orm import Session
from app.models.checkin import Checkin
from app.models.event import Event
from app.models.member import Member
from datetime import datetime
from fastapi import HTTPException


class CheckinService:
    @staticmethod
    def checkin(db: Session, event_id: str, user_id: str, qr_data: str):
        event = db.query(Event).filter(Event.id == event_id).first()
        if not event:
            raise HTTPException(status_code=404, detail="活动不存在")

        if event.status != "published":
            raise HTTPException(status_code=400, detail="活动未发布")

        now = datetime.now()
        if now < event.start_time:
            raise HTTPException(status_code=400, detail="活动尚未开始")
        if now > event.end_time:
            raise HTTPException(status_code=400, detail="活动已结束")

        existing = db.query(Checkin).filter(
            Checkin.event_id == event_id,
            Checkin.user_id == user_id
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="您已经签到过了")

        checkin = Checkin(
            event_id=event_id,
            user_id=user_id,
            checkin_time=now,
            qr_code_data=qr_data
        )
        db.add(checkin)
        db.commit()
        db.refresh(checkin)
        return checkin

    @staticmethod
    def get_user_checkins(db: Session, user_id: str, skip: int = 0, limit: int = 50):
        checkins = db.query(Checkin).filter(
            Checkin.user_id == user_id
        ).order_by(Checkin.checkin_time.desc()).offset(skip).limit(limit).all()

        total = db.query(Checkin).filter(Checkin.user_id == user_id).count()

        return {"total": total, "checkins": checkins}