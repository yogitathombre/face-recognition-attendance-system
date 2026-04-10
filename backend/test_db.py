import psycopg2

try:
    conn = psycopg2.connect(
        host='localhost',
        database='attendance_system',
        user='postgres',
        password='yogita17',
        port=5432
    )
    
    cur = conn.cursor()
    
    # Create table if not exists
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            face_encoding TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cur.execute('CREATE INDEX IF NOT EXISTS idx_email ON users(email)')
    
    conn.commit()
    cur.close()
    conn.close()
    
    print("SUCCESS: Database connected!")
    print("SUCCESS: Table 'users' created/verified!")
    
except Exception as e:
    print(f"ERROR: {e}")
