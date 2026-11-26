
import sqlite3

def connect_db():
    return sqlite3.connect("attendance.db")


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            roll_no TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL,
            UNIQUE(roll_no, attendance_date),
            FOREIGN KEY (roll_no) REFERENCES students(roll_no)
        )
    """)

    conn.commit()
    conn.close()


def add_student_db(roll, name):
    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO students VALUES (?, ?)",
            (roll, name)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def get_students():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students ORDER BY roll_no")
    students = cursor.fetchall()

    conn.close()
    return students


def save_attendance(roll, attendance_date, status):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO attendance
        (roll_no, attendance_date, status)
        VALUES (?, ?, ?)
        ON CONFLICT(roll_no, attendance_date)
        DO UPDATE SET status = excluded.status
    """, (roll, attendance_date, status))

    conn.commit()
    conn.close()

def get_attendance_summary():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.roll_no,
            s.name,
            COUNT(a.id) AS total_classes,
            COALESCE(
                SUM(CASE WHEN a.status = 'Present' THEN 1 ELSE 0 END),
                0
            ) AS present_classes
        FROM students s
        LEFT JOIN attendance a
            ON s.roll_no = a.roll_no
        GROUP BY s.roll_no, s.name
        ORDER BY s.roll_no
    """)

    records = cursor.fetchall()
    conn.close()

    return records

def get_monthly_attendance(month):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            attendance_date,
            SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END),
            SUM(CASE WHEN status = 'Absent' THEN 1 ELSE 0 END)
        FROM attendance
        WHERE attendance_date LIKE ?
        GROUP BY attendance_date
        ORDER BY attendance_date
    """, (month + "%",))

    records = cursor.fetchall()
    conn.close()

    return records
