from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.api import deps
from app.core.database import get_db
from app.models.user import User
from app.models.club import Club
from app.models.member import Member
from pydantic import BaseModel
from datetime import datetime

router = APIRouter(prefix="/clubs", tags=["社团管理"])


class ClubCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category: str = "综合"


class ClubUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    logo: Optional[str] = None
    category: Optional[str] = None


class ClubResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    logo: str
    category: str
    president_id: str
    created_at: datetime


@router.post("/", response_model=ClubResponse)
def create_club(
        club_data: ClubCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    club = Club(
        name=club_data.name,
        description=club_data.description,
        category=club_data.category,
        president_id=current_user.id
    )
    db.add(club)
    db.flush()

    member = Member(
        user_id=current_user.id,
        club_id=club.id,
        role="president",
        status="approved"
    )
    db.add(member)
    db.commit()
    db.refresh(club)

    return ClubResponse(
        id=club.id,
        name=club.name,
        description=club.description,
        logo=club.logo,
        category=club.category,
        president_id=club.president_id,
        created_at=club.created_at
    )


@router.get("/", response_model=List[ClubResponse])
def get_clubs(
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=200),
        db: Session = Depends(get_db)
):
    clubs = db.query(Club).offset(skip).limit(limit).all()
    return [
        ClubResponse(
            id=c.id,
            name=c.name,
            description=c.description,
            logo=c.logo,
            category=c.category,
            president_id=c.president_id,
            created_at=c.created_at
        )
        for c in clubs
    ]


@router.get("/{club_id}", response_model=ClubResponse)
def get_club(club_id: str, db: Session = Depends(get_db)):
    club = db.query(Club).filter(Club.id == club_id).first()
    if not club:
        raise HTTPException(status_code=404, detail="社团不存在")
    return ClubResponse(
        id=club.id,
        name=club.name,
        description=club.description,
        logo=club.logo,
        category=club.category,
        president_id=club.president_id,
        created_at=club.created_at
    )


@router.put("/{club_id}", response_model=ClubResponse)
def update_club(
        club_id: str,
        club_data: ClubUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    club = db.query(Club).filter(Club.id == club_id).first()
    if not club:
        raise HTTPException(status_code=404, detail="社团不存在")
    if club.president_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="只有社长可以修改社团信息")

    for field, value in club_data.dict(exclude_unset=True).items():
        setattr(club, field, value)

    db.commit()
    db.refresh(club)

    return ClubResponse(
        id=club.id,
        name=club.name,
        description=club.description,
        logo=club.logo,
        category=club.category,
        president_id=club.president_id,
        created_at=club.created_at
    )