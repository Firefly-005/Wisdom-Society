from sqlalchemy.orm import Session
from app.models.governance import Recruitment, Application, Payment, CreditRecord, Election, Budget
from app.models.club import Club
from app.models.member import Member
from app.models.event import Event
from app.models.checkin import Checkin
from datetime import datetime
import uuid


class GovernanceService:
    @staticmethod
    def create_recruitment(db: Session, data: dict, club_id: str):
        r = Recruitment(
            club_id=club_id,
            year=data["year"],
            semester=data["semester"],
            quota=data["quota"],
            start_date=data["start_date"],
            end_date=data["end_date"],
            requirements=data.get("requirements", ""),
            status="open"
        )
        db.add(r)
        db.commit()
        db.refresh(r)
        return r

    @staticmethod
    def apply_club(db: Session, user_id: str, club_id: str, recruitment_id: str, reason: str):
        existing = db.query(Application).filter(
            Application.user_id == user_id,
            Application.club_id == club_id,
            Application.status.in_(["pending", "approved", "paid"])
        ).first()
        if existing:
            raise ValueError("您已经提交过申请")

        app = Application(
            user_id=user_id,
            club_id=club_id,
            recruitment_id=recruitment_id,
            reason=reason,
            status="pending"
        )
        db.add(app)
        db.commit()
        db.refresh(app)
        return app

    @staticmethod
    def review_application(db: Session, app_id: str, reviewer_id: str, status: str, comment: str):
        app = db.query(Application).filter(Application.id == app_id).first()
        if not app:
            raise ValueError("申请不存在")

        app.status = status
        app.reviewed_by = reviewer_id
        app.review_comment = comment
        app.reviewed_at = datetime.now()
        db.commit()

        if status == "approved":
            payment = Payment(
                user_id=app.user_id,
                club_id=app.club_id,
                application_id=app.id,
                amount=2000,
                type="membership_fee",
                status="unpaid"
            )
            db.add(payment)
            db.commit()

        return app

    @staticmethod
    def make_payment(db: Session, payment_id: str, method: str):
        payment = db.query(Payment).filter(Payment.id == payment_id).first()
        if not payment or payment.status == "paid":
            raise ValueError("缴费记录不存在或已缴费")

        payment.status = "paid"
        payment.payment_method = method
        payment.payment_time = datetime.now()
        payment.receipt_no = f"REC{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
        db.commit()

        if payment.application_id:
            app = db.query(Application).filter(Application.id == payment.application_id).first()
            if app:
                app.status = "paid"
                db.commit()

        member = Member(
            user_id=payment.user_id,
            club_id=payment.club_id,
            role="member",
            status="approved"
        )
        db.add(member)
        db.commit()

        return payment

    @staticmethod
    def grant_credit(db: Session, user_id: str, event_id: str, hours: int):
        credit = CreditRecord(
            user_id=user_id,
            event_id=event_id,
            credit_hours=hours,
            status="pending"
        )
        db.add(credit)
        db.commit()
        db.refresh(credit)
        return credit

    @staticmethod
    def get_school_dashboard(db: Session):
        clubs = db.query(Club).all()
        club_scores = []

        for club in clubs:
            events = db.query(Event).filter(Event.club_id == club.id).count()
            members = db.query(Member).filter(Member.club_id == club.id, Member.status == "approved").count()
            score = min(100, events * 10 + members * 2)
            club_scores.append({"id": club.id, "name": club.name, "score": score})

        club_scores.sort(key=lambda x: x["score"], reverse=True)

        return {
            "total_clubs": len(clubs),
            "club_ranking": club_scores[:10]
        }