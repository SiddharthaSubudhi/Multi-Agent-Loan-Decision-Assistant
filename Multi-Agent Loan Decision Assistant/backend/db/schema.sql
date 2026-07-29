-- Create database
CREATE DATABASE IF NOT EXISTS loan_ai;
USE loan_ai;

-- Drop existing table if needed (for migration)
-- DROP TABLE IF EXISTS loan_decisions;

-- Create loan_decisions table with all required columns
CREATE TABLE IF NOT EXISTS loan_decisions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    application_id VARCHAR(255) NOT NULL,
    applicant_id VARCHAR(255) NOT NULL,
    decision VARCHAR(50) NOT NULL,
    risk_score FLOAT NOT NULL,
    dti_ratio FLOAT,
    income_stability_score FLOAT,
    employment_risk VARCHAR(50),
    confidence FLOAT,
    explanation LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_application_id (application_id),
    INDEX idx_applicant_id (applicant_id),
    INDEX idx_created_at (created_at)
);

-- If updating existing table, uncomment and run these:
-- ALTER TABLE loan_decisions ADD COLUMN dti_ratio FLOAT;
-- ALTER TABLE loan_decisions ADD COLUMN income_stability_score FLOAT;
-- ALTER TABLE loan_decisions ADD COLUMN employment_risk VARCHAR(50);
-- ALTER TABLE loan_decisions MODIFY decision VARCHAR(50) NOT NULL;
-- ALTER TABLE loan_decisions MODIFY risk_score FLOAT NOT NULL;
