-- Create the loan_ai database
CREATE DATABASE IF NOT EXISTS loan_ai;
USE loan_ai;

-- Create loan_applications table
CREATE TABLE IF NOT EXISTS loan_applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    application_id VARCHAR(255) NOT NULL UNIQUE,
    applicant_id VARCHAR(255) NOT NULL,
    applicant_name VARCHAR(255) NOT NULL,
    age INT NOT NULL,
    annual_income DECIMAL(15, 2) NOT NULL,
    employment_type VARCHAR(100),
    years_employed DECIMAL(5, 2),
    location VARCHAR(255),
    credit_score INT,
    existing_liabilities DECIMAL(15, 2),
    previous_defaults INT DEFAULT 0,
    active_loans INT DEFAULT 0,
    payment_history VARCHAR(500),
    loan_amount DECIMAL(15, 2) NOT NULL,
    tenure_months INT,
    loan_purpose VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Create loan_decisions table
CREATE TABLE IF NOT EXISTS loan_decisions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    application_id VARCHAR(255) NOT NULL UNIQUE,
    applicant_id VARCHAR(255) NOT NULL,
    decision VARCHAR(50) NOT NULL,
    risk_score DECIMAL(5, 2),
    confidence DECIMAL(5, 2),
    explanation TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (application_id) REFERENCES loan_applications(application_id) ON DELETE CASCADE
);

-- Create indexes for better query performance
CREATE INDEX idx_applicant_id ON loan_applications(applicant_id);
CREATE INDEX idx_application_id ON loan_applications(application_id);
CREATE INDEX idx_decision_application ON loan_decisions(application_id);
