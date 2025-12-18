import sqlite3

DB_NAME = "student_grades.db"

#DATABASE
def create_tables():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)


    cur.execute("PRAGMA table_info(users)")
    columns = [c[1] for c in cur.fetchall()]
    if "role" not in columns:
        cur.execute("ALTER TABLE users ADD COLUMN role TEXT")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        student_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        department TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS marks (
        mark_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        subject TEXT,
        marks INTEGER,
        FOREIGN KEY (student_id) REFERENCES students(student_id)
    )
    """)

    conn.commit()
    conn.close()

def create_default_admin():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT 1 FROM users WHERE role='admin' LIMIT 1")
    if cur.fetchone() is None:
        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            ("admin", "admin123", "admin")
        )
        conn.commit()

    conn.close()

#LOGIN
def login():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    u = input("Username: ")
    p = input("Password: ")

    cur.execute(
        "SELECT role FROM users WHERE username=? AND password=?",
        (u, p)
    )
    row = cur.fetchone()
    conn.close()

    return row[0] if row else None

def student_register():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    print("\n--- Student Registration ---")
    u = input("Username: ")
    p = input("Password: ")

    try:
        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (u, p, "student")
        )
        conn.commit()
        print("Registration successful!")
    except sqlite3.IntegrityError:
        print("Username already exists!")

    conn.close()

#CRUD
def add_student():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    name = input("Name: ")
    dept = input("Department: ")

    cur.execute(
        "INSERT INTO students (name, department) VALUES (?, ?)",
        (name, dept)
    )

    conn.commit()
    conn.close()
    print("Student added!")

def add_marks():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    sid = input("Student ID: ")
    subject = input("Subject: ")
    marks = input("Marks: ")

    cur.execute(
        "INSERT INTO marks (student_id, subject, marks) VALUES (?, ?, ?)",
        (sid, subject, marks)
    )

    conn.commit()
    conn.close()
    print("Marks added!")

def update_marks():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    mid = input("Mark ID to update: ")
    new_marks = input("New marks: ")

    cur.execute(
        "UPDATE marks SET marks=? WHERE mark_id=?",
        (new_marks, mid)
    )

    conn.commit()
    conn.close()
    print("Marks updated!")

def delete_student():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    sid = input("Student ID: ")

    cur.execute("DELETE FROM marks WHERE student_id=?", (sid,))
    cur.execute("DELETE FROM students WHERE student_id=?", (sid,))

    conn.commit()
    conn.close()
    print("Student deleted!")

def grade(m):
    m = int(m)
    if m >= 90: return "A"
    if m >= 75: return "B"
    if m >= 50: return "C"
    return "Fail"

def view_students():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
    SELECT s.student_id, s.name, s.department,
           m.mark_id, m.subject, m.marks
    FROM students s
    LEFT JOIN marks m ON s.student_id = m.student_id
    """)

    rows = cur.fetchall()
    conn.close()

    print("\nID | Name | Dept | MarkID | Subject | Marks | Grade")
    print("-" * 65)
    for r in rows:
        sid, n, d, mid, sub, m = r
        if m is None:
            print(f"{sid} | {n} | {d} | - | - | - | -")
        else:
            print(f"{sid} | {n} | {d} | {mid} | {sub} | {m} | {grade(m)}")

#ADMIN
def add_admin():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    u = input("New admin username: ")
    p = input("Password: ")

    try:
        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (u, p, "admin")
        )
        conn.commit()
        print("Admin added!")
    except sqlite3.IntegrityError:
        print("Username exists!")

    conn.close()

def delete_admin():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    u = input("Admin username to delete: ")

    if u == "admin":
        print("Default admin cannot be deleted!")
    else:
        cur.execute(
            "DELETE FROM users WHERE username=? AND role='admin'",
            (u,)
        )
        conn.commit()
        print("Admin deleted!")

    conn.close()


def admin_menu():
    while True:
        print("""
--- ADMIN MENU ---
1. Add Student
2. Add Marks
3. Update Marks
4. View Students
5. Delete Student
6. Add Admin
7. Delete Admin
8. Logout
""")
        ch = input("Choice: ")

        if ch == "1": add_student()
        elif ch == "2": add_marks()
        elif ch == "3": update_marks()
        elif ch == "4": view_students()
        elif ch == "5": delete_student()
        elif ch == "6": add_admin()
        elif ch == "7": delete_admin()
        elif ch == "8": break
        else: print("Invalid choice")

def student_menu():
    while True:
        print("""
--- STUDENT MENU ---
1. View Students
2. Logout
""")
        ch = input("Choice: ")

        if ch == "1": view_students()
        elif ch == "2": break
        else: print("Invalid choice")


def main():
    create_tables()
    create_default_admin()

    while True:
        print("""
--- WELCOME ---
1. Login
2. Student Registration
3. Exit
""")
        ch = input("Choice: ")

        if ch == "1":
            role = login()
            if role == "admin":
                admin_menu()
            elif role == "student":
                student_menu()
            else:
                print("Invalid login")
        elif ch == "2":
            student_register()
        elif ch == "3":
            break
        else:
            print("Invalid choice")

main()
