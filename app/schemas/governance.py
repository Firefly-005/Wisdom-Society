from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class RecruitmentCreate(BaseModel):
    year: int
    semester: str = "autumn"
    quota: int = 50
    start_date: datetime
    end_date: datetime
    requirements: str = ""

class RecruitmentResponse(BaseModel):
    id: str
    club_id: str
    year: int
    semester: str
    quota: int
    current_count: int
    start_date: datetime
    end_date: datetime
    requirements: str
    status: str
    created_at: datetime

class ApplicationCreate(BaseModel):
    club_id: str
    recruitment_id: str
    reason: str

class ApplicationResponse(BaseModel):
    id: str
    user_id: str
    club_id: str
    recruitment_id: Optional[str]
    reason: str
    status: str
    reviewed_by: Optional[str]
    review_comment: Optional[str]
    reviewed_at: Optional[datetime]
    created_at: datetime

class ReviewRequest(BaseModel):
    status: str
    comment: str = ""

class PaymentRequest(BaseModel):
    method: str

class PaymentResponse(BaseModel):
    id: str
    user_id: str
    club_id: str
    amount: int
    type: str
    status: str
    payment_method: Optional[str]
    payment_time: Optional[datetime]
    receipt_no: Optional[str]

class BudgetCreate(BaseModel):
    year: int
    total_budget: int
    details: str = "{}"

class CreditRequest(BaseModel):
    event_id: str
    hours: int = 2

class CreditResponse(BaseModel):
    id: str
    user_id: str
    event_id: str
    credit_hours: int
    credit_type: str
    status: str
    created_at: datetime

class CreditReportResponse(BaseModel):
    user_id: str
    username: str
    full_name: str
    total_hours: int
    required_hours: int
    completed_percent: float
    is_eligible: bool
    records: List[dict]

class ElectionCreate(BaseModel):
    position: str
    candidate_id: str
    candidate_name: str
    election_date: datetime

class ElectionResponse(BaseModel):
    id: str
    club_id: str
    position: str
    candidate_id: str
    candidate_name: str
    votes: int
    election_date: datetime
    status: str

class ClubQualityScore(BaseModel):
    club_id: str
    total_score: float
    grade: str
    dimensions: dict

class SchoolDashboardResponse(BaseModel):
    total_clubs: int
    total_members: int
    total_events: int
    total_checkins: int
    club_ranking: List[dict]
    update_time: str