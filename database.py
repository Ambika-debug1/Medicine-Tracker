import sqlite3
from pathlib import Path

# --------------------------------
# 1. Database Configuration
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "medicine_v2.db"


# --------------------------------
# 2. Database Connection
# --------------------------------

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# --------------------------------
# 3. Create Database Tables
# --------------------------------

def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # Medicines Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicines (
        medicine_id INTEGER PRIMARY KEY AUTOINCREMENT,
        medicine_name TEXT NOT NULL,
        dosage TEXT NOT NULL,
        frequency TEXT NOT NULL,
        start_date TEXT NOT NULL,
        end_date TEXT,
        stock INTEGER DEFAULT 0 CHECK(stock >= 0)
    )
    """)

    # Medicine Schedule Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicine_schedule (
        schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
        medicine_id INTEGER NOT NULL,
        reminder_time TEXT NOT NULL,
        FOREIGN KEY (medicine_id)
        REFERENCES medicines(medicine_id)
        ON DELETE CASCADE
    )
    """)

    # Medicine History Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicine_history (
        history_id INTEGER PRIMARY KEY AUTOINCREMENT,
        medicine_id INTEGER NOT NULL,
        schedule_id INTEGER,
        scheduled_time TEXT NOT NULL,
        status TEXT NOT NULL,
        taken_at TEXT,
        CHECK(status IN ('Taken', 'Missed', 'Pending')),
        FOREIGN KEY (medicine_id)
        REFERENCES medicines(medicine_id)
        ON DELETE CASCADE
    )
    """)
    # Check whether schedule_id column exists

    cursor.execute("PRAGMA table_info(medicine_history)")
    columns = [column[1] for column in cursor.fetchall()]

    if "schedule_id" not in columns:
        cursor.execute("""
            ALTER TABLE medicine_history
            ADD COLUMN schedule_id INTEGER
        """)

    # Prevent duplicate history for the same reminder and date

    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        unique_reminder_history
        ON medicine_history(schedule_id, scheduled_time)
        WHERE schedule_id IS NOT NULL
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)
    # Add user_id to medicines table
    cursor.execute("PRAGMA table_info(medicines)")
    columns = [column[1] for column in cursor.fetchall()]

    if "user_id" not in columns:
        cursor.execute("""
            ALTER TABLE medicines
            ADD COLUMN user_id INTEGER REFERENCES users(user_id)
        """)

    # Link existing medicines to the first registered user
    cursor.execute("SELECT user_id FROM users ORDER BY user_id LIMIT 1")
    first_user = cursor.fetchone()

    if first_user:
        cursor.execute("""
            UPDATE medicines
            SET user_id = ?
            WHERE user_id IS NULL
        """, (first_user[0],))
    conn.commit()
    conn.close()

    print("All database tables created successfully!")


# --------------------------------
# 4. Add Medicine
# --------------------------------

def add_medicine(name, dosage, frequency, start_date,
                 end_date=None, stock=0,user_id=None):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO medicines
    (medicine_name, dosage, frequency, start_date, end_date, stock,user_id)
    VALUES (?, ?, ?, ?, ?, ?,?)
    """, (name, dosage, frequency, start_date, end_date, stock,user_id))

    conn.commit()

    medicine_id = cursor.lastrowid

    conn.close()

    return medicine_id


# --------------------------------
# 5. View All Medicines
# --------------------------------

def get_all_medicines(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM medicines
                   WHERE user_id=?
    ORDER BY medicine_id DESC
    """,(user_id,))

    records = cursor.fetchall()

    conn.close()

    return records


# --------------------------------
# 6. Search Medicine
# --------------------------------

def search_medicine(name,user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM medicines
    WHERE medicine_name LIKE ? AND user_id = ?
    """, ('%' + name + '%',user_id))

    records = cursor.fetchall()

    conn.close()

    return records


# --------------------------------
# 7. Update Medicine
# --------------------------------

def update_medicine(medicine_id, name, dosage,
                    frequency, start_date, end_date, stock,user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE medicines
    SET medicine_name = ?,
        dosage = ?,
        frequency = ?,
        start_date = ?,
        end_date = ?,
        stock = ?
    WHERE medicine_id = ? AND user_id=?
    """, (name, dosage, frequency, start_date,
          end_date, stock, medicine_id,user_id))

    conn.commit()

    updated_rows = cursor.rowcount

    conn.close()

    return updated_rows


# --------------------------------
# 8. Delete Medicine
# --------------------------------

def delete_medicine(medicine_id,user_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM medicines
    WHERE medicine_id = ? AND user_id = ?
    """, (medicine_id,user_id))

    conn.commit()

    deleted_rows = cursor.rowcount

    conn.close()

    return deleted_rows


# --------------------------------
# 9. Main Execution
# --------------------------------

if __name__ == "__main__":

    create_tables()

    print("Database connected successfully!")
    print("Medicine Tracker database is ready!")