import psycopg2
from config import Config

# Maharashtrian employee names
employees = [
    ("Rajesh Patil", "rajesh.patil@company.com"),
    ("Priya Deshmukh", "priya.deshmukh@company.com"),
    ("Amit Kulkarni", "amit.kulkarni@company.com"),
    ("Sneha Joshi", "sneha.joshi@company.com"),
    ("Vikram Shinde", "vikram.shinde@company.com"),
    ("Pooja Pawar", "pooja.pawar@company.com"),
    ("Rahul Jadhav", "rahul.jadhav@company.com"),
    ("Anjali Bhosale", "anjali.bhosale@company.com"),
    ("Sanjay More", "sanjay.more@company.com"),
    ("Kavita Gaikwad", "kavita.gaikwad@company.com"),
    ("Nikhil Sawant", "nikhil.sawant@company.com"),
    ("Manisha Kale", "manisha.kale@company.com"),
    ("Aditya Deshpande", "aditya.deshpande@company.com"),
    ("Shruti Wagh", "shruti.wagh@company.com"),
    ("Ganesh Kamble", "ganesh.kamble@company.com"),
    ("Rupali Salunkhe", "rupali.salunkhe@company.com"),
    ("Sachin Mane", "sachin.mane@company.com"),
    ("Vaishali Rane", "vaishali.rane@company.com"),
    ("Mahesh Chavan", "mahesh.chavan@company.com"),
    ("Swati Nikam", "swati.nikam@company.com")
]

def add_employees():
    try:
        conn = psycopg2.connect(
            host=Config.DB_HOST,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            port=Config.DB_PORT
        )
        cur = conn.cursor()
        
        added = 0
        skipped = 0
        
        for name, email in employees:
            try:
                # Check if email already exists
                cur.execute('SELECT id FROM users WHERE email = %s', (email,))
                if cur.fetchone():
                    print(f"Skipped: {name} ({email}) - already exists")
                    skipped += 1
                    continue
                
                # Insert without face_encoding (will be enrolled later by admin)
                cur.execute(
                    'INSERT INTO users (name, email, face_encoding) VALUES (%s, %s, %s)',
                    (name, email, '[]')  # Empty face encoding
                )
                conn.commit()
                print(f"Added: {name} ({email})")
                added += 1
                
            except Exception as e:
                print(f"Error adding {name}: {str(e)}")
                conn.rollback()
        
        cur.close()
        conn.close()
        
        print(f"\n✅ Summary:")
        print(f"   Added: {added} employees")
        print(f"   Skipped: {skipped} employees")
        print(f"\n📝 Note: Admin needs to enroll faces for these employees")
        
    except Exception as e:
        print(f"❌ Database connection error: {str(e)}")

if __name__ == '__main__':
    print("Adding Maharashtrian employees to database...\n")
    add_employees()
