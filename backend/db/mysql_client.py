import logging
import mysql.connector
from mysql.connector import Error, pooling
from config import Config

logger = logging.getLogger(__name__)

connection_pool = None

def init_database():
    """Initialize database and create tables if they don't exist"""
    conn = None
    try:
        # Try with password first, then without (for socket-based auth)
        try:
            conn = mysql.connector.connect(
                host=Config.DB_HOST,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD
            )
        except:
            # Fallback to no password (socket authentication)
            conn = mysql.connector.connect(
                host=Config.DB_HOST,
                user=Config.DB_USER
            )
        cursor = conn.cursor()

        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME}")
        logger.info(f"Database {Config.DB_NAME} ensured")

        # Switch to database
        cursor.execute(f"USE {Config.DB_NAME}")

        # Create table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS loan_decisions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            application_id VARCHAR(255) NOT NULL,
            applicant_id VARCHAR(255) NOT NULL,
            decision VARCHAR(50),
            risk_score FLOAT,
            dti_ratio FLOAT,
            income_stability_score FLOAT,
            confidence FLOAT,
            explanation LONGTEXT,
            employment_risk VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_application_id (application_id),
            INDEX idx_applicant_id (applicant_id)
        )
        """
        cursor.execute(create_table_query)
        logger.info("Table loan_decisions ensured")

        cursor.close()

    except Error as e:
        logger.error(f"Failed to initialize database: {e}")
        raise RuntimeError(f"Database initialization failed: {e}")
    finally:
        if conn and conn.is_connected():
            conn.close()

def get_pool():
    global connection_pool
    if connection_pool is None:
        try:
            # Initialize database first
            init_database()

            # Try with password first, then without
            try:
                connection_pool = pooling.MySQLConnectionPool(
                    pool_name="loan_ai_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    host=Config.DB_HOST,
                    user=Config.DB_USER,
                    password=Config.DB_PASSWORD,
                    database=Config.DB_NAME
                )
            except:
                # Fallback: no password
                connection_pool = pooling.MySQLConnectionPool(
                    pool_name="loan_ai_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    host=Config.DB_HOST,
                    user=Config.DB_USER,
                    database=Config.DB_NAME
                )
            logger.info("Database connection pool created")
        except Error as e:
            logger.error(f"Failed to create connection pool: {e}")
            raise RuntimeError(f"Database connection pool failed: {e}")
    return connection_pool

def get_connection():
    try:
        pool = get_pool()
        return pool.get_connection()
    except Error as e:
        logger.error(f"Failed to get connection from pool: {e}")
        raise RuntimeError(f"Database connection failed: {e}")

def save_decision(data: dict) -> int:
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
        INSERT INTO loan_decisions
        (application_id, applicant_id, decision, risk_score, dti_ratio,
         income_stability_score, confidence, explanation, employment_risk)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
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
        return row_id

    except Error as e:
        if conn:
            try:
                conn.rollback()
            except:
                pass
        logger.error(f"Failed to save decision: {e}")
        raise RuntimeError(f"Failed to save decision: {e}")
    finally:
        if conn and conn.is_connected():
            conn.close()