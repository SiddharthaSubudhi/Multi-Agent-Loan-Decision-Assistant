from typing import TypedDict, Optional, Dict, Any

class LoanAgentState(TypedDict, total=False):
    application: Dict[str, Any]
    profile_summary: Optional[str]
    income_stability_score: Optional[float]
    employment_risk: Optional[str]
    dti_ratio: Optional[float]
    risk_score: Optional[float]
    decision: Optional[str]
    confidence: Optional[float]
    explanation: Optional[str]
    notification_status: Optional[str]