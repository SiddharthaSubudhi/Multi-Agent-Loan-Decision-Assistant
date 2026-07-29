-- Fix MySQL Schema - Add Missing Columns
USE loan_ai;

-- Check current columns
DESCRIBE loan_decisions;

-- Add missing columns if they don't exist
ALTER TABLE loan_decisions 
ADD COLUMN IF NOT EXISTS dti_ratio FLOAT DEFAULT NULL;

ALTER TABLE loan_decisions 
ADD COLUMN IF NOT EXISTS income_stability_score FLOAT DEFAULT NULL;

ALTER TABLE loan_decisions 
ADD COLUMN IF NOT EXISTS employment_risk VARCHAR(50) DEFAULT NULL;

-- Verify final schema
DESCRIBE loan_decisions;

-- Display all records
SELECT * FROM loan_decisions;
