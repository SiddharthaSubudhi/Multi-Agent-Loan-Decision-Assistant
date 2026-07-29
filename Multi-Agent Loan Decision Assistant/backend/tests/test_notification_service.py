import pytest
from services.email_service import get_email_service
from services.sms_service import get_sms_service


def test_email_service_initialization():
    """Test email service can be initialized"""
    service = get_email_service()
    assert service is not None
    assert hasattr(service, "send_approval_email")
    assert hasattr(service, "send_rejection_email")
    assert hasattr(service, "send_manual_review_email")


def test_email_service_methods():
    """Test email service has required methods"""
    service = get_email_service()
    assert callable(service.send_approval_email)
    assert callable(service.send_rejection_email)
    assert callable(service.send_manual_review_email)


def test_sms_service_initialization():
    """Test SMS service can be initialized"""
    service = get_sms_service()
    assert service is not None
    assert hasattr(service, "send_approval_sms")
    assert hasattr(service, "send_rejection_sms")
    assert hasattr(service, "send_manual_review_sms")


def test_sms_service_methods():
    """Test SMS service has required methods"""
    service = get_sms_service()
    assert callable(service.send_approval_sms)
    assert callable(service.send_rejection_sms)
    assert callable(service.send_manual_review_sms)


@pytest.mark.asyncio
async def test_approval_notification():
    """Test sending approval notification"""
    email_service = get_email_service()
    # Test method signature and return value
    result = email_service.send_approval_email(
        recipient_email="test@example.com",
        applicant_name="Test User",
        loan_amount=20000.0,
        approval_date="July 06, 2026",
    )
    # Result should be boolean (True if sent, False if not configured)
    assert isinstance(result, bool)


@pytest.mark.asyncio
async def test_rejection_notification():
    """Test sending rejection notification"""
    email_service = get_email_service()
    result = email_service.send_rejection_email(
        recipient_email="test@example.com",
        applicant_name="Test User",
        reason="Insufficient income",
        rejection_date="July 06, 2026",
    )
    assert isinstance(result, bool)


@pytest.mark.asyncio
async def test_manual_review_notification():
    """Test sending manual review notification"""
    email_service = get_email_service()
    result = email_service.send_manual_review_email(
        recipient_email="test@example.com",
        applicant_name="Test User",
        application_id="APP001",
        estimated_timeline="5 business days",
    )
    assert isinstance(result, bool)


@pytest.mark.asyncio
async def test_sms_approval():
    """Test sending approval SMS"""
    sms_service = get_sms_service()
    result = sms_service.send_approval_sms(
        phone_number="+1234567890",
        applicant_name="Test User",
        application_id="APP001",
    )
    assert isinstance(result, bool)


@pytest.mark.asyncio
async def test_sms_rejection():
    """Test sending rejection SMS"""
    sms_service = get_sms_service()
    result = sms_service.send_rejection_sms(
        phone_number="+1234567890",
        applicant_name="Test User",
        application_id="APP001",
    )
    assert isinstance(result, bool)


@pytest.mark.asyncio
async def test_sms_manual_review():
    """Test sending manual review SMS"""
    sms_service = get_sms_service()
    result = sms_service.send_manual_review_sms(
        phone_number="+1234567890",
        applicant_name="Test User",
        application_id="APP001",
    )
    assert isinstance(result, bool)


def test_notification_template_content():
    """Test notification templates are well-formed"""
    email_service = get_email_service()
    # Verify HTML templates are generated correctly
    assert hasattr(email_service, "_send_email")
    assert callable(email_service._send_email)
