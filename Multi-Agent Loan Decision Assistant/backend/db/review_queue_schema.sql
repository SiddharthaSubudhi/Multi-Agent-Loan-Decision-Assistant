-- Review Queue Schema for Manual Loan Review Workflow
-- Tracks MANUAL_REVIEW decisions requiring underwriter attention

CREATE TABLE IF NOT EXISTS review_queue (
    queue_id INT PRIMARY KEY AUTO_INCREMENT,
    application_id VARCHAR(255) UNIQUE NOT NULL,
    applicant_id VARCHAR(255) NOT NULL,
    review_status ENUM('pending', 'assigned', 'in_progress', 'completed', 'rejected') DEFAULT 'pending',
    assigned_to VARCHAR(100),
    assigned_at TIMESTAMP NULL,
    started_at TIMESTAMP NULL,
    completed_at TIMESTAMP NULL,
    underwriter_decision VARCHAR(50),
    underwriter_notes LONGTEXT,
    override_reason VARCHAR(500),
    original_decision_id INT,
    ai_explanation LONGTEXT,
    risk_score FLOAT,
    dti_ratio FLOAT,
    income_stability_score FLOAT,
    employment_risk VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    -- Indexes for fast queries
    INDEX idx_review_status (review_status),
    INDEX idx_assigned_to (assigned_to),
    INDEX idx_application_id (application_id),
    INDEX idx_applicant_id (applicant_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (application_id) REFERENCES loan_applications(application_id) ON DELETE CASCADE
);

-- Review Activity Audit Log
CREATE TABLE IF NOT EXISTS review_audit_log (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    queue_id INT NOT NULL,
    application_id VARCHAR(255) NOT NULL,
    action VARCHAR(100) NOT NULL,
    actor_id VARCHAR(100),
    actor_type ENUM('system', 'underwriter', 'admin') DEFAULT 'system',
    old_status VARCHAR(50),
    new_status VARCHAR(50),
    notes LONGTEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_queue_id (queue_id),
    INDEX idx_application_id (application_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (queue_id) REFERENCES review_queue(queue_id) ON DELETE CASCADE
);

-- Underwriter Performance Metrics
CREATE TABLE IF NOT EXISTS underwriter_metrics (
    metric_id INT PRIMARY KEY AUTO_INCREMENT,
    underwriter_id VARCHAR(100) NOT NULL UNIQUE,
    total_reviews INT DEFAULT 0,
    completed_reviews INT DEFAULT 0,
    approved_count INT DEFAULT 0,
    rejected_count INT DEFAULT 0,
    avg_decision_time_minutes INT,
    override_count INT DEFAULT 0,
    accuracy_rate FLOAT,
    last_reviewed_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_underwriter_id (underwriter_id)
);

-- Review Assignment History
CREATE TABLE IF NOT EXISTS review_assignments (
    assignment_id INT PRIMARY KEY AUTO_INCREMENT,
    queue_id INT NOT NULL,
    application_id VARCHAR(255) NOT NULL,
    assigned_by VARCHAR(100),
    assigned_to VARCHAR(100) NOT NULL,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reassigned_at TIMESTAMP NULL,
    reassigned_by VARCHAR(100),
    assignment_reason VARCHAR(255),

    INDEX idx_queue_id (queue_id),
    INDEX idx_assigned_to (assigned_to),
    INDEX idx_assigned_at (assigned_at),
    FOREIGN KEY (queue_id) REFERENCES review_queue(queue_id) ON DELETE CASCADE
);

-- Optional: Add notification tracking columns to loan_decisions table
ALTER TABLE loan_decisions ADD COLUMN IF NOT EXISTS notification_sent_at TIMESTAMP NULL;
ALTER TABLE loan_decisions ADD COLUMN IF NOT EXISTS notification_channel VARCHAR(50);
ALTER TABLE loan_decisions ADD COLUMN IF NOT EXISTS review_queue_id INT;
ALTER TABLE loan_decisions ADD COLUMN IF NOT EXISTS review_completed_at TIMESTAMP NULL;

-- Indexes for new columns
CREATE INDEX IF NOT EXISTS idx_notification_sent_at ON loan_decisions(notification_sent_at);
CREATE INDEX IF NOT EXISTS idx_review_queue_id ON loan_decisions(review_queue_id);
