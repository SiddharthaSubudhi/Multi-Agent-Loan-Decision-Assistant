import logging
from typing import Dict, Any
from services.review_service import ReviewService

logger = logging.getLogger(__name__)


async def review_router_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Routes MANUAL_REVIEW decisions to the review queue instead of immediate return.
    This agent is called after the Decision Agent determines a case needs manual review.

    State in: Contains decision, risk_score, dti_ratio, income_stability_score, etc.
    State out: Updated with review_queue_id and modified notification_status
    """
    try:
        # Only route if decision is MANUAL_REVIEW
        if state.get("decision") != "MANUAL_REVIEW":
            logger.debug(f"Decision is {state.get('decision')}, skipping review routing")
            return state

        application = state.get("application", {})
        application_id = application.get("application_id")
        applicant_id = application.get("applicant_id")

        if not application_id or not applicant_id:
            logger.error("Missing application_id or applicant_id for review routing")
            raise ValueError("Cannot route review without application_id and applicant_id")

        # Create review service and enqueue
        review_service = ReviewService()
        queue_id = await review_service.enqueue_for_review(
            application_id=application_id,
            applicant_id=applicant_id,
            ai_explanation=state.get("explanation", ""),
            risk_score=state.get("risk_score", 0.0),
            dti_ratio=state.get("dti_ratio", 0.0),
            income_stability_score=state.get("income_stability_score", 0.0),
            employment_risk=state.get("employment_risk", "Unknown"),
        )

        # Update state
        state["review_queue_id"] = queue_id
        state["notification_status"] = "queued_for_review"

        logger.info(
            f"Successfully routed MANUAL_REVIEW to queue (queue_id={queue_id}, "
            f"application_id={application_id})"
        )

        return state

    except Exception as e:
        logger.error(f"Failed to route review: {str(e)}", exc_info=True)
        # Don't fail the entire workflow - set error state and let notification agent handle it
        state["notification_status"] = "review_routing_failed"
        state["review_error"] = str(e)
        return state
