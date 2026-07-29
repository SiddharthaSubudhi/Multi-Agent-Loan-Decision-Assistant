import logging
from datetime import datetime
from typing import List, Optional
from db.sqlite_client import get_db_client
from models import ReviewQueueItem, ReviewListResponse

logger = logging.getLogger(__name__)


class ReviewService:
    """Manages the manual review workflow for MANUAL_REVIEW decisions"""

    def __init__(self):
        self.db = get_db_client()

    async def enqueue_for_review(
        self,
        application_id: str,
        applicant_id: str,
        ai_explanation: str,
        risk_score: float,
        dti_ratio: float,
        income_stability_score: float,
        employment_risk: str,
    ) -> int:
        """Add application to manual review queue"""
        try:
            query = """
            INSERT INTO review_queue (
                application_id, applicant_id, review_status,
                ai_explanation, risk_score, dti_ratio,
                income_stability_score, employment_risk
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            params = (
                application_id,
                applicant_id,
                "pending",
                ai_explanation,
                risk_score,
                dti_ratio,
                income_stability_score,
                employment_risk,
            )

            queue_id = self.db.execute_insert(query, params)
            logger.info(f"Enqueued application {application_id} for review (queue_id={queue_id})")

            # Log audit entry
            self._log_audit(
                queue_id,
                application_id,
                "enqueued",
                "system",
                None,
                "pending",
                "Application flagged for manual review",
            )

            return queue_id

        except Exception as e:
            logger.error(f"Failed to enqueue application {application_id}: {str(e)}")
            raise

    async def list_pending_reviews(
        self, assigned_to: Optional[str] = None, status: str = "pending"
    ) -> ReviewListResponse:
        """List reviews in queue, optionally filtered by status or assignee"""
        try:
            # Count queries
            count_query = "SELECT COUNT(*) FROM review_queue WHERE review_status = ?"
            total_pending = self.db.execute_fetch_one(count_query, ("pending",))[0]
            total_assigned = self.db.execute_fetch_one(count_query, ("assigned",))[0]
            total_in_progress = self.db.execute_fetch_one(count_query, ("in_progress",))[0]

            # List query
            query = """
            SELECT queue_id, application_id, applicant_id, review_status,
                   assigned_to, underwriter_decision, underwriter_notes,
                   ai_explanation, risk_score, dti_ratio,
                   income_stability_score, employment_risk,
                   created_at, assigned_at, completed_at
            FROM review_queue
            WHERE review_status = ?
            """
            params = [status]

            if assigned_to:
                query += " AND assigned_to = ?"
                params.append(assigned_to)

            query += " ORDER BY created_at ASC LIMIT 100"

            rows = self.db.execute_fetch_all(query, params)
            items = [self._row_to_review_item(row) for row in rows]

            logger.info(f"Listed {len(items)} reviews with status={status}")

            return ReviewListResponse(
                total_pending=total_pending,
                total_assigned=total_assigned,
                total_in_progress=total_in_progress,
                items=items,
            )

        except Exception as e:
            logger.error(f"Failed to list pending reviews: {str(e)}")
            raise

    async def assign_review(
        self, queue_id: int, assigned_to: str, assignment_reason: Optional[str] = None
    ) -> ReviewQueueItem:
        """Assign a review to an underwriter"""
        try:
            # Update review_queue
            query = """
            UPDATE review_queue
            SET review_status = ?, assigned_to = ?, assigned_at = ?
            WHERE queue_id = ?
            """
            now = datetime.utcnow()
            self.db.execute_update(query, ("assigned", assigned_to, now, queue_id))

            # Get application_id for audit
            app_query = "SELECT application_id FROM review_queue WHERE queue_id = ?"
            result = self.db.execute_fetch_one(app_query, (queue_id,))
            application_id = result[0] if result else "unknown"

            # Log audit entry
            self._log_audit(
                queue_id,
                application_id,
                "assigned",
                "system",
                None,
                "pending",
                f"Assigned to {assigned_to}. Reason: {assignment_reason or 'No reason provided'}",
            )

            logger.info(f"Assigned queue_id={queue_id} to underwriter={assigned_to}")

            return await self.get_review_item(queue_id)

        except Exception as e:
            logger.error(f"Failed to assign review {queue_id}: {str(e)}")
            raise

    async def start_review(self, queue_id: int) -> ReviewQueueItem:
        """Mark review as in_progress by underwriter"""
        try:
            query = "UPDATE review_queue SET review_status = ?, started_at = ? WHERE queue_id = ?"
            self.db.execute_update(query, ("in_progress", datetime.utcnow(), queue_id))

            # Get application_id for audit
            app_query = "SELECT application_id FROM review_queue WHERE queue_id = ?"
            result = self.db.execute_fetch_one(app_query, (queue_id,))
            application_id = result[0] if result else "unknown"

            self._log_audit(
                queue_id,
                application_id,
                "review_started",
                "underwriter",
                None,
                "assigned",
                "Underwriter started reviewing application",
            )

            logger.info(f"Started review for queue_id={queue_id}")
            return await self.get_review_item(queue_id)

        except Exception as e:
            logger.error(f"Failed to start review {queue_id}: {str(e)}")
            raise

    async def complete_review(
        self,
        queue_id: int,
        underwriter_decision: str,
        underwriter_notes: str,
        override: bool = False,
        override_reason: Optional[str] = None,
    ) -> ReviewQueueItem:
        """Complete a manual review with underwriter decision"""
        try:
            query = """
            UPDATE review_queue
            SET review_status = ?, underwriter_decision = ?, underwriter_notes = ?,
                completed_at = ?, override_reason = ?
            WHERE queue_id = ?
            """
            override_reason_str = override_reason if override else None
            self.db.execute_update(
                query,
                (
                    "completed",
                    underwriter_decision,
                    underwriter_notes,
                    datetime.utcnow(),
                    override_reason_str,
                    queue_id,
                ),
            )

            # Get application_id for audit
            app_query = "SELECT application_id, assigned_to FROM review_queue WHERE queue_id = ?"
            result = self.db.execute_fetch_one(app_query, (queue_id,))
            application_id = result[0] if result else "unknown"
            underwriter_id = result[1] if result and len(result) > 1 else "unknown"

            # Log audit entry
            audit_notes = f"Review completed with decision: {underwriter_decision}"
            if override:
                audit_notes += f" (OVERRIDE: {override_reason})"
            self._log_audit(
                queue_id,
                application_id,
                "review_completed",
                "underwriter",
                underwriter_id,
                "in_progress",
                audit_notes,
            )

            # Update underwriter metrics
            self._update_metrics(underwriter_id, underwriter_decision, override)

            logger.info(
                f"Completed review for queue_id={queue_id} with decision={underwriter_decision}"
            )

            return await self.get_review_item(queue_id)

        except Exception as e:
            logger.error(f"Failed to complete review {queue_id}: {str(e)}")
            raise

    async def reject_review(self, queue_id: int, reason: str) -> ReviewQueueItem:
        """Reject/send back a review for another underwriter"""
        try:
            query = """
            UPDATE review_queue
            SET review_status = ?, assigned_to = NULL, assigned_at = NULL,
                override_reason = ?
            WHERE queue_id = ?
            """
            self.db.execute_update(query, ("pending", f"Rejected: {reason}", queue_id))

            # Get application_id for audit
            app_query = "SELECT application_id, assigned_to FROM review_queue WHERE queue_id = ?"
            result = self.db.execute_fetch_one(app_query, (queue_id,))
            application_id = result[0] if result else "unknown"
            underwriter_id = result[1] if result and len(result) > 1 else "unknown"

            # Log audit entry
            self._log_audit(
                queue_id,
                application_id,
                "review_rejected",
                "underwriter",
                underwriter_id,
                "in_progress",
                f"Review rejected for reassignment. Reason: {reason}",
            )

            logger.info(f"Rejected review for queue_id={queue_id}")
            return await self.get_review_item(queue_id)

        except Exception as e:
            logger.error(f"Failed to reject review {queue_id}: {str(e)}")
            raise

    async def get_review_item(self, queue_id: int) -> ReviewQueueItem:
        """Get a single review item by queue_id"""
        try:
            query = """
            SELECT queue_id, application_id, applicant_id, review_status,
                   assigned_to, underwriter_decision, underwriter_notes,
                   ai_explanation, risk_score, dti_ratio,
                   income_stability_score, employment_risk,
                   created_at, assigned_at, completed_at
            FROM review_queue
            WHERE queue_id = ?
            """
            row = self.db.execute_fetch_one(query, (queue_id,))

            if not row:
                raise ValueError(f"Review queue item not found: {queue_id}")

            return self._row_to_review_item(row)

        except Exception as e:
            logger.error(f"Failed to get review item {queue_id}: {str(e)}")
            raise

    def _row_to_review_item(self, row: tuple) -> ReviewQueueItem:
        """Convert database row to ReviewQueueItem"""
        return ReviewQueueItem(
            queue_id=row[0],
            application_id=row[1],
            applicant_id=row[2],
            review_status=row[3],
            assigned_to=row[4],
            underwriter_decision=row[5],
            underwriter_notes=row[6],
            ai_explanation=row[7],
            risk_score=row[8],
            dti_ratio=row[9],
            income_stability_score=row[10],
            employment_risk=row[11],
            created_at=row[12],
            assigned_at=row[13],
            completed_at=row[14],
        )

    def _log_audit(
        self,
        queue_id: int,
        application_id: str,
        action: str,
        actor_type: str,
        actor_id: Optional[str],
        old_status: Optional[str],
        notes: str,
    ) -> None:
        """Log audit entry for review action"""
        try:
            query = """
            INSERT INTO review_audit_log (
                queue_id, application_id, action, actor_type, actor_id,
                old_status, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """
            params = (queue_id, application_id, action, actor_type, actor_id, old_status, notes)
            self.db.execute_insert(query, params)
        except Exception as e:
            logger.warning(f"Failed to log audit: {str(e)}")

    def _update_metrics(self, underwriter_id: str, decision: str, override: bool) -> None:
        """Update underwriter performance metrics"""
        try:
            # Check if metrics exist
            check_query = "SELECT metric_id FROM underwriter_metrics WHERE underwriter_id = ?"
            exists = self.db.execute_fetch_one(check_query, (underwriter_id,))

            if exists:
                # Update existing metrics
                query = """
                UPDATE underwriter_metrics
                SET total_reviews = total_reviews + 1,
                    completed_reviews = completed_reviews + 1,
                    approved_count = CASE WHEN ? = 'APPROVED' THEN approved_count + 1 ELSE approved_count END,
                    rejected_count = CASE WHEN ? = 'REJECTED' THEN rejected_count + 1 ELSE rejected_count END,
                    override_count = CASE WHEN ? = 1 THEN override_count + 1 ELSE override_count END,
                    last_reviewed_at = ?
                WHERE underwriter_id = ?
                """
                self.db.execute_update(
                    query, (decision, decision, int(override), datetime.utcnow(), underwriter_id)
                )
            else:
                # Create new metrics
                query = """
                INSERT INTO underwriter_metrics (
                    underwriter_id, total_reviews, completed_reviews,
                    approved_count, rejected_count, override_count,
                    last_reviewed_at
                ) VALUES (?, 1, 1, ?, ?, ?, ?)
                """
                approved = 1 if decision == "APPROVED" else 0
                rejected = 1 if decision == "REJECTED" else 0
                override_count = 1 if override else 0
                self.db.execute_insert(
                    query,
                    (
                        underwriter_id,
                        approved,
                        rejected,
                        override_count,
                        datetime.utcnow(),
                    ),
                )
        except Exception as e:
            logger.warning(f"Failed to update metrics for {underwriter_id}: {str(e)}")
