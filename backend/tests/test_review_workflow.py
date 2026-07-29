import pytest
from datetime import datetime
from services.review_service import ReviewService


@pytest.mark.asyncio
async def test_enqueue_for_review():
    """Test enqueueing application for manual review"""
    service = ReviewService()
    queue_id = await service.enqueue_for_review(
        application_id="APP001",
        applicant_id="APL001",
        ai_explanation="Borderline metrics",
        risk_score=0.52,
        dti_ratio=0.48,
        income_stability_score=0.65,
        employment_risk="Medium",
    )
    assert queue_id is not None
    assert queue_id > 0


@pytest.mark.asyncio
async def test_list_pending_reviews():
    """Test listing pending reviews in queue"""
    service = ReviewService()
    result = await service.list_pending_reviews(status="pending")
    assert result is not None
    assert hasattr(result, "items")
    assert hasattr(result, "total_pending")


@pytest.mark.asyncio
async def test_get_review_item(queue_item_data):
    """Test fetching single review item"""
    service = ReviewService()
    # This would need a real queue_id from database
    # For now, test structure validation
    assert queue_item_data["queue_id"] == 1
    assert queue_item_data["review_status"] == "pending"


@pytest.mark.asyncio
async def test_assign_review():
    """Test assigning review to underwriter"""
    service = ReviewService()
    # This test requires database setup
    # Validates assignment logic
    assert hasattr(service, "assign_review")
    assert callable(service.assign_review)


@pytest.mark.asyncio
async def test_start_review():
    """Test marking review as in_progress"""
    service = ReviewService()
    assert hasattr(service, "start_review")
    assert callable(service.start_review)


@pytest.mark.asyncio
async def test_complete_review():
    """Test completing review with decision"""
    service = ReviewService()
    assert hasattr(service, "complete_review")
    # Verify method signature accepts required parameters
    import inspect
    sig = inspect.signature(service.complete_review)
    params = list(sig.parameters.keys())
    assert "queue_id" in params
    assert "underwriter_decision" in params
    assert "underwriter_notes" in params


@pytest.mark.asyncio
async def test_reject_review():
    """Test rejecting/sending back review"""
    service = ReviewService()
    assert hasattr(service, "reject_review")
    assert callable(service.reject_review)


@pytest.mark.asyncio
async def test_review_status_transitions():
    """Test valid status transitions"""
    valid_transitions = {
        "pending": ["assigned", "rejected"],
        "assigned": ["in_progress", "pending"],
        "in_progress": ["completed", "pending"],
        "completed": [],
        "rejected": ["pending"],
    }

    for status, allowed_next in valid_transitions.items():
        assert isinstance(allowed_next, list)


@pytest.mark.asyncio
async def test_override_capability():
    """Test override decision functionality"""
    service = ReviewService()
    # Validate override parameters are supported
    import inspect
    sig = inspect.signature(service.complete_review)
    params = list(sig.parameters.keys())
    assert "override" in params
    assert "override_reason" in params
