from datetime import datetime, time, timedelta
import calendar

def calculate_attendance_status(check_in_time, check_out_time, working_hours):
    """
    Calculate attendance status based on check-in time and working hours
    Returns: 'present', 'late', 'half_day', or 'absent'
    """
    if not check_in_time:
        return 'absent'
    
    # Check if late (after 10:30 AM)
    late_threshold = time(10, 30)
    check_in_time_only = check_in_time.time() if isinstance(check_in_time, datetime) else check_in_time
    
    is_late = check_in_time_only > late_threshold
    
    # Check if half day (less than 4 hours)
    if check_out_time and working_hours:
        hours = working_hours.total_seconds() / 3600 if hasattr(working_hours, 'total_seconds') else 0
        if hours < 4:
            return 'half_day'
    
    return 'late' if is_late else 'present'

def get_working_days_in_month(year, month):
    """
    Calculate total working days in a month (excluding Sundays)
    """
    _, last_day = calendar.monthrange(year, month)
    working_days = 0
    
    for day in range(1, last_day + 1):
        date = datetime(year, month, day)
        # Exclude Sundays (weekday() returns 6 for Sunday)
        if date.weekday() != 6:
            working_days += 1
    
    return working_days

def calculate_monthly_summary(attendance_records, year, month):
    """
    Calculate monthly attendance summary
    Returns dict with present, late, half_day, absent counts and percentage
    """
    total_working_days = get_working_days_in_month(year, month)
    
    present_days = 0
    late_days = 0
    half_days = 0
    
    for record in attendance_records:
        status = record.get('status', 'present')
        if status == 'present':
            present_days += 1
        elif status == 'late':
            late_days += 1
            present_days += 1  # Late is still present
        elif status == 'half_day':
            half_days += 1
    
    # Calculate absent days
    total_present = present_days + half_days
    absent_days = total_working_days - total_present
    
    # Calculate attendance percentage
    attendance_percentage = (total_present / total_working_days * 100) if total_working_days > 0 else 0
    
    return {
        'total_working_days': total_working_days,
        'present_days': present_days,
        'late_days': late_days,
        'half_days': half_days,
        'absent_days': absent_days,
        'attendance_percentage': round(attendance_percentage, 2)
    }

def calculate_salary(base_salary, present_days, late_days, half_days, total_working_days, late_penalty, incentives):
    """
    Calculate net salary based on attendance
    Formula: (Base Salary / Total Working Days) × Present Days - (Late Days × Late Penalty) + Incentives
    """
    # Calculate per day salary
    per_day_salary = base_salary / total_working_days if total_working_days > 0 else 0
    
    # Calculate earned salary (present days + half of half_days)
    earned_days = present_days + (half_days * 0.5)
    earned_salary = per_day_salary * earned_days
    
    # Calculate deductions
    late_deduction = late_days * late_penalty
    total_deductions = late_deduction
    
    # Calculate net salary
    net_salary = earned_salary - total_deductions + incentives
    
    return {
        'base_salary': round(base_salary, 2),
        'per_day_salary': round(per_day_salary, 2),
        'earned_salary': round(earned_salary, 2),
        'present_days': present_days,
        'late_days': late_days,
        'half_days': half_days,
        'late_deduction': round(late_deduction, 2),
        'total_deductions': round(total_deductions, 2),
        'incentives': round(incentives, 2),
        'net_salary': round(net_salary, 2)
    }
