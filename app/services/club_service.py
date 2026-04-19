from sqlalchemy.orm import Session
from app.models.club import Club
from app.models.member import Member
from app.schemas.club import ClubCreate, ClubUpdate
from typing import Optional, List


class ClubService:
    @staticmethod
    def create_club(db: Session, club_data: ClubCreate, president_id: str) -> Club:
        db_club = Club(
            name=club_data.name,
            description=club_data.description,
            category=club_data.category,
            president_id=president_id
        )
        db.add(db_club)
        db.flush()

        member = Member(
            user_id=president_id,
            club_id=db_club.id,
            role="president",
            status="approved"
        )
        db.add(member)
        db.commit()
        db.refresh(db_club)
        return db_club

    @staticmethod
    def get_clubs(db: Session, skip: int = 0, limit: int = 100) -> List[Club]:
        return db.query(Club).offset(skip).limit(limit).all()

    @staticmethod
    def get_club(db: Session, club_id: str) -> Optional[Club]:
        return db.query(Club).filter(Club.id == club_id).first()

    @staticmethod
    def update_club(db: Session, club_id: str, club_data: ClubUpdate) -> Optional[Club]:
        club = db.query(Club).filter(Club.id == club_id).first()
        if not club:
            return None

        for field, value in club_data.dict(exclude_unset=True).items():
            setattr(club, field, value)

        db.commit()
        db.refresh(club)
        return club