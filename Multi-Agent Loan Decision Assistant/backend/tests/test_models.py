import pytest
from pydantic import ValidationError
from models import (
    LoanApplicationRequest,
    ReviewQueueItem,
    ReviewAssignmentRequest,
    ReviewCompletionRequest,
    ReviewMetrics,
)
from datetime import datetime


def test_loan_application_valid(valid_application):
    """Test valid loan application passes validation"""
    app = LoanApplicationRequest(**valid_application)
    assert app.application_id == "APP001"
    assert app.annual_income == 75000.0
    assert app.applicant_email == "john@example.com"


def test_loan_application_invalid_employment_type():
    """Test invalid employment type raises validation error"""
    data = {
        "application_id": "APP001",
        "applicant_id": "APL001",
        "applicant_name": "John",
        "age": 35,
        "annual_income": 75000.0,
        "employment_type": "InvalidType",  # Invalid
        "years_employed": 5.0,
        "location": "NYC",
        "credit_score": 720,
        "existing_liabilities": 10000.0,
        "previous_defaults": 0,
        "active_loans": 1,
        "payment_history": "Good",
        "loan_amount": 20000.0,
        "tenure_months": 36,
        "loan_purpose": "Auto",
    }
    with pytest.raises(ValidationError):
        LoanApplicationRequest(**data)


def test_loan_application_invalid_payment_history():
    """Test invalid payment history raises validation error"""
    data = {
        "application_id": "APP001",
        "applicant_id": "APL001",
        "applicant_name": "John",
        "age": 35,
        "annual_income": 75000.0,
        "employment_type": "Employed",
        "years_employed": 5.0,
        "location": "NYC",
        "credit_score": 720,
        "existing_liabilities": 10000.0,
        "previous_defaults": 0,
        "active_loans": 1,
        "payment_history": "Excellent",  # Invalid, must be Good/Fair/Poor
        "loan_amount": 20000.0,
        "tenure_months": 36,
        "loan_purpose": "Auto",
    }
    with pytest.raises(ValidationError):
        LoanApplicationRequest(**data)


def test_loan_application_invalid_credit_score():
    """Test invalid credit score raises validation error"""
    data = {
        "application_id": "APP001",
        "applicant_id": "APL001",
        "applicant_name": "John",
        "age": 35,
        "annual_income": 75000.0,
        "employment_type": "Employed",
        "years_employed": 5.0,
        "location": "NYC",
        "credit_score": 900,  # Invalid, must be 300-850
        "existing_liabilities": 10000.0,
        "previous_defaults": 0,
        "active_loans": 1,
        "payment_history": "Good",
        "loan_amount": 20000.0,
        "tenure_months": 36,
        "loan_purpose": "Auto",
    }
    with pytest.raises(ValidationError):
        LoanApplicationRequest(**data)


def test_review_queue_item(queue_item_data):
    """Test review queue item model"""
    item = ReviewQueueItem(**queue_item_data)
    assert item.queue_id == 1
    assert item.application_id == "APP001"
    assert item.review_status == "pending"


def test_review_assignment_request():
    """Test review assignment request model"""
    data = {
        "queue_id": 1,
        "assigned_to": "underwriter@bank.com",
        "assignment_reason": "High complexity case",
    }
    req = ReviewAssignmentRequest(**data)
    assert req.queue_id == 1
    assert req.assigned_to == "underwriter@bank.com"


def test_review_completion_request():
    """Test review completion request model"""
    data = {
        "queue_id": 1,
        "underwriter_decision": "APPROVED",
        "underwriter_notes": "Strong application",
        "override": False,
    }
    req = ReviewCompletionRequest(**data)
    assert req.queue_id == 1
    assert req.underwriter_decision == "APPROVED"


def test_review_completion_invalid_decision():
    """Test invalid underwriter decision"""
    data = {
        "queue_id": 1,
        "underwriter_decision": "MAYBE",  # Invalid
        "underwriter_notes": "Strong application",
        "override": False,
    }
    with pytest.raises(ValidationError):
        ReviewCompletionRequest(**data)


def test_review_completion_with_override():
    """Test review completion with override"""
    data = {
        "queue_id": 1,
        "underwriter_decision": "APPROVED",
        "underwriter_notes": "Strong application",
        "override": True,
        "override_reason": "Exceptional circumstances",
    }
    req = ReviewCompletionRequest(**data)
    assert req.override is True
    assert req.override_reason == "Exceptional circumstances"


def test_review_metrics(underwriter_metrics_data):
    """Test review metrics model"""
    metrics = ReviewMetrics(**underwriter_metrics_data)
    assert metrics.underwriter_id == "underwriter@bank.com"
    assert metrics.total_reviews == 50
    assert metrics.approved_count == 30
    assert metrics.rejected_count == 18
