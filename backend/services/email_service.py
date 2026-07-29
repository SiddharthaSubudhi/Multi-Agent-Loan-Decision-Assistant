import logging
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

logger = logging.getLogger(__name__)


class EmailService:
    """Email notification service using SMTP"""

    def __init__(
        self,
        smtp_server: Optional[str] = None,
        smtp_port: int = 587,
        sender_email: Optional[str] = None,
        sender_password: Optional[str] = None,
    ):
        self.smtp_server = smtp_server or os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = smtp_port
        self.sender_email = sender_email or os.getenv("SENDER_EMAIL", "noreply@loanai.com")
        self.sender_password = sender_password or os.getenv("SENDER_PASSWORD", "")

    def send_approval_email(
        self,
        recipient_email: str,
        applicant_name: str,
        loan_amount: float,
        approval_date: str,
    ) -> bool:
        """Send loan approval notification email"""
        try:
            subject = "Loan Application Approved - Action Required"
            body = f"""
            <html>
              <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 5px;">
                  <h2 style="color: #27ae60;">Good News, {applicant_name}!</h2>

                  <p>Your loan application has been <strong>APPROVED</strong>.</p>

                  <div style="background-color: #f0f8f4; padding: 15px; border-left: 4px solid #27ae60; margin: 20px 0;">
                    <p><strong>Loan Amount:</strong> ${loan_amount:,.2f}</p>
                    <p><strong>Decision Date:</strong> {approval_date}</p>
                    <p><strong>Next Steps:</strong> Log in to your account to review and accept the loan terms.</p>
                  </div>

                  <p>Please log in to your account within 5 business days to accept and finalize your loan.</p>

                  <p style="color: #7f8c8d; font-size: 12px; margin-top: 30px;">
                    If you have questions, please contact our support team at support@loanai.com
                  </p>
                </div>
              </body>
            </html>
            """
            return self._send_email(recipient_email, subject, body)

        except Exception as e:
            logger.error(f"Failed to send approval email to {recipient_email}: {str(e)}")
            return False

    def send_rejection_email(
        self,
        recipient_email: str,
        applicant_name: str,
        reason: str,
        rejection_date: str,
    ) -> bool:
        """Send loan rejection notification email"""
        try:
            subject = "Loan Application Decision"
            body = f"""
            <html>
              <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 5px;">
                  <h2 style="color: #e74c3c;">Your Loan Application</h2>

                  <p>Dear {applicant_name},</p>

                  <p>Thank you for applying for a loan with us. After careful review, we regret to inform you that your application has been <strong>DECLINED</strong> at this time.</p>

                  <div style="background-color: #fef5f5; padding: 15px; border-left: 4px solid #e74c3c; margin: 20px 0;">
                    <p><strong>Decision Date:</strong> {rejection_date}</p>
                    <p><strong>Reason:</strong> {reason}</p>
                  </div>

                  <p>You may reapply after addressing the concerns listed above. Our team is happy to discuss ways to strengthen your application.</p>

                  <p style="color: #7f8c8d; font-size: 12px; margin-top: 30px;">
                    If you have questions, please contact our support team at support@loanai.com
                  </p>
                </div>
              </body>
            </html>
            """
            return self._send_email(recipient_email, subject, body)

        except Exception as e:
            logger.error(f"Failed to send rejection email to {recipient_email}: {str(e)}")
            return False

    def send_manual_review_email(
        self,
        recipient_email: str,
        applicant_name: str,
        application_id: str,
        estimated_timeline: str = "5 business days",
    ) -> bool:
        """Send manual review notification email"""
        try:
            subject = "Your Loan Application - Under Review"
            body = f"""
            <html>
              <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 5px;">
                  <h2 style="color: #f39c12;">Your Application is Under Review</h2>

                  <p>Dear {applicant_name},</p>

                  <p>Thank you for submitting your loan application. Your application requires additional review by our lending specialists.</p>

                  <div style="background-color: #fef9e7; padding: 15px; border-left: 4px solid #f39c12; margin: 20px 0;">
                    <p><strong>Application ID:</strong> {application_id}</p>
                    <p><strong>Estimated Timeline:</strong> {estimated_timeline}</p>
                    <p><strong>Status:</strong> Under Manual Review</p>
                  </div>

                  <p>We'll notify you as soon as a decision has been made. In the meantime, you can track your application status at any time by logging into your account.</p>

                  <p style="color: #7f8c8d; font-size: 12px; margin-top: 30px;">
                    If you have questions, please contact our support team at support@loanai.com
                  </p>
                </div>
              </body>
            </html>
            """
            return self._send_email(recipient_email, subject, body)

        except Exception as e:
            logger.error(
                f"Failed to send manual review email to {recipient_email}: {str(e)}"
            )
            return False

    def _send_email(self, recipient_email: str, subject: str, html_body: str) -> bool:
        """Internal method to send email via SMTP"""
        try:
            if not self.sender_password:
                logger.warning("SMTP credentials not configured, skipping email send")
                return False

            # Create message
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.sender_email
            msg["To"] = recipient_email

            # Attach HTML body
            html_part = MIMEText(html_body, "html")
            msg.attach(html_part)

            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()

            logger.info(f"Email sent successfully to {recipient_email}: {subject}")
            return True

        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"SMTP authentication failed: {str(e)}")
            return False
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error sending email to {recipient_email}: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error sending email to {recipient_email}: {str(e)}")
            return False


# Singleton instance
_email_service = None


def get_email_service() -> EmailService:
    """Get or create email service instance"""
    global _email_service
    if _email_service is None:
        _email_service = EmailService()
    return _email_service
