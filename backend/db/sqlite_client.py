import logging
import sqlite3
from pathlib import Path
from typing import List, Tuple, Optional, Any

logger = logging.getLogger(__name__)

# SQLite database file location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "loan_ai.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


class SQLiteClient:
    """Database client for SQLite operations"""

    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path

    def execute_fetch_all(self, query: str, params: Tuple) -> List[Tuple]:
        """Execute SELECT query and return all results"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(query, params)
            results = cursor.fetchall()
            cursor.close()
            conn.close()
            return results
        except Exception as e:
            logger.error(f"Query failed: {str(e)}")
            raise

    def execute_fetch_one(self, query: str, params: Tuple) -> Optional[Tuple]:
        """Execute SELECT query and return single result"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(query, params)
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            return result
        except Exception as e:
            logger.error(f"Query failed: {str(e)}")
            raise

    def execute_insert(self, query: str, params: Tuple) -> int:
        """Execute INSERT query and return last inserted ID"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            row_id = cursor.lastrowid
            cursor.close()
            conn.close()
            return row_id
        except Exception as e:
            logger.error(f"Insert failed: {str(e)}")
            raise

    def execute_update(self, query: str, params: Tuple) -> int:
        """Execute UPDATE query and return affected rows"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            affected = cursor.rowcount
            cursor.close()
            conn.close()
            return affected
        except Exception as e:
            logger.error(f"Update failed: {str(e)}")
            raise


# Global client instance
_db_client = None


def get_db_client() -> SQLiteClient:
    """Get or create database client"""
    global _db_client
    if _db_client is None:
        _db_client = SQLiteClient()
    return _db_client

def init_database():
    """Initialize database and create tables if they don't exist"""
    try:
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()

        # Create table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS loan_decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id TEXT NOT NULL,
            applicant_id TEXT NOT NULL,
            decision TEXT,
            risk_score REAL,
            dti_ratio REAL,
            income_stability_score REAL,
            confidence REAL,
            explanation TEXT,
            employment_risk TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        cursor.execute(create_table_query)
        conn.commit()
        logger.info(f"SQLite database initialized at {DB_PATH}")

        cursor.close()
        conn.close()

    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise RuntimeError(f"Database initialization failed: {e}")

def save_decision(data: dict) -> int:
    """Save loan decision to SQLite database"""
    try:
        init_database()
        conn = sqlite3.connect(str(DB_PATH))
        cursor = conn.cursor()

        query = """
        INSERT INTO loan_decisions
        (application_id, applicant_id, decision, risk_score, dti_ratio,
         income_stability_score, confidence, explanation, employment_risk)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """

        app = data.get("application", {})
        values = (
            app.get("application_id"),
            app.get("applicant_id"),
            data.get("decision"),
            data.get("risk_score"),
            data.get("dti_ratio"),
            data.get("income_stability_score"),
            data.get("confidence"),
            data.get("explanation"),
            data.get("employment_risk")
        )

        cursor.execute(query, values)
        conn.commit()
        row_id = cursor.lastrowid

        logger.info(f"Decision saved: ID={row_id}, Application={app.get('application_id')}")

        cursor.close()
        conn.close()
        return row_id

    except Exception as e:
        logger.error(f"Failed to save decision: {e}")
        raise RuntimeError(f"Failed to save decision: {e}")


def initialize_review_schema():
    """Initialize review workflow database schema"""
    try:
        client = get_db_client()

        # Create review_queue table
        client.execute_update("""
        CREATE TABLE IF NOT EXISTS review_queue (
            queue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id VARCHAR(255) UNIQUE,
            applicant_id VARCHAR(255),
            review_status VARCHAR(50) DEFAULT 'pending',
            assigned_to VARCHAR(100),
            assigned_at TIMESTAMP,
            started_at TIMESTAMP,
            completed_at TIMESTAMP,
            underwriter_decision VARCHAR(50),
            underwriter_notes TEXT,
            override_reason VARCHAR(255),
            ai_explanation TEXT,
            risk_score REAL,
            dti_ratio REAL,
            income_stability_score REAL,
            employment_risk VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """, ())

        # Create review_audit_log table
        client.execute_update("""
        CREATE TABLE IF NOT EXISTS review_audit_log (
            audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            queue_id INTEGER,
            application_id VARCHAR(255),
            action VARCHAR(100),
            actor_type VARCHAR(50),
            actor_id VARCHAR(100),
            old_status VARCHAR(50),
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(queue_id) REFERENCES review_queue(queue_id)
        )
        """, ())

        # Create underwriter_metrics table
        client.execute_update("""
        CREATE TABLE IF NOT EXISTS underwriter_metrics (
            metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
            underwriter_id VARCHAR(100) UNIQUE,
            total_reviews INTEGER DEFAULT 0,
            completed_reviews INTEGER DEFAULT 0,
            approved_count INTEGER DEFAULT 0,
            rejected_count INTEGER DEFAULT 0,
            override_count INTEGER DEFAULT 0,
            last_reviewed_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """, ())

        # Create indexes
        client.execute_update(
            "CREATE INDEX IF NOT EXISTS idx_review_queue_status ON review_queue(review_status)",
            ()
        )
        client.execute_update(
            "CREATE INDEX IF NOT EXISTS idx_review_queue_assigned ON review_queue(assigned_to)",
            ()
        )

        logger.info("Review workflow schema initialized successfully")

    except Exception as e:
        logger.warning(f"Review schema initialization failed: {str(e)}")
