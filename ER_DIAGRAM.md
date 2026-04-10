# Face Recognition Attendance System - ER Diagram

## Database Schema

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           USERS TABLE                                    │
├─────────────────────────────────────────────────────────────────────────┤
│ PK  id              SERIAL                                               │
│     name            VARCHAR(100)      NOT NULL                           │
│     email           VARCHAR(100)      UNIQUE, NOT NULL                   │
│     face_encoding   TEXT              NOT NULL                           │
│     employee_id     VARCHAR(20)       UNIQUE                             │
│     created_at      TIMESTAMP         DEFAULT CURRENT_TIMESTAMP          │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    │ 1
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
                    │ *             │ *             │ *
                    ▼               ▼               ▼
┌──────────────────────────┐ ┌──────────────────────────┐ ┌──────────────────────────┐
│   ATTENDANCE TABLE       │ │  LEAVE_REQUESTS TABLE    │ │ EMPLOYEE_SALARY TABLE    │
├──────────────────────────┤ ├──────────────────────────┤ ├──────────────────────────┤
│ PK  id          SERIAL   │ │ PK  id          SERIAL   │ │ PK  id          SERIAL   │
│ FK  user_id     INTEGER  │ │ FK  user_id     INTEGER  │ │ FK  user_id     INTEGER  │
│     date        DATE     │ │     leave_type  VARCHAR  │ │     base_salary DECIMAL  │
│     check_in    TIMESTAMP│ │     start_date  DATE     │ │     late_penalty DECIMAL │
│     check_out   TIMESTAMP│ │     end_date    DATE     │ │     incentives  DECIMAL  │
│     working_hrs INTERVAL │ │     reason      TEXT     │ │     created_at  TIMESTAMP│
│     status      VARCHAR  │ │     status      VARCHAR  │ │     updated_at  TIMESTAMP│
│     created_at  TIMESTAMP│ │     admin_comment TEXT   │ └──────────────────────────┘
└──────────────────────────┘ │     created_at  TIMESTAMP│
                             │     updated_at  TIMESTAMP│
                             └──────────────────────────┘
                                         │
                                         │ 1
                                         │
                                         │ *
                                         ▼
                             ┌──────────────────────────┐
                             │   SALARY_SLIPS TABLE     │
                             ├──────────────────────────┤
                             │ PK  id          SERIAL   │
                             │ FK  user_id     INTEGER  │
                             │     month       INTEGER  │
                             │     year        INTEGER  │
                             │     base_salary DECIMAL  │
                             │     present_days INTEGER │
                             │     late_days   INTEGER  │
                             │     half_days   INTEGER  │
                             │     absent_days INTEGER  │
                             │     total_working_days   │
                             │     deductions  DECIMAL  │
                             │     incentives  DECIMAL  │
                             │     net_salary  DECIMAL  │
                             │     generated_at TIMESTAMP│
                             └──────────────────────────┘
```

## Relationships

### 1. USERS (1) ──→ (Many) ATTENDANCE
- One user can have multiple attendance records
- Foreign Key: `attendance.user_id` → `users.id`
- Cascade: ON DELETE CASCADE

### 2. USERS (1) ──→ (Many) LEAVE_REQUESTS
- One user can have multiple leave requests
- Foreign Key: `leave_requests.user_id` → `users.id`
- Cascade: ON DELETE CASCADE

### 3. USERS (1) ──→ (One) EMPLOYEE_SALARY
- One user has one salary configuration
- Foreign Key: `employee_salary.user_id` → `users.id` (UNIQUE)
- Cascade: ON DELETE CASCADE

### 4. USERS (1) ──→ (Many) SALARY_SLIPS
- One user can have multiple salary slips (one per month)
- Foreign Key: `salary_slips.user_id` → `users.id`
- Unique Constraint: (user_id, month, year)
- Cascade: ON DELETE CASCADE

## Table Details

### USERS
**Purpose**: Store employee information and face encodings
- `id`: Primary key
- `name`: Employee full name
- `email`: Unique identifier (used for login)
- `face_encoding`: JSON array of facial features (10,000 values)
- `employee_id`: Auto-generated (EMP001, EMP002, etc.)
- `created_at`: Registration timestamp

### ATTENDANCE
**Purpose**: Track daily check-in/check-out
- `id`: Primary key
- `user_id`: Reference to users table
- `date`: Attendance date
- `check_in_time`: Clock-in timestamp
- `check_out_time`: Clock-out timestamp
- `working_hours`: Calculated duration
- `status`: present/late/half_day/absent
- Unique Constraint: (user_id, date)

### LEAVE_REQUESTS
**Purpose**: Manage employee leave applications
- `id`: Primary key
- `user_id`: Reference to users table
- `leave_type`: sick/casual/vacation/emergency
- `start_date`: Leave start date
- `end_date`: Leave end date
- `reason`: Employee's reason
- `status`: pending/approved/rejected
- `admin_comment`: Admin's approval/rejection note
- `created_at`: Request submission time
- `updated_at`: Last modification time

### EMPLOYEE_SALARY
**Purpose**: Store salary configuration per employee
- `id`: Primary key
- `user_id`: Reference to users table (UNIQUE)
- `base_salary`: Monthly base salary (default: ₹30,000)
- `late_penalty`: Penalty per late day (default: ₹200)
- `incentives`: Performance incentives (default: ₹0)
- `created_at`: Record creation time
- `updated_at`: Last modification time

### SALARY_SLIPS
**Purpose**: Store generated salary slip records
- `id`: Primary key
- `user_id`: Reference to users table
- `month`: Salary month (1-12)
- `year`: Salary year
- `base_salary`: Base salary for that month
- `present_days`: Number of present days
- `late_days`: Number of late days
- `half_days`: Number of half days
- `absent_days`: Number of absent days
- `total_working_days`: Total working days in month
- `deductions`: Total deductions
- `incentives`: Total incentives
- `net_salary`: Final calculated salary
- `generated_at`: PDF generation timestamp
- Unique Constraint: (user_id, month, year)

## Indexes

```sql
-- Users table
CREATE INDEX idx_email ON users(email);

-- Attendance table
CREATE INDEX idx_attendance_user_date ON attendance(user_id, date);
CREATE INDEX idx_attendance_status ON attendance(status);

-- Leave requests table
CREATE INDEX idx_leave_status ON leave_requests(status);
CREATE INDEX idx_leave_user ON leave_requests(user_id);

-- Salary slips table
CREATE INDEX idx_salary_slips_user_month ON salary_slips(user_id, month, year);
```

## Data Flow

### 1. Face Recognition Flow
```
User Face → OpenCV Detection → Feature Extraction (10,000 values) 
→ Store in users.face_encoding → Compare on recognition
```

### 2. Attendance Flow
```
Face Scan → Recognize User → Check Today's Record
→ If None: Create check_in → If Exists: Update check_out
→ Calculate working_hours → Determine status
```

### 3. Salary Calculation Flow
```
Get Attendance Records (month) → Count present/late/half/absent
→ Get employee_salary config → Calculate net_salary
→ Generate PDF → Store in salary_slips
```

### 4. Leave Request Flow
```
Employee Submit → Create leave_requests (status=pending)
→ Admin Review → Update status (approved/rejected)
→ Employee View Updated Status
```

## Business Rules

1. **Attendance Status**:
   - Present: Check-in before 10:30 AM, work ≥ 4 hours
   - Late: Check-in after 10:30 AM
   - Half Day: Work < 4 hours
   - Absent: No check-in

2. **Salary Calculation**:
   - Per Day Salary = Base Salary ÷ Working Days
   - Earned = Per Day × (Present + Half Days × 0.5)
   - Net = Earned - Late Deductions + Incentives

3. **Working Days**:
   - Excludes Sundays
   - Typically 26 days per month

4. **Leave Status**:
   - Pending: Awaiting admin action
   - Approved: Admin approved with comment
   - Rejected: Admin rejected with reason
