from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.api import deps
from app.core.database import get_db
from app.models.user import User
from app.models.event import Event
from app.models.checkin import Checkin
from app.models.member import Member
from datetime import datetime
from pydantic import BaseModel

router = APIRouter(prefix="/checkins", tags=["签到管理"])


class QRCodeCheckinRequest(BaseModel):
    event_id: str
    qr_data: str


class CodeCheckinRequest(BaseModel):
    event_id: str
    checkin_code: str


class CheckinResponse(BaseModel):
    id: str
    event_id: str
    user_id: str
    checkin_time: datetime


@router.get("/event/{event_id}/qrcode")
def get_checkin_qrcode(
        event_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="活动不存在")

    member = db.query(Member).filter(
        Member.club_id == event.club_id,
        Member.user_id == current_user.id,
        Member.status == "approved"
    ).first()

    if not member or member.role not in ["president", "vice_president"]:
        raise HTTPException(status_code=403, detail="只有社长或副社长可以获取签到二维码")

    now = datetime.now()
    if event.status != "published":
        raise HTTPException(status_code=400, detail="活动未发布")
    if now < event.start_time:
        raise HTTPException(status_code=400, detail="活动尚未开始")
    if now > event.end_time:
        raise HTTPException(status_code=400, detail="活动已结束")

    checkin_count = db.query(Checkin).filter(Checkin.event_id == event_id).count()

    return {
        "event_id": event_id,
        "event_title": event.title,
        "checkin_code": event.checkin_code,
        "checkin_count": checkin_count,
        "max_participants": event.max_participants
    }


@router.post("/qrcode")
async def checkin_by_qrcode(
        request: QRCodeCheckinRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    event = db.query(Event).filter(Event.id == request.event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="活动不存在")

    now = datetime.now()
    if event.status != "published":
        raise HTTPException(status_code=400, detail="活动未发布")
    if now < event.start_time:
        raise HTTPException(status_code=400, detail="活动尚未开始")
    if now > event.end_time:
        raise HTTPException(status_code=400, detail="活动已结束")

    existing = db.query(Checkin).filter(
        Checkin.event_id == request.event_id,
        Checkin.user_id == current_user.id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="您已经签到过了")

    if event.max_participants > 0:
        checkin_count = db.query(Checkin).filter(Checkin.event_id == request.event_id).count()
        if checkin_count >= event.max_participants:
            raise HTTPException(status_code=400, detail="签到人数已满")

    member = db.query(Member).filter(
        Member.club_id == event.club_id,
        Member.user_id == current_user.id,
        Member.status == "approved"
    ).first()

    if not member:
        raise HTTPException(status_code=403, detail="您不是该社团成员，无法签到")

    checkin = Checkin(
        event_id=request.event_id,
        user_id=current_user.id,
        checkin_time=datetime.now(),
        qr_code_data=request.qr_data
    )
    db.add(checkin)
    db.commit()
    db.refresh(checkin)

    total_checkins = db.query(Checkin).filter(Checkin.event_id == request.event_id).count()

    # WebSocket 广播
    try:
        from .websocket import manager
        await manager.broadcast_checkin(request.event_id, {
            "type": "new_checkin",
            "user_name": current_user.full_name,
            "checkin_time": datetime.now().isoformat(),
            "total_checkins": total_checkins
        })
    except Exception as e:
        print(f"WebSocket广播失败: {e}")

    return {
        "success": True,
        "message": "签到成功",
        "checkin_id": checkin.id,
        "checkin_time": checkin.checkin_time,
        "total_checkins": total_checkins,
        "event_title": event.title
    }


@router.get("/my-history")
def get_my_checkins(
        skip: int = Query(0, ge=0),
        limit: int = Query(50, ge=1, le=100),
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    checkins = db.query(Checkin, Event).join(
        Event, Checkin.event_id == Event.id
    ).filter(
        Checkin.user_id == current_user.id
    ).order_by(Checkin.checkin_time.desc()).offset(skip).limit(limit).all()

    checkin_list = []
    for checkin, event in checkins:
        checkin_list.append({
            "checkin_id": checkin.id,
            "event_id": event.id,
            "event_title": event.title,
            "club_id": event.club_id,
            "location": event.location,
            "checkin_time": checkin.checkin_time,
            "event_start_time": event.start_time
        })

    total = db.query(Checkin).filter(Checkin.user_id == current_user.id).count()

    return {
        "total": total,
        "checkins": checkin_list
    }