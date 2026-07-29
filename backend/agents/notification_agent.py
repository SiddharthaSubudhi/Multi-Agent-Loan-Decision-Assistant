import logging
from typing import Dict, Any
from datetime import datetime
from db.mysql_client import save_decision
from services.email_service import get_email_service
from services.sms_service import get_sms_service

logger = logging.getLogger(__name__)


def notification_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Routes notifications based on decision type and sends email/SMS.
    - APPROVED: Send approval email/SMS
    - REJECTED: Send rejection email/SMS
    - MANUAL_REVIEW: Send under-review notification
    - Saves decision to database in all cases
    """
    try:
        # Always save decision to MySQL database
        try:
            save_decision(state)
            logger.info(f"Decision saved to MySQL database")
        except Exception as db_error:
            logger.error(f"Failed to save to MySQL: {str(db_error)}")
            # Don't stop the workflow if DB fails, just log it

        decision = state.get("decision")
        application = state.get("application", {})

        applicant_name = application.get("applicant_name", "Applicant")
        applicant_email = application.get("applicant_email")
        applicant_phone = application.get("applicant_phone")
        application_id = application.get("application_id", "Unknown")
        loan_amount = application.get("loan_amount", 0)

        # Initialize services
        email_service = get_email_service()
        sms_service = get_sms_service()

        email_sent = False
        sms_sent = False
        notification_status = "stored"

        if decision == "APPROVED":
            logger.info(f"Sending APPROVED notifications for {application_id}")

            # Send approval email
            if applicant_email:
                approval_date = datetime.utcnow().strftime("%B %d, %Y")
                email_sent = email_service.send_approval_email(
                    recipient_email=applicant_email,
                    applicant_name=applicant_name,
                    loan_amount=loan_amount,
                    approval_date=approval_date,
                )

            # Send approval SMS
            if applicant_phone:
                sms_sent = sms_service.send_approval_sms(
                    phone_number=applicant_phone,
                    applicant_name=applicant_name,
                    application_id=application_id,
                )

            notification_status = "approved_notified" if (email_sent or sms_sent) else "approved_stored"

        elif decision == "REJECTED":
            logger.info(f"Sending REJECTED notifications for {application_id}")

            reason = state.get("explanation", "Does not meet lending criteria")
            rejection_date = datetime.utcnow().strftime("%B %d, %Y")

            # Send rejection email
            if applicant_email:
                email_sent = email_service.send_rejection_email(
                    recipient_email=applicant_email,
                    applicant_name=applicant_name,
                    reason=reason,
                    rejection_date=rejection_date,
                )

            # Send rejection SMS
            if applicant_phone:
                sms_sent = sms_service.send_rejection_sms(
                    phone_number=applicant_phone,
                    applicant_name=applicant_name,
                    application_id=application_id,
                )

            notification_status = "rejected_notified" if (email_sent or sms_sent) else "rejected_stored"

        elif decision == "MANUAL_REVIEW":
            logger.info(f"Sending MANUAL_REVIEW notifications for {application_id}")

            # Send manual review email
            if applicant_email:
                email_sent = email_service.send_manual_review_email(
                    recipient_email=applicant_email,
                    applicant_name=applicant_name,
                    application_id=application_id,
                    estimated_timeline="5 business days",
                )

            # Send manual review SMS
            if applicant_phone:
                sms_sent = sms_service.send_manual_review_sms(
                    phone_number=applicant_phone,
                    applicant_name=applicant_name,
                    application_id=application_id,
                )

            notification_status = "manual_review_notified" if (email_sent or sms_sent) else "manual_review_stored"

        logger.info(
            f"Notification agent completed for {application_id}: "
            f"decision={decision}, email={email_sent}, sms={sms_sent}"
        )

        state["notification_status"] = notification_status
        state["email_sent"] = email_sent
        state["sms_sent"] = sms_sent

        return state

    except Exception as e:
        logger.error(f"Failed in notification agent: {str(e)}", exc_info=True)
        state["notification_status"] = "error"
        state["notification_error"] = str(e)
        return state