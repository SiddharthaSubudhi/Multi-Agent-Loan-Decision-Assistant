import logging
from fastapi import APIRouter, HTTPException, Query
from models import (
    ReviewAssignmentRequest,
    ReviewCompletionRequest,
    ReviewListResponse,
    ReviewQueueItem,
    ReviewMetrics,
)
from services.review_service import ReviewService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/review", tags=["Review Workflow"])

review_service = ReviewService()


@router.get("/queue", response_model=ReviewListResponse)
async def list_pending_reviews(
    status: str = Query("pending", description="Filter by status: pending|assigned|in_progress"),
    assigned_to: str = Query(None, description="Filter by assigned underwriter"),
    limit: int = Query(100, ge=1, le=500),
):
    """
    List reviews in the queue. Supports filtering by status and assignee.

    **Status values:** pending, assigned, in_progress, completed, rejected

    **Example:**
    - `GET /review/queue` - All pending reviews
    - `GET /review/queue?assigned_to=john@bank.com` - My assigned cases
    - `GET /review/queue?status=in_progress` - Cases currently being reviewed
    """
    try:
        result = await review_service.list_pending_reviews(
            assigned_to=assigned_to, status=status
        )
        logger.info(
            f"Listed reviews: status={status}, assigned_to={assigned_to}, "
            f"count={len(result.items)}"
        )
        return result
    except Exception as e:
        logger.error(f"Failed to list reviews: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/queue/{queue_id}", response_model=ReviewQueueItem)
async def get_review_item(queue_id: int):
    """
    Get a single review item by queue ID.

    **Returns:** Full review details including AI analysis and current status
    """
    try:
        item = await review_service.get_review_item(queue_id)
        logger.info(f"Retrieved review queue_id={queue_id}")
        return item
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to get review {queue_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/assign", response_model=ReviewQueueItem)
async def assign_review(request: ReviewAssignmentRequest):
    """
    Assign a pending review to an underwriter.

    **Request:**
    - `queue_id`: ID of review to assign
    - `assigned_to`: Underwriter email/ID
    - `assignment_reason`: Optional reason for assignment

    **State transition:** pending → assigned
    """
    try:
        item = await review_service.assign_review(
            queue_id=request.queue_id,
            assigned_to=request.assigned_to,
            assignment_reason=request.assignment_reason,
        )
        logger.info(
            f"Assigned queue_id={request.queue_id} to {request.assigned_to}"
        )
        return item
    except Exception as e:
        logger.error(f"Failed to assign review: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start/{queue_id}", response_model=ReviewQueueItem)
async def start_review(queue_id: int):
    """
    Mark a review as in_progress (underwriter started reviewing).

    **State transition:** assigned → in_progress

    **Note:** Call this when underwriter begins working on the case
    """
    try:
        item = await review_service.start_review(queue_id=queue_id)
        logger.info(f"Started review queue_id={queue_id}")
        return item
    except Exception as e:
        logger.error(f"Failed to start review: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/complete", response_model=ReviewQueueItem)
async def complete_review(request: ReviewCompletionRequest):
    """
    Submit completed review with underwriter decision.

    **Request:**
    - `queue_id`: ID of review being completed
    - `underwriter_decision`: APPROVED|REJECTED|REVIEW_NEEDED
    - `underwriter_notes`: Justification for decision (required)
    - `override`: Whether this overrides the AI decision
    - `override_reason`: Required if override=true

    **State transition:** in_progress → completed

    **Important:** Underwriter decision is final after submission. Metrics automatically updated.
    """
    try:
        # Validate override_reason if override=true
        if request.override and not request.override_reason:
            raise ValueError("override_reason is required when override=true")

        item = await review_service.complete_review(
            queue_id=request.queue_id,
            underwriter_decision=request.underwriter_decision,
            underwriter_notes=request.underwriter_notes,
            override=request.override,
            override_reason=request.override_reason,
        )
        logger.info(
            f"Completed review queue_id={request.queue_id} "
            f"decision={request.underwriter_decision} override={request.override}"
        )
        return item
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to complete review: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reject/{queue_id}", response_model=ReviewQueueItem)
async def reject_review(queue_id: int, reason: str = Query(..., description="Reason for rejection")):
    """
    Reject/send back a review for reassignment to another underwriter.

    **State transition:** in_progress → pending (unassigned)

    **Use when:** Underwriter feels unqualified, needs expert opinion, or there's a conflict of interest
    """
    try:
        item = await review_service.reject_review(queue_id=queue_id, reason=reason)
        logger.info(f"Rejected review queue_id={queue_id}, reason={reason}")
        return item
    except Exception as e:
        logger.error(f"Failed to reject review: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/{underwriter_id}", response_model=ReviewMetrics)
async def get_underwriter_metrics(underwriter_id: str):
    """
    Get performance metrics for an underwriter.

    **Returns:**
    - `total_reviews`: Total cases reviewed
    - `completed_reviews`: Cases with final decision
    - `approved_count`: Cases approved
    - `rejected_count`: Cases rejected
    - `override_count`: Cases where underwriter overrode AI decision
    - `avg_decision_time_minutes`: Average time to decision
    - `accuracy_rate`: Estimated decision quality (if available)
    """
    try:
        # Get metrics from database
        query = """
        SELECT underwriter_id, total_reviews, completed_reviews,
               approved_count, rejected_count, override_count,
               last_reviewed_at
        FROM underwriter_metrics
        WHERE underwriter_id = ?
        """
        from db.sqlite_client import get_db_client
        db = get_db_client()
        result = db.execute_fetch_one(query, (underwriter_id,))

        if not result:
            # Return zero metrics if underwriter not found
            return ReviewMetrics(
                underwriter_id=underwriter_id,
                total_reviews=0,
                completed_reviews=0,
                approved_count=0,
                rejected_count=0,
                override_count=0,
                avg_decision_time_minutes=None,
                accuracy_rate=None,
            )

        logger.info(f"Retrieved metrics for underwriter={underwriter_id}")
        return ReviewMetrics(
            underwriter_id=underwriter_id,
            total_reviews=result[1],
            completed_reviews=result[2],
            approved_count=result[3],
            rejected_count=result[4],
            override_count=result[5],
            avg_decision_time_minutes=None,
            accuracy_rate=None,
        )

    except Exception as e:
        logger.error(f"Failed to get metrics for {underwriter_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Health check for review service
@router.get("/health")
async def review_health():
    """Check if review service is operational"""
    try:
        from db.sqlite_client import get_db_client
        db = get_db_client()
        db.execute_fetch_one("SELECT 1 FROM review_queue LIMIT 1", ())
        return {"status": "healthy", "service": "review_service"}
    except Exception as e:
        logger.error(f"Review service health check failed: {str(e)}")
        return {"status": "unhealthy", "error": str(e)}, 503
