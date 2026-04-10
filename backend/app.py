from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import psycopg2
import cv2
import numpy as np
import base64
import io
from PIL import Image
import json
from datetime import datetime, timedelta
import os
from config import Config
from utils import calculate_attendance_status, calculate_monthly_summary, calculate_salary
from pdf_generator import generate_salary_slip_pdf

app = Flask(__name__, static_folder='../frontend', static_url_path='')
app.config.from_object(Config)
CORS(app)

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/dashboard')
def dashboard():
    return send_from_directory('../frontend', 'dashboard.html')

@app.route('/employee')
def employee():
    return send_from_directory('../frontend', 'employee.html')

def get_db_connection():
    conn = psycopg2.connect(
        host=app.config['DB_HOST'],
        database=app.config['DB_NAME'],
        user=app.config['DB_USER'],
        password=app.config['DB_PASSWORD'],
        port=app.config['DB_PORT']
    )
    return conn

def extract_face_features(img_array):
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    
    if len(faces) == 0:
        return None
    
    x, y, w, h = faces[0]
    face_roi = gray[y:y+h, x:x+w]
    face_resized = cv2.resize(face_roi, (100, 100))
    return face_resized.flatten().tolist()

def mark_attendance(user_id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute(
            'SELECT id, check_in_time, check_out_time FROM attendance WHERE user_id = %s AND date = CURRENT_DATE',
            (user_id,)
        )
        record = cur.fetchone()
        
        if not record:
            # Initial check-in - status will be calculated
            check_in_time = datetime.now()
            status = calculate_attendance_status(check_in_time, None, None)
            
            cur.execute(
                'INSERT INTO attendance (user_id, date, check_in_time, status) VALUES (%s, CURRENT_DATE, CURRENT_TIMESTAMP, %s) RETURNING id, check_in_time',
                (user_id, status)
            )
            result = cur.fetchone()
            conn.commit()
            cur.close()
            conn.close()
            return {
                'status': 'checked_in',
                'message': 'Check-in successful',
                'check_in_time': str(result[1]),
                'attendance_status': status
            }
        
        elif record[1] and not record[2]:
            # Check-out - update status based on working hours
            cur.execute(
                'UPDATE attendance SET check_out_time = CURRENT_TIMESTAMP, working_hours = CURRENT_TIMESTAMP - check_in_time WHERE id = %s RETURNING check_out_time, working_hours, check_in_time',
                (record[0],)
            )
            result = cur.fetchone()
            
            # Calculate final status
            status = calculate_attendance_status(result[2], result[0], result[1])
            cur.execute('UPDATE attendance SET status = %s WHERE id = %s', (status, record[0]))
            
            conn.commit()
            cur.close()
            conn.close()
            
            hours = result[1].total_seconds() / 3600
            return {
                'status': 'checked_out',
                'message': 'Check-out successful',
                'check_in_time': str(record[1]),
                'check_out_time': str(result[0]),
                'working_hours': f'{hours:.2f} hours',
                'attendance_status': status
            }
        
        else:
            cur.close()
            conn.close()
            return {
                'status': 'already_marked',
                'message': 'Attendance already marked for today',
                'check_in_time': str(record[1]),
                'check_out_time': str(record[2])
            }
    
    except Exception as e:
        return {
            'status': 'error',
            'message': str(e)
        }

@app.route('/login', methods=['POST'])
def login():
    conn = None
    cur = None
    try:
        data = request.json
        email_or_id = data.get('email')
        password = data.get('password')
        role = data.get('role')
        
        if password == 'admin123' or password == 'emp123':
            # Get user name from database
            try:
                conn = get_db_connection()
                cur = conn.cursor()
                cur.execute('SELECT name, email FROM users WHERE email = %s OR employee_id = %s', (email_or_id, email_or_id))
                user = cur.fetchone()
                
                if user:
                    return jsonify({
                        'success': True,
                        'user': {'email': user[1], 'name': user[0], 'role': role}
                    }), 200
            except:
                pass
            finally:
                if cur:
                    cur.close()
                if conn:
                    conn.close()
            
            # Fallback if user not found in database
            return jsonify({
                'success': True,
                'user': {'email': email_or_id, 'role': role}
            }), 200
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/register', methods=['POST'])
def register():
    try:
        data = request.json
        name = data.get('name')
        email = data.get('email')
        image_data = data.get('image')
        
        img_bytes = base64.b64decode(image_data.split(',')[1])
        img = Image.open(io.BytesIO(img_bytes))
        img_array = np.array(img)
        
        features = extract_face_features(img_array)
        if features is None:
            return jsonify({'error': 'No face detected'}), 400
        
        features_json = json.dumps(features)
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('INSERT INTO users (name, email, face_encoding) VALUES (%s, %s, %s) RETURNING id',
                    (name, email, features_json))
        user_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        
        return jsonify({'message': 'User registered successfully', 'id': user_id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/recognize', methods=['POST'])
def recognize():
    with open('debug.log', 'a') as f:
        f.write("\n=== RECOGNIZE CALLED ===\n")
        f.flush()
    try:
        data = request.json
        image_data = data.get('image')
        logged_in_email = data.get('email')  # Email of logged-in employee
        
        img_bytes = base64.b64decode(image_data.split(',')[1])
        img = Image.open(io.BytesIO(img_bytes))
        img_array = np.array(img)
        
        unknown_features = extract_face_features(img_array)
        if unknown_features is None:
            return jsonify({'error': 'No face detected'}), 400
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        # If logged in employee provided, only verify that specific employee
        if logged_in_email:
            cur.execute('SELECT id, name, email, face_encoding::text FROM users WHERE email = %s', (logged_in_email,))
        else:
            cur.execute("SELECT id, name, email, face_encoding::text FROM users WHERE face_encoding IS NOT NULL")
        
        users = cur.fetchall()
        cur.close()
        conn.close()
        
        # Filter out empty encodings in Python
        valid_users = []
        for u in users:
            try:
                enc = u[3]
                if isinstance(enc, bytes):
                    enc = enc.decode('utf-8')
                parsed = json.loads(enc)
                if parsed and len(parsed) > 100:
                    valid_users.append(u)
            except:
                pass
        
        with open('debug.log', 'a') as f:
            f.write(f"logged_in_email: {logged_in_email}\n")
            f.write(f"valid users with face data: {len(valid_users)}\n")
            for u in valid_users:
                f.write(f"  - {u[1]} ({u[2]})\n")
            f.flush()
        
        if not valid_users:
            return jsonify({'recognized': False, 'message': 'Your face is not enrolled. Please contact admin.', 'min_distance': 0}), 200
        
        unknown_array = np.array(unknown_features)
        best_match = None
        min_distance = float('inf')
        
        for user in valid_users:
            try:
                face_enc = user[3]
                if isinstance(face_enc, bytes):
                    face_enc = face_enc.decode('utf-8')
                elif not isinstance(face_enc, str):
                    face_enc = str(face_enc)
                
                stored_features = json.loads(face_enc)
                stored_array = np.array(stored_features)
                distance = np.linalg.norm(stored_array - unknown_array)
                
                with open('debug.log', 'a') as f:
                    f.write(f"{user[1]}: distance = {distance}\n")
                    f.flush()
                
                if distance < min_distance:
                    min_distance = distance
                    best_match = user
            except Exception as e:
                continue
        
        if min_distance == float('inf'):
            return jsonify({'recognized': False, 'message': 'Your face is not enrolled. Please contact admin.', 'min_distance': 0}), 200
        
        threshold = 5000 if logged_in_email else 3000
        
        if best_match and min_distance < threshold:
            if logged_in_email and best_match[2] != logged_in_email:
                return jsonify({
                    'recognized': False,
                    'message': 'Face does not match. Please contact admin.',
                    'min_distance': float(min_distance)
                }), 200
            attendance_result = mark_attendance(best_match[0])
            return jsonify({
                'recognized': True,
                'id': best_match[0],
                'name': best_match[1],
                'email': best_match[2],
                'distance': float(min_distance),
                'attendance': attendance_result
            }), 200
        
        return jsonify({'recognized': False, 'message': 'Face not recognized. Please contact admin to enroll your face.', 'min_distance': float(min_distance)}), 200
    except Exception as e:
        print(f"Error in recognize: {str(e)}", flush=True)
        return jsonify({'error': str(e)}), 500

@app.route('/users', methods=['GET'])
def get_users():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT id, name, email, employee_id, created_at FROM users ORDER BY id')
        users = cur.fetchall()
        cur.close()
        conn.close()
        
        users_list = [{'id': u[0], 'name': u[1], 'email': u[2], 'employee_id': u[3], 'created_at': str(u[4])} for u in users]
        return jsonify(users_list), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/update-face', methods=['POST'])
def update_face():
    try:
        data = request.json
        employee_id = data.get('employee_id')
        image_data = data.get('image')
        
        print(f"Updating face for: {employee_id}", flush=True)
        
        img_bytes = base64.b64decode(image_data.split(',')[1])
        img = Image.open(io.BytesIO(img_bytes))
        img_array = np.array(img)
        
        features = extract_face_features(img_array)
        if features is None:
            print("No face detected in image", flush=True)
            return jsonify({'error': 'No face detected'}), 400
        
        print(f"Face features extracted: {len(features)} features", flush=True)
        features_json = json.dumps(features)
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('UPDATE users SET face_encoding = %s WHERE email = %s',
                    (features_json, employee_id))
        rows_updated = cur.rowcount
        conn.commit()
        cur.close()
        conn.close()
        
        print(f"Rows updated: {rows_updated}", flush=True)
        
        if rows_updated > 0:
            return jsonify({'message': 'Face data updated successfully'}), 200
        else:
            return jsonify({'error': f'Employee {employee_id} not found'}), 404
    except Exception as e:
        print(f"Error in update_face: {str(e)}", flush=True)
        return jsonify({'error': str(e)}), 500

@app.route('/check-enrollment/<employee_id>', methods=['GET'])
def check_enrollment(employee_id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT id FROM users WHERE email = %s', (employee_id,))
        result = cur.fetchone()
        cur.close()
        conn.close()
        
        return jsonify({'enrolled': result is not None}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/employee/attendance-log/<employee_id>', methods=['GET'])
def get_attendance_log(employee_id):
    try:
        with open('debug.log', 'a') as f:
            f.write(f"\nAttendance log requested for: {employee_id}\n")
            f.flush()
        
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('''
            SELECT 
                a.date,
                u.name,
                a.check_in_time,
                a.check_out_time,
                EXTRACT(EPOCH FROM a.working_hours)/3600 as hours,
                a.status
            FROM attendance a
            JOIN users u ON a.user_id = u.id
            WHERE u.email = %s
            ORDER BY a.date DESC
        ''', (employee_id,))
        
        records = cur.fetchall()
        
        with open('debug.log', 'a') as f:
            f.write(f"Found {len(records)} records\n")
            f.flush()
        
        cur.close()
        conn.close()
        
        attendance_log = []
        for record in records:
            attendance_log.append({
                'date': str(record[0]),
                'employee_name': record[1],
                'check_in': str(record[2]) if record[2] else '-',
                'check_out': str(record[3]) if record[3] else '-',
                'working_hours': f'{record[4]:.2f} hrs' if record[4] else '-',
                'status': record[5] or 'present'
            })
        
        return jsonify(attendance_log), 200
    except Exception as e:
        with open('debug.log', 'a') as f:
            f.write(f"Error: {str(e)}\n")
            f.flush()
        return jsonify({'error': str(e)}), 500

@app.route('/employee/today-status/<employee_id>', methods=['GET'])
def get_today_status(employee_id):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('''
            SELECT 
                a.check_in_time,
                a.check_out_time,
                EXTRACT(EPOCH FROM a.working_hours)/3600 as hours,
                a.status,
                u.name
            FROM attendance a
            JOIN users u ON a.user_id = u.id
            WHERE u.email = %s AND a.date = CURRENT_DATE
        ''', (employee_id,))
        
        record = cur.fetchone()
        cur.close()
        conn.close()
        
        if record:
            return jsonify({
                'checked_in': True,
                'check_in_time': str(record[0]) if record[0] else None,
                'check_out_time': str(record[1]) if record[1] else None,
                'working_hours': f'{record[2]:.2f}' if record[2] else '0.00',
                'status': record[3] or 'present',
                'name': record[4]
            }), 200
        else:
            return jsonify({
                'checked_in': False,
                'status': 'not_checked_in'
            }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/employee/monthly-summary/<employee_id>', methods=['GET'])
def get_monthly_summary(employee_id):
    try:
        # Get month and year from query params or use current
        month = request.args.get('month', datetime.now().month, type=int)
        year = request.args.get('year', datetime.now().year, type=int)
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get user_id from email
        cur.execute('SELECT id FROM users WHERE email = %s', (employee_id,))
        user = cur.fetchone()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user_id = user[0]
        
        # Get attendance records for the month
        cur.execute('''
            SELECT 
                date,
                check_in_time,
                check_out_time,
                working_hours,
                status
            FROM attendance
            WHERE user_id = %s 
                AND EXTRACT(MONTH FROM date) = %s 
                AND EXTRACT(YEAR FROM date) = %s
            ORDER BY date
        ''', (user_id, month, year))
        
        records = cur.fetchall()
        cur.close()
        conn.close()
        
        # Convert to dict format
        attendance_records = []
        for record in records:
            attendance_records.append({
                'date': record[0],
                'check_in_time': record[1],
                'check_out_time': record[2],
                'working_hours': record[3],
                'status': record[4]
            })
        
        # Calculate summary
        summary = calculate_monthly_summary(attendance_records, year, month)
        summary['month'] = month
        summary['year'] = year
        
        return jsonify(summary), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/employee/salary-calculation/<employee_id>', methods=['GET'])
def get_salary_calculation(employee_id):
    conn = None
    cur = None
    try:
        month = request.args.get('month', datetime.now().month, type=int)
        year = request.args.get('year', datetime.now().year, type=int)
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get user_id
        cur.execute('SELECT id FROM users WHERE email = %s', (employee_id,))
        user = cur.fetchone()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user_id = user[0]
        
        # Use default salary values
        base_salary = 30000.00
        late_penalty = 200.00
        incentives = 0.00
        
        # Get attendance records
        cur.execute('''
            SELECT status
            FROM attendance
            WHERE user_id = %s 
                AND EXTRACT(MONTH FROM date) = %s 
                AND EXTRACT(YEAR FROM date) = %s
        ''', (user_id, month, year))
        
        records = cur.fetchall()
        attendance_records = [{'status': r[0]} for r in records]
        
        summary = calculate_monthly_summary(attendance_records, year, month)
        salary_data = calculate_salary(
            base_salary,
            summary['present_days'],
            summary['late_days'],
            summary['half_days'],
            summary['total_working_days'],
            late_penalty,
            incentives
        )
        
        result = {
            **salary_data,
            'total_working_days': summary['total_working_days'],
            'absent_days': summary['absent_days'],
            'attendance_percentage': summary['attendance_percentage'],
            'month': month,
            'year': year
        }
        
        return jsonify(result), 200
    except Exception as e:
        print(f"Salary calculation error: {str(e)}", flush=True)
        return jsonify({'error': str(e)}), 500
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

@app.route('/employee/generate-salary-slip/<employee_id>', methods=['POST'])
def generate_salary_slip(employee_id):
    conn = None
    cur = None
    try:
        data = request.json
        month = data.get('month', datetime.now().month)
        year = data.get('year', datetime.now().year)
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get user info
        cur.execute('SELECT id, name, email FROM users WHERE email = %s', (employee_id,))
        user = cur.fetchone()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user_id = user[0]
        employee_data = {
            'name': user[1],
            'email': user[2],
            'employee_id': f'EMP{user_id:03d}'
        }
        
        # Use default salary values
        base_salary = 30000.00
        late_penalty = 200.00
        incentives = 0.00
        
        # Get attendance records
        cur.execute('''
            SELECT status
            FROM attendance
            WHERE user_id = %s 
                AND EXTRACT(MONTH FROM date) = %s 
                AND EXTRACT(YEAR FROM date) = %s
        ''', (user_id, month, year))
        
        records = cur.fetchall()
        attendance_records = [{'status': r[0]} for r in records]
        
        attendance_summary = calculate_monthly_summary(attendance_records, year, month)
        salary_data = calculate_salary(
            base_salary,
            attendance_summary['present_days'],
            attendance_summary['late_days'],
            attendance_summary['half_days'],
            attendance_summary['total_working_days'],
            late_penalty,
            incentives
        )
        
        # Generate PDF
        pdf_dir = os.path.join(os.path.dirname(__file__), '..', 'salary_slips')
        os.makedirs(pdf_dir, exist_ok=True)
        
        filename = f"salary_slip_{employee_data['employee_id']}_{year}_{month:02d}.pdf"
        pdf_path = os.path.join(pdf_dir, filename)
        
        generate_salary_slip_pdf(
            employee_data,
            salary_data,
            attendance_summary,
            month,
            year,
            pdf_path
        )
        
        return jsonify({
            'message': 'Salary slip generated successfully',
            'filename': filename,
            'download_url': f'/employee/download-salary-slip/{filename}'
        }), 200
        
    except Exception as e:
        print(f"Generate salary slip error: {str(e)}", flush=True)
        return jsonify({'error': str(e)}), 500
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

@app.route('/employee/download-salary-slip/<filename>', methods=['GET'])
def download_salary_slip(filename):
    try:
        pdf_dir = os.path.join(os.path.dirname(__file__), '..', 'salary_slips')
        pdf_path = os.path.join(pdf_dir, filename)
        
        if not os.path.exists(pdf_path):
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(pdf_path, as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/leave-request', methods=['POST'])
def create_leave_request():
    conn = None
    cur = None
    try:
        # Create table if not exists
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('''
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
            )
        ''')
        conn.commit()
        
        data = request.json
        email = data.get('email')
        leave_type = data.get('leave_type')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        reason = data.get('reason')
        
        cur.execute('SELECT id FROM users WHERE email = %s', (email,))
        user = cur.fetchone()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        cur.execute('''
            INSERT INTO leave_requests (user_id, leave_type, start_date, end_date, reason, status)
            VALUES (%s, %s, %s, %s, %s, 'pending')
            RETURNING id
        ''', (user[0], leave_type, start_date, end_date, reason))
        
        leave_id = cur.fetchone()[0]
        conn.commit()
        
        return jsonify({'message': 'Leave request submitted', 'id': leave_id}), 201
    except Exception as e:
        print(f"Leave request error: {str(e)}", flush=True)
        return jsonify({'error': str(e)}), 500
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

@app.route('/leave-requests/<email>', methods=['GET'])
def get_leave_requests(email):
    conn = None
    cur = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Create table if not exists
        cur.execute('''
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
            )
        ''')
        conn.commit()
        
        cur.execute('SELECT id FROM users WHERE email = %s', (email,))
        user = cur.fetchone()
        if not user:
            return jsonify([]), 200
        
        cur.execute('''
            SELECT id, leave_type, start_date, end_date, reason, status, admin_comment, created_at
            FROM leave_requests
            WHERE user_id = %s
            ORDER BY created_at DESC
        ''', (user[0],))
        
        requests = cur.fetchall()
        leave_list = [{
            'id': r[0],
            'leave_type': r[1],
            'start_date': str(r[2]),
            'end_date': str(r[3]),
            'reason': r[4],
            'status': r[5],
            'admin_comment': r[6],
            'created_at': str(r[7])
        } for r in requests]
        
        return jsonify(leave_list), 200
    except Exception as e:
        print(f"Get leave requests error: {str(e)}", flush=True)
        return jsonify([]), 200
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

@app.route('/admin/leave-requests', methods=['GET'])
def get_all_leave_requests():
    conn = None
    cur = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Create table if not exists
        cur.execute('''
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
            )
        ''')
        conn.commit()
        
        cur.execute('''
            SELECT lr.id, u.name, u.email, lr.leave_type, lr.start_date, lr.end_date, 
                   lr.reason, lr.status, lr.admin_comment, lr.created_at
            FROM leave_requests lr
            JOIN users u ON lr.user_id = u.id
            ORDER BY lr.created_at DESC
        ''')
        
        requests = cur.fetchall()
        leave_list = [{
            'id': r[0],
            'employee_name': r[1],
            'employee_email': r[2],
            'leave_type': r[3],
            'start_date': str(r[4]),
            'end_date': str(r[5]),
            'reason': r[6],
            'status': r[7],
            'admin_comment': r[8],
            'created_at': str(r[9])
        } for r in requests]
        
        return jsonify(leave_list), 200
    except Exception as e:
        print(f"Get all leave requests error: {str(e)}", flush=True)
        return jsonify([]), 200
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

@app.route('/admin/leave-request/<int:leave_id>', methods=['PUT'])
def update_leave_request(leave_id):
    conn = None
    cur = None
    try:
        data = request.json
        status = data.get('status')
        admin_comment = data.get('admin_comment', '')
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute('''
            UPDATE leave_requests
            SET status = %s, admin_comment = %s, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
        ''', (status, admin_comment, leave_id))
        
        conn.commit()
        
        return jsonify({'message': 'Leave request updated'}), 200
    except Exception as e:
        print(f"Update leave request error: {str(e)}", flush=True)
        return jsonify({'error': str(e)}), 500
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

@app.route('/admin/pending-leaves-count', methods=['GET'])
def get_pending_leaves_count():
    conn = None
    cur = None
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT COUNT(*) FROM leave_requests WHERE status = 'pending'")
        count = cur.fetchone()[0]
        
        return jsonify({'count': count}), 200
    except Exception as e:
        return jsonify({'count': 0}), 200
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()

if __name__ == '__main__':
    app.run(debug=False, port=5000, use_reloader=False)
