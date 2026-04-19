from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.core.database import get_db
from app.models.user import User
from app.models.governance import Recruitment, Application, Payment, CreditRecord, Election, Budget
from app.models.club import Club
from app.models.member import Member
from app.models.event import Event
from app.models.checkin import Checkin
from datetime import datetime
import uuid
from pydantic import BaseModel
from typing import Optional, List

router = APIRouter(prefix="/governance", tags=["全链路治理"])


# ========== 请求模型 ==========
class RecruitmentCreate(BaseModel):
    year: int
    semester: str = "autumn"
    quota: int = 50
    start_date: datetime
    end_date: datetime
    requirements: str = ""


class ApplicationCreate(BaseModel):
    club_id: str
    recruitment_id: str
    reason: str


class ReviewRequest(BaseModel):
    status: str
    comment: str = ""


class PaymentRequest(BaseModel):
    method: str


class BudgetCreate(BaseModel):
    year: int
    total_budget: int
    details: str = "{}"


class CreditRequest(BaseModel):
    event_id: str
    hours: int = 2


class ElectionCreate(BaseModel):
    position: str
    candidate_id: str
    candidate_name: str
    election_date: datetime


# ========== 1. 招新管理 ==========
@router.post("/recruitments")
def create_recruitment(
        data: RecruitmentCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    # 检查用户是否是社长
    club = db.query(Club).filter(Club.president_id == current_user.id).first()
    if not club:
        raise HTTPException(status_code=403, detail="只有社长可以发布招新")

    recruitment = Recruitment(
        club_id=club.id,
        year=data.year,
        semester=data.semester,
        quota=data.quota,
        start_date=data.start_date,
        end_date=data.end_date,
        requirements=data.requirements,
        status="open"
    )
    db.add(recruitment)
    db.commit()
    db.refresh(recruitment)
    return recruitment


@router.post("/applications")
def apply_club(
        data: ApplicationCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    existing = db.query(Application).filter(
        Application.user_id == current_user.id,
        Application.club_id == data.club_id,
        Application.status.in_(["pending", "approved", "paid"])
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="您已经提交过申请或已是成员")

    application = Application(
        user_id=current_user.id,
        club_id=data.club_id,
        recruitment_id=data.recruitment_id,
        reason=data.reason,
        status="pending"
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.put("/applications/{app_id}/review")
def review_application(
        app_id: str,
        data: ReviewRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    application = db.query(Application).filter(Application.id == app_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="申请不存在")

    application.status = data.status
    application.reviewed_by = current_user.id
    application.review_comment = data.comment
    application.reviewed_at = datetime.now()
    db.commit()

    # 审核通过后创建待缴费记录
    if data.status == "approved":
        payment = Payment(
            user_id=application.user_id,
            club_id=application.club_id,
            application_id=application.id,
            amount=2000,
            type="membership_fee",
            status="unpaid"
        )
        db.add(payment)
        db.commit()

    return application


# ========== 2. 财务管理 ==========
@router.post("/payments/{payment_id}")
def make_payment(
        payment_id: str,
        data: PaymentRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="缴费记录不存在")
    if payment.status == "paid":
        raise HTTPException(status_code=400, detail="已经缴费过了")

    payment.status = "paid"
    payment.payment_method = data.method
    payment.payment_time = datetime.now()
    payment.receipt_no = f"REC{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"
    db.commit()
    db.refresh(payment)

    # 缴费成功后更新申请状态并添加为成员
    if payment.application_id:
        app = db.query(Application).filter(Application.id == payment.application_id).first()
        if app:
            app.status = "paid"
            db.commit()

    # 添加为社团成员
    member = Member(
        user_id=payment.user_id,
        club_id=payment.club_id,
        role="member",
        status="approved"
    )
    db.add(member)
    db.commit()

    return payment


@router.post("/budgets")
def create_budget(
        data: BudgetCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    club = db.query(Club).filter(Club.president_id == current_user.id).first()
    if not club:
        raise HTTPException(status_code=403, detail="只有社长可以申请预算")

    budget = Budget(
        club_id=club.id,
        year=data.year,
        total_budget=data.total_budget,
        used_budget=0,
        remaining_budget=data.total_budget,
        details=data.details,
        status="pending"
    )
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return budget


@router.get("/clubs/{club_id}/finance")
def get_club_finance(
        club_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    payments = db.query(Payment).filter(
        Payment.club_id == club_id,
        Payment.status == "paid"
    ).all()

    total_income = sum(p.amount for p in payments)
    member_count = db.query(Payment).filter(
        Payment.club_id == club_id,
        Payment.status == "paid"
    ).count()

    return {
        "club_id": club_id,
        "total_income": total_income,
        "member_count": member_count,
        "payment_records": [
            {"user_id": p.user_id, "amount": p.amount, "time": p.payment_time}
            for p in payments
        ]
    }


# ========== 3. 学分管理 ==========
@router.post("/credits")
def grant_credit(
        data: CreditRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    # 检查是否签到过该活动
    checkin = db.query(Checkin).filter(
        Checkin.event_id == data.event_id,
        Checkin.user_id == current_user.id
    ).first()
    if not checkin:
        raise HTTPException(status_code=400, detail="您未参加该活动，无法申请学分")

    existing = db.query(CreditRecord).filter(
        CreditRecord.user_id == current_user.id,
        CreditRecord.event_id == data.event_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="已经申请过学分")

    credit = CreditRecord(
        user_id=current_user.id,
        event_id=data.event_id,
        credit_hours=data.hours,
        status="pending"
    )
    db.add(credit)
    db.commit()
    db.refresh(credit)
    return credit


@router.get("/my-credit")
def get_my_credit(
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    records = db.query(CreditRecord).filter(
        CreditRecord.user_id == current_user.id,
        CreditRecord.status == "approved"
    ).all()

    total_hours = sum(r.credit_hours for r in records)
    required_hours = 40

    return {
        "user_id": current_user.id,
        "username": current_user.username,
        "full_name": current_user.full_name,
        "total_hours": total_hours,
        "required_hours": required_hours,
        "completed_percent": round(total_hours / required_hours * 100, 2) if required_hours > 0 else 0,
        "is_eligible": total_hours >= required_hours,
        "records": [
            {
                "event_id": r.event_id,
                "hours": r.credit_hours,
                "type": r.credit_type,
                "status": r.status,
                "date": r.created_at.isoformat()
            }
            for r in records
        ]
    }


# ========== 4. 换届管理 ==========
@router.post("/elections")
def create_election(
        data: ElectionCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    club = db.query(Club).filter(Club.president_id == current_user.id).first()
    if not club:
        raise HTTPException(status_code=403, detail="只有社长可以发起选举")

    election = Election(
        club_id=club.id,
        position=data.position,
        candidate_id=data.candidate_id,
        candidate_name=data.candidate_name,
        election_date=data.election_date,
        status="pending"
    )
    db.add(election)
    db.commit()
    db.refresh(election)
    return election


@router.post("/elections/{election_id}/vote")
def cast_vote(
        election_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(deps.get_current_active_user)
):
    election = db.query(Election).filter(Election.id == election_id).first()
    if not election:
        raise HTTPException(status_code=404, detail="选举不存在")

    election.votes += 1
    db.commit()
    db.refresh(election)

    return {"message": "投票成功", "candidate": election.candidate_name, "current_votes": election.votes}


# ========== 5. 大数据治理 ==========
@router.get("/club-score/{club_id}")
def get_club_quality_score(
        club_id: str,
        db: Session = Depends(get_db)
):
    events = db.query(Event).filter(Event.club_id == club_id).count()
    checkins = db.query(Checkin).join(Event).filter(Event.club_id == club_id).count()
    members = db.query(Member).filter(Member.club_id == club_id, Member.status == "approved").count()

    activity_score = min(100, events * 10 + checkins // 10)
    size_score = min(100, members * 5)
    total_score = activity_score * 0.6 + size_score * 0.4

    if total_score >= 90:
        grade = "S级（卓越）"
    elif total_score >= 75:
        grade = "A级（优秀）"
    elif total_score >= 60:
        grade = "B级（良好）"
    else:
        grade = "C级（需改进）"

    return {
        "club_id": club_id,
        "total_score": round(total_score, 2),
        "grade": grade,
        "dimensions": {
            "activity": activity_score,
            "size": size_score
        }
    }


@router.get("/school-dashboard")
def get_school_dashboard(
        db: Session = Depends(get_db)
):
    clubs = db.query(Club).all()
    club_scores = []

    for club in clubs:
        events = db.query(Event).filter(Event.club_id == club.id).count()
        members = db.query(Member).filter(Member.club_id == club.id, Member.status == "approved").count()
        score = min(100, events * 10 + members * 2)

        if score >= 80:
            grade = "S级"
        elif score >= 60:
            grade = "A级"
        else:
            grade = "B级"

        club_scores.append({
            "id": club.id,
            "name": club.name,
            "category": club.category,
            "score": score,
            "grade": grade,
            "event_count": events,
            "member_count": members
        })

    club_scores.sort(key=lambda x: x["score"], reverse=True)

    total_members = db.query(Member).filter(Member.status == "approved").count()
    total_events = db.query(Event).count()
    total_checkins = db.query(Checkin).count()

    return {
        "total_clubs": len(clubs),
        "total_members": total_members,
        "total_events": total_events,
        "total_checkins": total_checkins,
        "club_ranking": club_scores[:10],
        "update_time": datetime.now().isoformat()
    }