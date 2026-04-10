# Employee Login Credentials

## Complete Employee List

| Employee ID | Employee Name | Email | Password |
|------------|---------------|-------|----------|
| EMP001 | Rajesh Patil | rajesh.patil@company.com | emp123 |
| EMP002 | Priya Deshmukh | priya.deshmukh@company.com | emp123 |
| EMP003 | Amit Kulkarni | amit.kulkarni@company.com | emp123 |
| EMP004 | Sneha Joshi | sneha.joshi@company.com | emp123 |
| EMP005 | Vikram Shinde | vikram.shinde@company.com | emp123 |
| EMP006 | Pooja Pawar | pooja.pawar@company.com | emp123 |
| EMP007 | Rahul Jadhav | rahul.jadhav@company.com | emp123 |
| EMP008 | Anjali Bhosale | anjali.bhosale@company.com | emp123 |
| EMP009 | Sanjay More | sanjay.more@company.com | emp123 |
| EMP010 | Kavita Gaikwad | kavita.gaikwad@company.com | emp123 |

## How to Login

### Option 1: Login with Employee ID
```
Login ID: EMP001
Password: emp123
Role: Employee
```

### Option 2: Login with Email
```
Login ID: rajesh.patil@company.com
Password: emp123
Role: Employee
```

## What Happens After Login

When you login with **EMP001**:
- System shows: "Welcome, Rajesh Patil!"
- Dashboard shows attendance for: rajesh.patil@company.com
- All features work with the email linked to EMP001

## Database Structure

```
users table:
- id: 1, 2, 3... (database ID)
- employee_id: EMP001, EMP002, EMP003... (unique employee identifier)
- name: Rajesh Patil, Priya Deshmukh... (employee name)
- email: rajesh.patil@company.com... (unique email for login)
```

## Example

**Login with EMP002:**
1. Enter: EMP002
2. Password: emp123
3. System finds: employee_id = 'EMP002'
4. Gets: name = 'Priya Deshmukh', email = 'priya.deshmukh@company.com'
5. Shows: "Welcome, Priya Deshmukh!"
6. Loads attendance for: priya.deshmukh@company.com

## SQL to Verify Database

```sql
-- Check all employees
SELECT employee_id, name, email FROM users ORDER BY employee_id;

-- Check specific employee
SELECT employee_id, name, email FROM users WHERE employee_id = 'EMP002';
```

## Fix Wrong Data

If EMP002 shows wrong name, run:
```sql
UPDATE users SET 
    name = 'Priya Deshmukh', 
    email = 'priya.deshmukh@company.com' 
WHERE employee_id = 'EMP002';
```
