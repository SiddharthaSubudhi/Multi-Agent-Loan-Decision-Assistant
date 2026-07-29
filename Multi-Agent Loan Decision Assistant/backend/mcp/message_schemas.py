"""
MCP (Message Contracts & Protocols) - Formal message schemas between agents.
All agent handoffs use these schemas for type safety and validation.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


# ============================================================================
# AGENT INPUT/OUTPUT CONTRACTS
# ============================================================================

class ApplicationInput(BaseModel):
    """Input contract for profile analysis agent"""
    application: Dict[str, Any] = Field(..., description="Complete loan application data")

    class Config:
        title = "Application Data Input"


class ProfileOutput(BaseModel):
    """Output contract from profile agent to risk agent"""
    profile_summary: str
    income_stability_score: float = Field(..., ge=0, le=1)
    employment_risk: str = Field(..., description="Low|Medium|High")
    age_adjusted_factor: float
    employment_years_factor: float

    class Config:
        title = "Profile Analysis Output"


class RiskInput(BaseModel):
    """Input contract for risk assessment agent"""
    application: Dict[str, Any]
    income_stability_score: float
    employment_risk: str
    profile_summary: str

    class Config:
        title = "Risk Assessment Input"


class RiskOutput(BaseModel):
    """Output contract from risk agent to decision agent"""
    dti_ratio: float = Field(..., ge=0)
    risk_score: float = Field(..., ge=0, le=1)
    credit_risk_factor: float
    liability_risk_factor: float
    history_risk_factor: float

    class Config:
        title = "Risk Assessment Output"


class DecisionInput(BaseModel):
    """Input contract for decision agent"""
    application: Dict[str, Any]
    profile_summary: str
    income_stability_score: float
    employment_risk: str
    dti_ratio: float
    risk_score: float

    class Config:
        title = "Decision Input"


class DecisionOutput(BaseModel):
    """Output contract from decision agent to notification agent"""
    decision: str = Field(..., description="APPROVED|REJECTED|MANUAL_REVIEW")
    confidence: float = Field(..., ge=0, le=1)
    explanation: str
    risk_score: float
    dti_ratio: float

    class Config:
        title = "Decision Output"


class NotificationInput(BaseModel):
    """Input contract for notification agent"""
    application: Dict[str, Any]
    decision: str
    explanation: str
    confidence: float

    class Config:
        title = "Notification Input"


class NotificationOutput(BaseModel):
    """Output contract from notification agent"""
    notification_status: str = Field(..., description="Status of notification delivery")
    email_sent: bool = False
    sms_sent: bool = False
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        title = "Notification Output"


class ReviewRouterInput(BaseModel):
    """Input contract for review router agent"""
    decision: str
    application: Dict[str, Any]
    explanation: str
    risk_score: float
    dti_ratio: float
    income_stability_score: float
    employment_risk: str

    class Config:
        title = "Review Router Input"


class ReviewRouterOutput(BaseModel):
    """Output contract from review router agent"""
    decision: str
    review_queue_id: Optional[int] = None
    notification_status: str

    class Config:
        title = "Review Router Output"


# ============================================================================
# COMPLETE WORKFLOW STATE CONTRACT
# ============================================================================

class WorkflowState(BaseModel):
    """Complete workflow state at any point"""
    application: Dict[str, Any]
    profile_summary: Optional[str] = None
    income_stability_score: Optional[float] = None
    employment_risk: Optional[str] = None
    dti_ratio: Optional[float] = None
    risk_score: Optional[float] = None
    decision: Optional[str] = None
    confidence: Optional[float] = None
    explanation: Optional[str] = None
    notification_status: Optional[str] = None
    review_queue_id: Optional[int] = None
    email_sent: bool = False
    sms_sent: bool = False

    class Config:
        title = "Complete Workflow State"


# ============================================================================
# MESSAGE VALIDATION HELPERS
# ============================================================================

def validate_profile_output(data: Dict[str, Any]) -> ProfileOutput:
    """Validate profile agent output"""
    return ProfileOutput(**data)


def validate_risk_output(data: Dict[str, Any]) -> RiskOutput:
    """Validate risk agent output"""
    return RiskOutput(**data)


def validate_decision_output(data: Dict[str, Any]) -> DecisionOutput:
    """Validate decision agent output"""
    return DecisionOutput(**data)


def validate_notification_output(data: Dict[str, Any]) -> NotificationOutput:
    """Validate notification agent output"""
    return NotificationOutput(**data)


def validate_workflow_state(data: Dict[str, Any]) -> WorkflowState:
    """Validate complete workflow state"""
    return WorkflowState(**data)
