# Salary Calculation System

## Overview
The salary system automatically calculates employee salaries based on their monthly attendance records.

## How It Works

### 1. Attendance Tracking
- **Present**: Checked in before 10:30 AM, worked 4+ hours
- **Late**: Checked in after 10:30 AM
- **Half Day**: Worked less than 4 hours
- **Absent**: No check-in for the day

### 2. Salary Calculation Formula

```
Per Day Salary = Base Salary ÷ Total Working Days
Earned Salary = Per Day Salary × (Present Days + Half Days × 0.5)
Late Deduction = Late Days × Late Penalty (₹200)
Net Salary = Earned Salary - Late Deduction + Incentives
```

### 3. Default Values
- **Base Salary**: ₹30,000/month
- **Late Penalty**: ₹200/day
- **Incentives**: ₹0 (can be updated by admin)

### 4. Working Days
- Calculated excluding Sundays
- Typically 26 days per month

## Employee Dashboard Features

### Salary Details Tab
1. Select month and year
2. Click "Load Salary" button
3. View detailed breakdown:
   - Attendance summary
   - Base salary
   - Earned salary
   - Deductions
   - Net salary
4. Download PDF salary slip

### Auto-Load Feature
- Salary details automatically load when you open the Salary tab
- Shows current month by default

## Example Calculation

**Scenario**: January 2025 (26 working days)
- Base Salary: ₹30,000
- Present Days: 20
- Late Days: 3
- Half Days: 2
- Absent Days: 4

**Calculation**:
- Per Day Salary: ₹30,000 ÷ 26 = ₹1,153.85
- Earned Days: 20 + (2 × 0.5) = 21 days
- Earned Salary: ₹1,153.85 × 21 = ₹24,230.85
- Late Deduction: 3 × ₹200 = ₹600
- Net Salary: ₹24,230.85 - ₹600 = ₹23,630.85

## Database Tables

### employee_salary
Stores base salary and penalty/incentive rates per employee

### salary_slips
Stores generated salary slip records with all calculations

### attendance
Tracks daily check-in/out with status

## API Endpoints

- `GET /employee/salary-calculation/<email>?month=X&year=Y` - Get salary breakdown
- `POST /employee/generate-salary-slip/<email>` - Generate PDF slip
- `GET /employee/download-salary-slip/<filename>` - Download PDF

## Admin Features (Future)
- Update base salary per employee
- Adjust late penalty rates
- Add performance incentives
- Bulk salary processing
