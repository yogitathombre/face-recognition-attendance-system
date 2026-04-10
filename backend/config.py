import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    DB_HOST = 'localhost'
    DB_NAME = 'attendance_system'
    DB_USER = 'postgres'
    DB_PASSWORD = 'yogita17'
    DB_PORT = 5432
    UPLOAD_FOLDER = '../uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
