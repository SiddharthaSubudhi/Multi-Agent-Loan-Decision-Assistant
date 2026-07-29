import logging
import os
from typing import Optional

logger = logging.getLogger(__name__)


class SMSService:
    """SMS notification service using Twilio"""

    def __init__(self, account_sid: Optional[str] = None, auth_token: Optional[str] = None, from_number: Optional[str] = None):
        self.account_sid = account_sid or os.getenv("TWILIO_ACCOUNT_SID", "")
        self.auth_token = auth_token or os.getenv("TWILIO_AUTH_TOKEN", "")
        self.from_number = from_number or os.getenv("TWILIO_FROM_NUMBER", "")
        self.client = None

        if self.account_sid and self.auth_token:
            try:
                from twilio.rest import Client
                self.client = Client(self.account_sid, self.auth_token)
                logger.info("Twilio SMS service initialized")
            except ImportError:
                logger.warning("Twilio library not installed, SMS disabled")

    def send_approval_sms(
        self, phone_number: str, applicant_name: str, application_id: str
    ) -> bool:
        """Send loan approval SMS notification"""
        try:
            if not self.client:
                logger.warning("SMS service not configured, skipping SMS send")
                return False

            message_text = (
                f"Hi {applicant_name}, your loan application (ID: {application_id}) "
                f"has been APPROVED! Log in to your account to accept the loan terms. "
                f"- LoanAI Team"
            )

            # Trim to SMS length limit (160 chars for single SMS, 153 for multi-SMS)
            if len(message_text) > 160:
                message_text = message_text[:157] + "..."

            message = self.client.messages.create(
                body=message_text, from_=self.from_number, to=phone_number
            )

            logger.info(f"Approval SMS sent to {phone_number}: message_id={message.sid}")
            return True

        except Exception as e:
            logger.error(f"Failed to send approval SMS to {phone_number}: {str(e)}")
            return False

    def send_rejection_sms(
        self, phone_number: str, applicant_name: str, application_id: str
    ) -> bool:
        """Send loan rejection SMS notification"""
        try:
            if not self.client:
                logger.warning("SMS service not configured, skipping SMS send")
                return False

            message_text = (
                f"Hi {applicant_name}, we regret to inform you that your loan application "
                f"(ID: {application_id}) has been DECLINED. Log in for details. - LoanAI Team"
            )

            if len(message_text) > 160:
                message_text = message_text[:157] + "..."

            message = self.client.messages.create(
                body=message_text, from_=self.from_number, to=phone_number
            )

            logger.info(f"Rejection SMS sent to {phone_number}: message_id={message.sid}")
            return True

        except Exception as e:
            logger.error(f"Failed to send rejection SMS to {phone_number}: {str(e)}")
            return False

    def send_manual_review_sms(
        self, phone_number: str, applicant_name: str, application_id: str
    ) -> bool:
        """Send manual review SMS notification"""
        try:
            if not self.client:
                logger.warning("SMS service not configured, skipping SMS send")
                return False

            message_text = (
                f"Hi {applicant_name}, your loan application (ID: {application_id}) "
                f"is under manual review. You'll hear from us within 5 business days. - LoanAI"
            )

            if len(message_text) > 160:
                message_text = message_text[:157] + "..."

            message = self.client.messages.create(
                body=message_text, from_=self.from_number, to=phone_number
            )

            logger.info(f"Manual review SMS sent to {phone_number}: message_id={message.sid}")
            return True

        except Exception as e:
            logger.error(
                f"Failed to send manual review SMS to {phone_number}: {str(e)}"
            )
            return False

    def send_status_link_sms(
        self, phone_number: str, application_id: str, status_url: str
    ) -> bool:
        """Send SMS with link to check application status"""
        try:
            if not self.client:
                logger.warning("SMS service not configured, skipping SMS send")
                return False

            message_text = (
                f"Check your loan application status here: {status_url}"
            )

            if len(message_text) > 160:
                message_text = message_text[:157] + "..."

            message = self.client.messages.create(
                body=message_text, from_=self.from_number, to=phone_number
            )

            logger.info(f"Status link SMS sent to {phone_number}: message_id={message.sid}")
            return True

        except Exception as e:
            logger.error(f"Failed to send status link SMS to {phone_number}: {str(e)}")
            return False


# Singleton instance
_sms_service = None


def get_sms_service() -> SMSService:
    """Get or create SMS service instance"""
    global _sms_service
    if _sms_service is None:
        _sms_service = SMSService()
    return _sms_service
