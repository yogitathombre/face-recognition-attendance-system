import psycopg2
from config import Config

# New Maharashtrian employee names
new_employees = [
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

def replace_employees():
    try:
        conn = psycopg2.connect(
            host=Config.DB_HOST,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            port=Config.DB_PORT
        )
        cur = conn.cursor()
        
        # Delete related data with CASCADE
        try:
            cur.execute('TRUNCATE TABLE attendance CASCADE')
            print("✅ Deleted attendance records")
        except:
            pass
        
        try:
            cur.execute('TRUNCATE TABLE leave_requests CASCADE')
            print("✅ Deleted leave requests")
        except:
            pass
        
        try:
            cur.execute('TRUNCATE TABLE salary_slips CASCADE')
            print("✅ Deleted salary slips")
        except:
            pass
        
        try:
            cur.execute('TRUNCATE TABLE employee_salary CASCADE')
            print("✅ Deleted employee salary")
        except:
            pass
        
        # Delete old employees with CASCADE
        cur.execute('TRUNCATE TABLE users CASCADE')
        conn.commit()
        print("✅ Deleted all old employees\n")
        
        # Add new employees
        added = 0
        for name, email in new_employees:
            cur.execute(
                'INSERT INTO users (name, email, face_encoding) VALUES (%s, %s, %s)',
                (name, email, '[]')
            )
            print(f"Added: {name} ({email})")
            added += 1
        
        conn.commit()
        cur.close()
        conn.close()
        
        print(f"\n✅ Successfully added {added} new Maharashtrian employees")
        print(f"📝 Admin needs to enroll faces for all employees")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == '__main__':
    confirm = input("⚠️  DELETE all employees and data? (yes/no): ")
    if confirm.lower() == 'yes':
        replace_employees()
    else:
        print("❌ Cancelled")
