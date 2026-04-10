# Face Recognition Project

## Setup Instructions

### 1. Install Missing Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Install PostgreSQL
- Download from: https://www.postgresql.org/download/windows/
- Remember your postgres password

### 3. Setup Database
```bash
psql -U postgres -f ../database/schema.sql
```

### 4. Configure Database
Edit `backend/config.py` and update:
- DB_PASSWORD with your PostgreSQL password

### 5. Run Backend
```bash
cd backend
python app.py
```

### 6. Run Frontend
Open `frontend/index.html` in your browser

## Usage
1. **Register**: Capture face and enter name/email
2. **Recognize**: Capture face to identify user
3. **Users**: View all registered users

## Tech Stack
- Frontend: HTML, CSS, JavaScript
- Backend: Python, Flask
- Database: PostgreSQL
- Face Recognition: OpenCV, face_recognition
