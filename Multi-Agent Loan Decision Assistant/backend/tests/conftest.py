import pytest
from datetime import datetime
from typing import Dict, Any


@pytest.fixture
def valid_application() -> Dict[str, Any]:
    """Valid loan application for testing"""
    return {
        "application_id": "APP001",
        "applicant_id": "APL001",
        "applicant_name": "John Doe",
        "age": 35,
        "annual_income": 75000.0,
        "employment_type": "Employed",
        "years_employed": 5.0,
        "location": "New York, NY",
        "credit_score": 720,
        "existing_liabilities": 10000.0,
        "previous_defaults": 0,
        "active_loans": 1,
        "payment_history": "Good",
        "loan_amount": 20000.0,
        "tenure_months": 36,
        "loan_purpose": "Auto",
        "applicant_email": "john@example.com",
        "applicant_phone": "+1234567890",
    }


@pytest.fixture
def high_risk_application() -> Dict[str, Any]:
    """High-risk loan application for testing"""
    return {
        "application_id": "APP002",
        "applicant_id": "APL002",
        "applicant_name": "Jane Smith",
        "age": 45,
        "annual_income": 35000.0,
        "employment_type": "Self-Employed",
        "years_employed": 2.0,
        "location": "Los Angeles, CA",
        "credit_score": 580,
        "existing_liabilities": 50000.0,
        "previous_defaults": 2,
        "active_loans": 4,
        "payment_history": "Poor",
        "loan_amount": 50000.0,
        "tenure_months": 60,
        "loan_purpose": "Personal",
        "applicant_email": "jane@example.com",
        "applicant_phone": "+1234567891",
    }


@pytest.fixture
def manual_review_application() -> Dict[str, Any]:
    """Borderline application for manual review"""
    return {
        "application_id": "APP003",
        "applicant_id": "APL003",
        "applicant_name": "Bob Johnson",
        "age": 42,
        "annual_income": 65000.0,
        "employment_type": "Employed",
        "years_employed": 3.5,
        "location": "Chicago, IL",
        "credit_score": 650,
        "existing_liabilities": 25000.0,
        "previous_defaults": 1,
        "active_loans": 2,
        "payment_history": "Fair",
        "loan_amount": 30000.0,
        "tenure_months": 48,
        "loan_purpose": "Home",
        "applicant_email": "bob@example.com",
        "applicant_phone": "+1234567892",
    }


@pytest.fixture
def approved_state(valid_application) -> Dict[str, Any]:
    """State for an approved loan"""
    return {
        "application": valid_application,
        "profile_summary": "Excellent profile",
        "income_stability_score": 0.95,
        "employment_risk": "Low",
        "dti_ratio": 0.15,
        "risk_score": 0.1,
        "decision": "APPROVED",
        "confidence": 0.98,
        "explanation": "Strong creditworthiness and income stability",
        "notification_status": "approved_notified",
    }


@pytest.fixture
def rejected_state(high_risk_application) -> Dict[str, Any]:
    """State for a rejected loan"""
    return {
        "application": high_risk_application,
        "profile_summary": "High risk profile",
        "income_stability_score": 0.3,
        "employment_risk": "High",
        "dti_ratio": 0.85,
        "risk_score": 0.92,
        "decision": "REJECTED",
        "confidence": 0.99,
        "explanation": "Insufficient income relative to liabilities and defaults",
        "notification_status": "rejected_notified",
    }


@pytest.fixture
def manual_review_state(manual_review_application) -> Dict[str, Any]:
    """State for a manual review case"""
    return {
        "application": manual_review_application,
        "profile_summary": "Borderline profile",
        "income_stability_score": 0.65,
        "employment_risk": "Medium",
        "dti_ratio": 0.48,
        "risk_score": 0.52,
        "decision": "MANUAL_REVIEW",
        "confidence": 0.55,
        "explanation": "Requires underwriter review due to borderline metrics",
        "notification_status": "manual_review_notified",
    }


@pytest.fixture
def queue_item_data() -> Dict[str, Any]:
    """Sample review queue item"""
    return {
        "queue_id": 1,
        "application_id": "APP001",
        "applicant_id": "APL001",
        "review_status": "pending",
        "assigned_to": None,
        "underwriter_decision": None,
        "underwriter_notes": None,
        "ai_explanation": "Borderline risk metrics",
        "risk_score": 0.52,
        "dti_ratio": 0.48,
        "income_stability_score": 0.65,
        "employment_risk": "Medium",
        "created_at": datetime.utcnow(),
        "assigned_at": None,
        "completed_at": None,
    }


@pytest.fixture
def underwriter_metrics_data() -> Dict[str, Any]:
    """Sample underwriter metrics"""
    return {
        "underwriter_id": "underwriter@bank.com",
        "total_reviews": 50,
        "completed_reviews": 48,
        "approved_count": 30,
        "rejected_count": 18,
        "override_count": 5,
        "avg_decision_time_minutes": 45,
        "accuracy_rate": 0.96,
    }
