from sqlalchemy import Column, String, Integer, Enum, DateTime, Text
from app.models.base import BaseModel


class Recruitment(BaseModel):
    """招新管理"""
    __tablename__ = "recruitments"

    club_id = Column(String(36), index=True, nullable=False)
    year = Column(Integer, nullable=False)
    semester = Column(Enum("spring", "autumn"), default="autumn")
    quota = Column(Integer, default=50)
    current_count = Column(Integer, default=0)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    requirements = Column(String(500), default="")
    status = Column(Enum("draft", "open", "closed"), default="draft")


class Application(BaseModel):
    """入社申请"""
    __tablename__ = "applications"

    user_id = Column(String(36), index=True, nullable=False)
    club_id = Column(String(36), index=True, nullable=False)
    recruitment_id = Column(String(36), index=True, nullable=True)
    reason = Column(Text)
    status = Column(Enum("pending", "approved", "rejected", "paid"), default="pending")
    reviewed_by = Column(String(36))
    review_comment = Column(Text)
    reviewed_at = Column(DateTime)


class Payment(BaseModel):
    """缴费记录"""
    __tablename__ = "payments"

    user_id = Column(String(36), index=True, nullable=False)
    club_id = Column(String(36), index=True, nullable=False)
    application_id = Column(String(36), index=True, nullable=True)
    amount = Column(Integer, nullable=False)
    type = Column(Enum("membership_fee", "activity_fee", "donation"), default="membership_fee")
    status = Column(Enum("unpaid", "paid", "refunded"), default="unpaid")
    payment_method = Column(Enum("cash", "wechat", "alipay", "bank"), nullable=True)
    payment_time = Column(DateTime, nullable=True)
    receipt_no = Column(String(100), unique=True, nullable=True)


class CreditRecord(BaseModel):
    """学分记录"""
    __tablename__ = "credit_records"

    user_id = Column(String(36), index=True, nullable=False)
    event_id = Column(String(36), index=True, nullable=False)
    credit_type = Column(Enum("second_classroom", "volunteer", "competition"), default="second_classroom")
    credit_hours = Column(Integer, default=2)
    status = Column(Enum("pending", "approved", "rejected"), default="pending")
    approved_by = Column(String(36))
    approved_at = Column(DateTime)
    reject_reason = Column(String(200), default="")


class Election(BaseModel):
    """换届选举"""
    __tablename__ = "elections"

    club_id = Column(String(36), index=True, nullable=False)
    position = Column(Enum("president", "vice_president", "secretary", "treasurer"), nullable=False)
    candidate_id = Column(String(36), nullable=False)
    candidate_name = Column(String(50), nullable=False)
    votes = Column(Integer, default=0)
    election_date = Column(DateTime, nullable=False)
    status = Column(Enum("pending", "ongoing", "completed"), default="pending")
    term_start = Column(DateTime)
    term_end = Column(DateTime)


class Budget(BaseModel):
    """财务预算"""
    __tablename__ = "budgets"

    club_id = Column(String(36), index=True, nullable=False)
    year = Column(Integer, nullable=False)
    total_budget = Column(Integer, default=0)
    used_budget = Column(Integer, default=0)
    remaining_budget = Column(Integer, default=0)
    details = Column(Text, default="")
    approved_by = Column(String(36))
    approved_at = Column(DateTime)
    status = Column(Enum("draft", "pending", "approved", "rejected"), default="draft")
    reject_reason = Column(String(200), default="")