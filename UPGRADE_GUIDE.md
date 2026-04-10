# Face Recognition Attendance System - Upgrade Guide

## New Features Added

### 1. Attendance Status Automation
- Automatically assigns status: Present, Late, Half Day, Absent
- Late: Check-in after 10:30 AM
- Half Day: Working hours < 4 hours
- Status updates after check-out

### 2. Monthly Attendance Summary
- Total working days (excludes Sundays)
- Present, Late, Half Day, Absent counts
- Attendance percentage calculation

### 3. Salary Calculation Module
- Formula: (Base Salary / Total Working Days) × Present Days - (Late Days × Late Penalty) + Incentives
- Complete salary breakdown display
- Monthly salary calculation

### 4. Salary Slip PDF Generation
- Professional PDF format using ReportLab
- Includes employee details, attendance summary, salary breakdown
- Download functionality

### 5. Enhanced Employee Dashboard
- Today's Status Card
- Monthly Attendance Summary Card
- Salary Details Section
- Download Salary Slip Button

## Setup Instructions

### Step 1: Install New Dependencies
```bash
cd backend
pip install reportlab==4.0.7
```

Or install all dependencies:
```bash
pip install -r requirements.txt
```

### Step 2: Upgrade Database Schema
Run the upgrade script to add new tables and columns:

```bash
psql -U postgres -d attendance_system -f ../database/upgrade_schema.sql
```

This will:
- Add `status` and `working_hours` columns to attendance table
- Create `employee_salary` table
- Create `salary_slips` table
- Add `employee_id` to users table
- Create necessary indexes

### Step 3: Verify Database Changes
```bash
psql -U postgres -d attendance_system
```

Then run:
```sql
-- Check attendance table
\d attendance

-- Check new tables
\d employee_salary
\d salary_slips

-- Verify data
SELECT * FROM employee_salary;
```

### Step 4: Create Salary Slips Directory
```bash
mkdir salary_slips
```

### Step 5: Restart Backend Server
```bash
cd backend
python app.py
```

### Step 6: Test the System
1. Open browser: http://localhost:5000/employee
2. Login with employee credentials
3. Check Today's Status card
4. View Monthly Summary
5. Navigate to Salary Details
6. Generate and download salary slip

## New API Endpoints

### 1. Get Today's Status
```
GET /employee/today-status/<employee_id>
```
Returns: check-in, check-out, working hours, status

### 2. Get Monthly Summary
```
GET /employee/monthly-summary/<employee_id>?month=<month>&year=<year>
```
Returns: working days, present, late, half days, absent, percentage

### 3. Calculate Salary
```
GET /employee/salary-calculation/<employee_id>?month=<month>&year=<year>
```
Returns: Complete salary breakdown

### 4. Generate Salary Slip
```
POST /employee/generate-salary-slip/<employee_id>
Body: { "month": 12, "year": 2024 }
```
Returns: PDF download URL

### 5. Download Salary Slip
```
GET /employee/download-salary-slip/<filename>
```
Returns: PDF file

## Database Schema

### employee_salary Table
```sql
- id: SERIAL PRIMARY KEY
- user_id: INTEGER (FK to users)
- base_salary: DECIMAL(10,2) - Default: 30000.00
- late_penalty: DECIMAL(10,2) - Default: 200.00
- incentives: DECIMAL(10,2) - Default: 0.00
```

### salary_slips Table
```sql
- id: SERIAL PRIMARY KEY
- user_id: INTEGER (FK to users)
- month: INTEGER
- year: INTEGER
- base_salary, present_days, late_days, half_days, absent_days
- total_working_days, deductions, incentives, net_salary
- generated_at: TIMESTAMP
```

### Updated attendance Table
```sql
- Added: working_hours (INTERVAL)
- Added: status (VARCHAR) - 'present', 'late', 'half_day', 'absent'
```

## Configuration

### Salary Settings
To update employee salary settings:

```sql
-- Update base salary
UPDATE employee_salary 
SET base_salary = 50000.00 
WHERE user_id = 1;

-- Update late penalty
UPDATE employee_salary 
SET late_penalty = 300.00 
WHERE user_id = 1;

-- Add incentives
UPDATE employee_salary 
SET incentives = 5000.00 
WHERE user_id = 1;
```

### Attendance Status Rules
Edit `backend/utils.py` to customize:
- Late threshold (default: 10:30 AM)
- Half day hours (default: < 4 hours)
- Working days calculation (default: excludes Sundays)

## Folder Structure

```
facereconhitionproject/
├── backend/
│   ├── app.py                 # Main Flask app with new APIs
│   ├── config.py              # Database configuration
│   ├── utils.py               # NEW: Attendance & salary calculations
│   ├── pdf_generator.py       # NEW: PDF generation module
│   └── requirements.txt       # Updated with reportlab
├── database/
│   ├── schema.sql             # Original schema
│   ├── attendance_schema.sql  # Attendance table
│   └── upgrade_schema.sql     # NEW: Upgrade script
├── frontend/
│   ├── employee.html          # Updated with new sections
│   ├── employee.js            # Updated with new functions
│   └── employee.css           # Updated with new styles
├── salary_slips/              # NEW: PDF storage directory
└── README.md

```

## Testing Checklist

- [ ] Database upgrade successful
- [ ] Employee can check-in/out
- [ ] Status automatically assigned (present/late/half_day)
- [ ] Today's status displays correctly
- [ ] Monthly summary calculates correctly
- [ ] Salary calculation works
- [ ] PDF generation successful
- [ ] PDF download works
- [ ] All data persists in database

## Troubleshooting

### Issue: reportlab not found
```bash
pip install reportlab==4.0.7
```

### Issue: Database columns missing
```bash
psql -U postgres -d attendance_system -f database/upgrade_schema.sql
```

### Issue: Salary slips directory not found
```bash
mkdir salary_slips
```

### Issue: PDF generation fails
Check:
1. salary_slips directory exists
2. Write permissions on directory
3. reportlab installed correctly

## Security Notes

- Employee can only view their own data
- Salary information is employee-specific
- PDF files stored securely in salary_slips directory
- Database uses parameterized queries to prevent SQL injection

## Future Enhancements

- Email salary slips automatically
- Admin dashboard for salary management
- Bulk salary slip generation
- Leave management integration
- Performance reports
- Export to Excel

## Support

For issues or questions:
1. Check debug.log in backend directory
2. Verify database connections
3. Check browser console for frontend errors
4. Ensure all dependencies installed
