# Leave Request System - Setup Guide

## Database Setup

Run this SQL to create the leave_requests table:

```bash
psql -U postgres -d attendance_system -f database/leave_schema.sql
```

Or manually run:
```sql
CREATE TABLE IF NOT EXISTS leave_requests (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    leave_type VARCHAR(50) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    reason TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    admin_comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_leave_status ON leave_requests(status);
CREATE INDEX IF NOT EXISTS idx_leave_user ON leave_requests(user_id);
```

## Features Implemented

### Employee Dashboard
1. **Apply for Leave**
   - Navigate to "Leave Requests" tab
   - Fill in leave type, dates, and reason
   - Submit request
   - View all submitted requests with status

2. **Leave Types**
   - Sick Leave
   - Casual Leave
   - Vacation
   - Emergency

3. **Status Tracking**
   - Pending (Yellow)
   - Approved (Green)
   - Rejected (Red)

### Admin Dashboard
1. **Leave Management**
   - Navigate to "Leave Requests" tab
   - See pending count badge (auto-refreshes every 30 seconds)
   - Filter by: All, Pending, Approved, Rejected

2. **Approve/Reject Leaves**
   - Click "Approve" button - add optional comment
   - Click "Reject" button - must provide reason
   - Employee sees status update immediately

3. **Real-time Notifications**
   - Badge shows pending leave count
   - Auto-refreshes every 30 seconds

## How It Works

### Employee Flow:
1. Employee opens dashboard → "Leave Requests" tab
2. Fills leave form and submits
3. Request goes to database with status "pending"
4. Employee can view all their requests and status

### Admin Flow:
1. Admin sees badge with pending count
2. Opens "Leave Requests" tab
3. Reviews employee details, dates, reason
4. Approves or rejects with comment
5. Status updates in database
6. Employee sees updated status immediately

## API Endpoints

### Employee APIs:
- `POST /leave-request` - Submit leave request
- `GET /leave-requests/<email>` - Get employee's leave requests

### Admin APIs:
- `GET /admin/leave-requests` - Get all leave requests
- `PUT /admin/leave-request/<id>` - Approve/reject leave
- `GET /admin/pending-leaves-count` - Get pending count

## Testing

1. **As Employee:**
   - Login as employee
   - Go to Leave Requests tab
   - Submit a leave request
   - Check status

2. **As Admin:**
   - Login as admin
   - See pending badge
   - Open Leave Requests
   - Approve or reject
   - Add comment

3. **Verify:**
   - Employee refreshes and sees updated status
   - Admin badge count decreases

## Files Modified

### Backend:
- `backend/app.py` - Added 5 new API endpoints

### Frontend:
- `frontend/employee.html` - Added leave request section
- `frontend/employee.js` - Added leave functions
- `frontend/employee.css` - Added leave styles
- `frontend/admin.html` - Added leave management section
- `frontend/admin.js` - Added admin leave functions
- `frontend/admin.css` - Added admin leave styles

### Database:
- `database/leave_schema.sql` - New table schema

## Next Steps (Optional Enhancements)

1. Email notifications to admin on new request
2. Email notifications to employee on approval/rejection
3. Leave balance tracking
4. Calendar view of leaves
5. Export leave reports
6. Multiple approvers workflow
