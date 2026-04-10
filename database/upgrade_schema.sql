-- Upgrade Schema for Employee Dashboard Features

-- Add new columns to attendance table
ALTER TABLE attendance 
ADD COLUMN IF NOT EXISTS working_hours INTERVAL,
ADD COLUMN IF NOT EXISTS status VARCHAR(20) DEFAULT 'present';

-- Create employee_salary table
CREATE TABLE IF NOT EXISTS employee_salary (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) UNIQUE,
    base_salary DECIMAL(10, 2) NOT NULL DEFAULT 30000.00,
    late_penalty DECIMAL(10, 2) NOT NULL DEFAULT 200.00,
    incentives DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create salary_slips table for PDF records
CREATE TABLE IF NOT EXISTS salary_slips (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    month INTEGER NOT NULL,
    year INTEGER NOT NULL,
    base_salary DECIMAL(10, 2) NOT NULL,
    present_days INTEGER NOT NULL,
    late_days INTEGER NOT NULL,
    half_days INTEGER NOT NULL,
    absent_days INTEGER NOT NULL,
    total_working_days INTEGER NOT NULL,
    deductions DECIMAL(10, 2) NOT NULL,
    incentives DECIMAL(10, 2) NOT NULL,
    net_salary DECIMAL(10, 2) NOT NULL,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, month, year)
);

-- Add employee_id to users table for salary slip
ALTER TABLE users 
ADD COLUMN IF NOT EXISTS employee_id VARCHAR(20) UNIQUE;

-- Update existing users with employee IDs (EMP001, EMP002, etc.)
UPDATE users 
SET employee_id = 'EMP' || LPAD(id::TEXT, 3, '0')
WHERE employee_id IS NULL;

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_attendance_status ON attendance(status);
CREATE INDEX IF NOT EXISTS idx_salary_slips_user_month ON salary_slips(user_id, month, year);

-- Insert default salary data for existing users
INSERT INTO employee_salary (user_id, base_salary, late_penalty, incentives)
SELECT id, 30000.00, 200.00, 0.00 
FROM users 
WHERE id NOT IN (SELECT user_id FROM employee_salary);
