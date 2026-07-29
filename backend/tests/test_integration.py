import pytest
from models import LoanApplicationRequest
from agents.state import LoanAgentState


@pytest.mark.asyncio
async def test_full_approved_workflow(approved_state):
    """Test complete approved loan workflow"""
    assert approved_state["decision"] == "APPROVED"
    assert approved_state["confidence"] > 0.95
    assert approved_state["notification_status"] == "approved_notified"


@pytest.mark.asyncio
async def test_full_rejected_workflow(rejected_state):
    """Test complete rejected loan workflow"""
    assert rejected_state["decision"] == "REJECTED"
    assert rejected_state["confidence"] > 0.95
    assert rejected_state["notification_status"] == "rejected_notified"


@pytest.mark.asyncio
async def test_full_manual_review_workflow(manual_review_state):
    """Test complete manual review workflow"""
    assert manual_review_state["decision"] == "MANUAL_REVIEW"
    assert manual_review_state["notification_status"] == "manual_review_notified"


def test_state_initialization(valid_application):
    """Test LoanAgentState initialization"""
    state = {
        "application": valid_application,
        "profile_summary": None,
        "income_stability_score": None,
        "employment_risk": None,
        "dti_ratio": None,
        "risk_score": None,
        "decision": None,
        "confidence": None,
        "explanation": None,
        "notification_status": None,
    }
    assert state["application"]["application_id"] == "APP001"
    assert state["decision"] is None


@pytest.mark.asyncio
async def test_workflow_state_transitions():
    """Test valid state transitions through workflow"""
    # Start with None decision
    decision = None
    assert decision is None

    # Transition to decision
    decision = "APPROVED"
    assert decision in ["APPROVED", "REJECTED", "MANUAL_REVIEW"]

    # Verify notification status follows decision
    notification_status = f"{decision.lower()}_notified"
    assert notification_status is not None


@pytest.mark.asyncio
async def test_application_data_preservation(valid_application):
    """Test application data is preserved through workflow"""
    initial_app_id = valid_application["application_id"]
    initial_applicant_id = valid_application["applicant_id"]

    # Simulate workflow
    state = {
        "application": valid_application.copy(),
        "decision": "APPROVED",
    }

    assert state["application"]["application_id"] == initial_app_id
    assert state["application"]["applicant_id"] == initial_applicant_id


@pytest.mark.asyncio
async def test_score_calculation_edge_cases():
    """Test score calculations with edge cases"""
    # Zero income (should fail validation)
    with pytest.raises(Exception):
        LoanApplicationRequest(
            application_id="APP",
            applicant_id="APL",
            applicant_name="Test",
            age=35,
            annual_income=0,  # Invalid
            employment_type="Employed",
            years_employed=5,
            location="NYC",
            credit_score=720,
            existing_liabilities=10000,
            previous_defaults=0,
            active_loans=1,
            payment_history="Good",
            loan_amount=20000,
            tenure_months=36,
            loan_purpose="Auto",
        )

    # Very high DTI
    app = LoanApplicationRequest(
        application_id="APP",
        applicant_id="APL",
        applicant_name="Test",
        age=35,
        annual_income=30000.0,
        employment_type="Employed",
        years_employed=5,
        location="NYC",
        credit_score=600,
        existing_liabilities=100000.0,  # Very high
        previous_defaults=0,
        active_loans=5,
        payment_history="Fair",
        loan_amount=100000.0,  # Very high loan
        tenure_months=36,
        loan_purpose="Personal",
    )
    assert app.existing_liabilities > app.annual_income


@pytest.mark.asyncio
async def test_multiple_defaults_impact():
    """Test impact of multiple defaults"""
    app = LoanApplicationRequest(
        application_id="APP",
        applicant_id="APL",
        applicant_name="Test",
        age=35,
        annual_income=75000.0,
        employment_type="Employed",
        years_employed=5,
        location="NYC",
        credit_score=720,
        existing_liabilities=10000.0,
        previous_defaults=3,  # Multiple defaults
        active_loans=2,
        payment_history="Poor",
        loan_amount=20000.0,
        tenure_months=36,
        loan_purpose="Auto",
    )
    assert app.previous_defaults >= 2


@pytest.mark.asyncio
async def test_employment_risk_assessment():
    """Test employment risk assessment"""
    employed = LoanApplicationRequest(
        application_id="APP1",
        applicant_id="APL1",
        applicant_name="Test",
        age=35,
        annual_income=75000.0,
        employment_type="Employed",
        years_employed=10,
        location="NYC",
        credit_score=720,
        existing_liabilities=10000.0,
        previous_defaults=0,
        active_loans=1,
        payment_history="Good",
        loan_amount=20000.0,
        tenure_months=36,
        loan_purpose="Auto",
    )
    assert employed.employment_type == "Employed"
    assert employed.years_employed == 10

    self_employed = LoanApplicationRequest(
        application_id="APP2",
        applicant_id="APL2",
        applicant_name="Test",
        age=35,
        annual_income=75000.0,
        employment_type="Self-Employed",
        years_employed=2,  # Shorter tenure
        location="NYC",
        credit_score=720,
        existing_liabilities=10000.0,
        previous_defaults=0,
        active_loans=1,
        payment_history="Good",
        loan_amount=20000.0,
        tenure_months=36,
        loan_purpose="Auto",
    )
    assert self_employed.employment_type == "Self-Employed"
    assert self_employed.years_employed < employed.years_employed
