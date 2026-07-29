from pydantic import BaseModel, Field, field_validator, EmailStr
from typing import Optional
from datetime import datetime

class LoanApplicationRequest(BaseModel):
    application_id: str = Field(..., min_length=1, description="Unique application identifier")
    applicant_id: str = Field(..., min_length=1, description="Unique applicant identifier")
    applicant_name: str = Field(..., min_length=1, description="Full name of applicant")
    age: int = Field(..., ge=18, le=100, description="Age of applicant")
    annual_income: float = Field(..., gt=0, description="Annual income in USD")
    employment_type: str = Field(..., description="Employment type")
    years_employed: float = Field(..., ge=0, le=70, description="Years of employment")
    location: str = Field(..., min_length=1, description="Geographic location")
    credit_score: int = Field(..., ge=300, le=850, description="Credit score (300-850)")
    existing_liabilities: float = Field(..., ge=0, description="Existing liabilities in USD")
    previous_defaults: int = Field(..., ge=0, description="Number of previous defaults")
    active_loans: int = Field(..., ge=0, description="Number of active loans")
    payment_history: str = Field(..., description="Payment history status")
    loan_amount: float = Field(..., gt=0, description="Loan amount in USD")
    tenure_months: int = Field(..., ge=1, le=360, description="Loan tenure in months")
    loan_purpose: str = Field(..., description="Purpose of the loan")

    # New fields for notification system
    applicant_email: Optional[str] = Field(None, description="Email address for notifications")
    applicant_phone: Optional[str] = Field(None, description="Phone number for SMS notifications")

    @field_validator('employment_type')
    @classmethod
    def validate_employment_type(cls, v):
        allowed = {'Employed', 'Self-Employed', 'Retired'}
        if v not in allowed:
            raise ValueError(f'Employment type must be one of {allowed}')
        return v

    @field_validator('payment_history')
    @classmethod
    def validate_payment_history(cls, v):
        allowed = {'Good', 'Fair', 'Poor'}
        if v not in allowed:
            raise ValueError(f'Payment history must be one of {allowed}')
        return v

    @field_validator('loan_purpose')
    @classmethod
    def validate_loan_purpose(cls, v):
        allowed = {'Home', 'Auto', 'Education', 'Business', 'Personal'}
        if v not in allowed:
            raise ValueError(f'Loan purpose must be one of {allowed}')
        return v


# ============================================================================
# REVIEW WORKFLOW MODELS
# ============================================================================

class ReviewQueueItem(BaseModel):
    """Represents a loan application in the manual review queue"""
    queue_id: int
    application_id: str
    applicant_id: str
    review_status: str = Field(..., description="pending|assigned|in_progress|completed|rejected")
    assigned_to: Optional[str] = None
    underwriter_decision: Optional[str] = None
    underwriter_notes: Optional[str] = None
    ai_explanation: str
    risk_score: float
    dti_ratio: float
    income_stability_score: float
    employment_risk: str
    created_at: datetime
    assigned_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ReviewAssignmentRequest(BaseModel):
    """Request to assign a review to an underwriter"""
    queue_id: int = Field(..., description="ID of queue item to assign")
    assigned_to: str = Field(..., min_length=1, description="Underwriter ID/email")
    assignment_reason: Optional[str] = Field(None, description="Reason for assignment")


class ReviewCompletionRequest(BaseModel):
    """Request to complete a manual review"""
    queue_id: int = Field(..., description="ID of queue item being reviewed")
    underwriter_decision: str = Field(..., description="APPROVED|REJECTED|REVIEW_NEEDED")
    underwriter_notes: str = Field(..., min_length=1, description="Review notes and justification")
    override: bool = Field(False, description="Whether this overrides the AI decision")
    override_reason: Optional[str] = Field(None, description="Reason for override")

    @field_validator('underwriter_decision')
    @classmethod
    def validate_decision(cls, v):
        allowed = {'APPROVED', 'REJECTED', 'REVIEW_NEEDED'}
        if v not in allowed:
            raise ValueError(f'Decision must be one of {allowed}')
        return v


class ReviewListResponse(BaseModel):
    """Response for listing reviews in queue"""
    total_pending: int
    total_assigned: int
    total_in_progress: int
    items: list[ReviewQueueItem]


class ReviewMetrics(BaseModel):
    """Underwriter performance metrics"""
    underwriter_id: str
    total_reviews: int
    completed_reviews: int
    avg_decision_time_minutes: Optional[int]
    accuracy_rate: Optional[float]
    approved_count: int
    rejected_count: int
    override_count: int