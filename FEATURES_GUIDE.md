# Employee Dashboard Features Guide

## 🎯 Feature Overview

This document provides detailed usage instructions for all new features in the Employee Dashboard.

---

## 1️⃣ Attendance Status Automation

### How It Works

The system automatically assigns attendance status based on check-in time and working hours:

| Status | Condition | Color |
|--------|-----------|-------|
| **PRESENT** | Check-in before 10:30 AM, work ≥ 4 hours | 🟢 Green |
| **LATE** | Check-in after 10:30 AM | 🟠 Orange |
| **HALF_DAY** | Working hours < 4 hours | 🔵 Blue |
| **ABSENT** | No attendance record | 🔴 Red |

### Example Scenarios

**Scenario 1: On-Time Employee**
```
Check-in:  09:15 AM
Check-out: 06:00 PM
Working Hours: 8.75 hours
Status: PRESENT ✅
```

**Scenario 2: Late Arrival**
```
Check-in:  10:45 AM
Check-out: 06:30 PM
Working Hours: 7.75 hours
Status: LATE ⚠️
```

**Scenario 3: Half Day**
```
Check-in:  09:00 AM
Check-out: 12:30 PM
Working Hours: 3.5 hours
Status: HALF_DAY 📅
```

**Scenario 4: Absent**
```
No check-in record
Status: ABSENT ❌
```

### Status Update Flow

```
1. Employee checks in
   ↓
2. Initial status assigned (PRESENT or LATE)
   ↓
3. Employee checks out
   ↓
4. Working hours calculated
   ↓
5. Final status determined (may change to HALF_DAY)
   ↓
6. Status saved to database
```

---

## 2️⃣ Today's Status Card

### Location
Dashboard → Top Section

### Information Displayed

```
┌─────────────────────────────────────┐
│      TODAY'S STATUS                 │
├─────────────────────────────────────┤
│ Check-In:        09:15 AM           │
│ Check-Out:       06:00 PM           │
│ Working Hours:   8.75 hrs           │
│ Status:          PRESENT ✅         │
└─────────────────────────────────────┘
```

### Real-Time Updates
- Updates automatically after check-in
- Updates after check-out
- Refreshes when switching to dashboard

### Usage
1. Login to employee dashboard
2. View today's status at the top
3. Use face scan to check-in/out
4. Status updates automatically

---

## 3️⃣ Monthly Attendance Summary

### Location
Dashboard → Middle Section

### Metrics Displayed

```
┌──────────────────────────────────────────────┐
│    MONTHLY ATTENDANCE SUMMARY                │
├──────────────────────────────────────────────┤
│ Total Working Days:    26                    │
│ Present Days:          22  🟢                │
│ Late Days:             3   🟠                │
│ Half Days:             1   🔵                │
│ Absent Days:           3   🔴                │
│ Attendance %:          88.46% 📊             │
└──────────────────────────────────────────────┘
```

### Calculation Logic

**Total Working Days:**
- All days in month EXCEPT Sundays
- Example: December 2024 = 31 days - 5 Sundays = 26 working days

**Present Days:**
- Includes PRESENT + LATE status
- Late is still considered present (with penalty)

**Attendance Percentage:**
```
Formula: (Present Days + Half Days) / Total Working Days × 100

Example:
(22 + 1) / 26 × 100 = 88.46%
```

### Usage
1. View current month summary on dashboard
2. Updates automatically with each attendance
3. Resets at start of new month

---

## 4️⃣ Salary Calculation Module

### Location
Sidebar → Salary Details

### Step-by-Step Usage

**Step 1: Select Month & Year**
```
Month: [December ▼]
Year:  [2024 ▼]
[Load Salary]
```

**Step 2: View Breakdown**

#### Attendance Summary
```
┌─────────────────────────────────────┐
│ Total Working Days:    26           │
│ Present Days:          22           │
│ Late Days:             3            │
│ Half Days:             1            │
│ Absent Days:           3            │
│ Attendance %:          88.46%       │
└─────────────────────────────────────┘
```

#### Salary Calculation
```
┌─────────────────────────────────────┐
│ Base Salary:           ₹ 30,000.00  │
│ Per Day Salary:        ₹ 1,153.85   │
│ Earned Salary:         ₹ 26,769.23  │
│ Late Penalty:        - ₹ 600.00     │
│ Total Deductions:    - ₹ 600.00     │
│ Incentives:          + ₹ 0.00       │
├─────────────────────────────────────┤
│ NET SALARY:            ₹ 26,169.23  │
└─────────────────────────────────────┘
```

### Calculation Breakdown

**1. Per Day Salary**
```
Base Salary ÷ Total Working Days
₹30,000 ÷ 26 = ₹1,153.85
```

**2. Earned Salary**
```
Per Day Salary × (Present Days + Half Days × 0.5)
₹1,153.85 × (22 + 1 × 0.5) = ₹26,769.23
```

**3. Late Deduction**
```
Late Days × Late Penalty
3 × ₹200 = ₹600
```

**4. Net Salary**
```
Earned Salary - Deductions + Incentives
₹26,769.23 - ₹600 + ₹0 = ₹26,169.23
```

### Configurable Parameters

| Parameter | Default | How to Change |
|-----------|---------|---------------|
| Base Salary | ₹30,000 | Update `employee_salary` table |
| Late Penalty | ₹200 | Update `employee_salary` table |
| Incentives | ₹0 | Update `employee_salary` table |

**SQL Example:**
```sql
UPDATE employee_salary 
SET base_salary = 50000.00,
    late_penalty = 300.00,
    incentives = 5000.00
WHERE user_id = 1;
```

---

## 5️⃣ Salary Slip PDF Generation

### Location
Salary Details → Download Button

### PDF Contents

```
╔═══════════════════════════════════════╗
║         SALARY SLIP                   ║
╠═══════════════════════════════════════╣
║ Period: December 2024                 ║
║                                       ║
║ EMPLOYEE DETAILS                      ║
║ ─────────────────────────────────────║
║ Name:        John Doe                 ║
║ Employee ID: EMP001                   ║
║ Email:       john@company.com         ║
║ Generated:   15-12-2024 14:30         ║
║                                       ║
║ ATTENDANCE SUMMARY                    ║
║ ─────────────────────────────────────║
║ Total Working Days    26              ║
║ Present Days          22              ║
║ Late Days             3               ║
║ Half Days             1               ║
║ Absent Days           3               ║
║ Attendance %          88.46%          ║
║                                       ║
║ SALARY BREAKDOWN                      ║
║ ─────────────────────────────────────║
║ Base Salary          ₹ 30,000.00     ║
║ Per Day Salary       ₹ 1,153.85      ║
║ Earned Salary        ₹ 26,769.23     ║
║ Late Penalty         - ₹ 600.00      ║
║ Total Deductions     - ₹ 600.00      ║
║ Incentives           + ₹ 0.00        ║
║                                       ║
║ ╔═══════════════════════════════════╗║
║ ║ NET SALARY    ₹ 26,169.23         ║║
║ ╚═══════════════════════════════════╝║
║                                       ║
║ This is a computer-generated document ║
╚═══════════════════════════════════════╝
```

### Usage Steps

1. **Navigate to Salary Details**
   - Click "Salary Details" in sidebar

2. **Select Month & Year**
   - Choose desired month
   - Choose year
   - Click "Load Salary"

3. **Review Breakdown**
   - Verify attendance summary
   - Check salary calculation

4. **Generate PDF**
   - Click "Download Salary Slip (PDF)"
   - Wait for generation (2-3 seconds)
   - PDF downloads automatically

5. **File Location**
   - Saved in: `salary_slips/`
   - Filename: `salary_slip_EMP001_2024_12.pdf`

### PDF Features

✅ Professional formatting
✅ Color-coded sections
✅ Company branding ready
✅ Print-friendly
✅ Digital signature ready
✅ Secure storage

---

## 🎮 Complete User Journey

### Morning Check-In

```
1. Employee arrives at office (9:00 AM)
   ↓
2. Opens employee dashboard
   ↓
3. Clicks "Start Face Scan"
   ↓
4. Camera opens, face detected
   ↓
5. System recognizes employee
   ↓
6. Check-in recorded
   ↓
7. Status: PRESENT ✅
   ↓
8. Today's Status Card updates
```

### Evening Check-Out

```
1. Employee ready to leave (6:00 PM)
   ↓
2. Clicks "Start Face Scan" again
   ↓
3. Face recognized
   ↓
4. Check-out recorded
   ↓
5. Working hours calculated: 9 hours
   ↓
6. Final status confirmed: PRESENT ✅
   ↓
7. Monthly summary updates
```

### Month-End Salary

```
1. Navigate to "Salary Details"
   ↓
2. Select current month & year
   ↓
3. Click "Load Salary"
   ↓
4. Review attendance: 22/26 days
   ↓
5. Check salary: ₹26,169.23
   ↓
6. Click "Download Salary Slip"
   ↓
7. PDF generated & downloaded
   ↓
8. Submit to HR/Finance
```

---

## 📱 Dashboard Navigation

```
┌─────────────────────────────────────────────┐
│  SIDEBAR                                    │
├─────────────────────────────────────────────┤
│  👤 Employee Name                           │
│  📧 EMP001                                  │
│                                             │
│  ► Dashboard          (Default)             │
│  ► Attendance Log                           │
│  ► Salary Details     (NEW)                 │
│  ► Leave Requests                           │
│  ► Profile Settings                         │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│  MAIN CONTENT                               │
├─────────────────────────────────────────────┤
│  [Today's Status Card]        (NEW)         │
│  [Face Check-In/Out]                        │
│  [Monthly Summary Card]       (NEW)         │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│  RIGHT PANEL                                │
├─────────────────────────────────────────────┤
│  Quick Actions:                             │
│  • Clock In/Out                             │
│  • Request Leave                            │
│  • View Salary                              │
│                                             │
│  Recent Activity:                           │
│  • Last check-in/out                        │
└─────────────────────────────────────────────┘
```

---

## 🔔 Notifications & Alerts

### Success Messages
- ✅ "Check-in successful - Status: PRESENT"
- ✅ "Check-out successful - Working hours: 8.5 hrs"
- ✅ "Salary slip generated successfully!"

### Warning Messages
- ⚠️ "Late check-in - Status: LATE"
- ⚠️ "Working hours less than 4 - Status: HALF_DAY"

### Error Messages
- ❌ "Face not recognized - Contact admin"
- ❌ "Camera access denied"
- ❌ "Error loading salary details"

---

## 💡 Pro Tips

### For Employees

1. **Check-in Early**
   - Arrive before 10:30 AM to avoid late status
   - Late status incurs ₹200 penalty per day

2. **Always Check-Out**
   - Required for working hours calculation
   - Affects half-day status determination

3. **Monitor Monthly Summary**
   - Track attendance percentage
   - Aim for 90%+ attendance

4. **Download Salary Slips**
   - Keep for personal records
   - Required for loan applications

### For Administrators

1. **Set Appropriate Penalties**
   - Balance between discipline and fairness
   - Consider company policy

2. **Configure Incentives**
   - Reward good attendance
   - Motivate employees

3. **Review Monthly Reports**
   - Identify attendance patterns
   - Address chronic lateness

---

## 📊 Sample Data

### Good Attendance Example
```
Month: December 2024
Working Days: 26
Present: 24
Late: 0
Half Days: 0
Absent: 2
Percentage: 92.31%
Net Salary: ₹28,615.38
```

### Average Attendance Example
```
Month: December 2024
Working Days: 26
Present: 20
Late: 2
Half Days: 1
Absent: 5
Percentage: 80.77%
Net Salary: ₹24,230.77
```

### Poor Attendance Example
```
Month: December 2024
Working Days: 26
Present: 15
Late: 5
Half Days: 2
Absent: 9
Percentage: 65.38%
Net Salary: ₹18,461.54
```

---

## 🎯 Key Takeaways

✅ **Automated** - No manual status entry needed
✅ **Transparent** - Clear salary breakdown
✅ **Fair** - Consistent rules for all
✅ **Convenient** - PDF generation on-demand
✅ **Real-time** - Instant updates
✅ **Secure** - Employee-specific access

---

**Ready to use! Start with QUICK_START.md for setup.**
