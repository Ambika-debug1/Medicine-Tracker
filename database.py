import os
import psycopg


# --------------------------------
# 1. Database Connection
# --------------------------------

def get_connection():
    database_url = os.environ.get("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is missing")

    return psycopg.connect(database_url)


# --------------------------------
# 2. Create Database Tables
# --------------------------------

def create_tables():

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    username TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS medicines (
                    medicine_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    medicine_name TEXT NOT NULL,
                    dosage TEXT NOT NULL,
                    frequency TEXT NOT NULL,
                    start_date TEXT NOT NULL,
                    end_date TEXT,
                    stock INTEGER DEFAULT 0 CHECK(stock >= 0),
                    user_id INTEGER REFERENCES users(user_id)
                        ON DELETE CASCADE
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS medicine_schedule (
                    schedule_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    medicine_id INTEGER NOT NULL REFERENCES medicines(medicine_id)
                        ON DELETE CASCADE,
                    reminder_time TEXT NOT NULL
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS medicine_history (
                    history_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    medicine_id INTEGER NOT NULL REFERENCES medicines(medicine_id)
                        ON DELETE CASCADE,
                    schedule_id INTEGER REFERENCES medicine_schedule(schedule_id)
                        ON DELETE SET NULL,
                    scheduled_time TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('Taken', 'Missed', 'Pending')),
                    taken_at TEXT
                )
            """)

            cursor.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS unique_reminder_history
                ON medicine_history(schedule_id, scheduled_time)
                WHERE schedule_id IS NOT NULL
            """)

        conn.commit()
        print("All database tables created successfully!")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# --------------------------------
# 3. Add Medicine
# --------------------------------

def add_medicine(name, dosage, frequency, start_date,
                 end_date=None, stock=0, user_id=None):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO medicines
                (medicine_name, dosage, frequency, start_date,
                 end_date, stock, user_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING medicine_id
            """, (name, dosage, frequency, start_date,
                  end_date, stock, user_id))

            medicine_id = cursor.fetchone()[0]

        conn.commit()
        return medicine_id

    finally:
        conn.close()


# --------------------------------
# 4. View All Medicines
# --------------------------------

def get_all_medicines(user_id):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT * FROM medicines
                WHERE user_id = %s
                ORDER BY medicine_id DESC
            """, (user_id,))

            return cursor.fetchall()

    finally:
        conn.close()


# --------------------------------
# 5. Search Medicine
# --------------------------------

def search_medicine(name, user_id):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT * FROM medicines
                WHERE medicine_name ILIKE %s
                AND user_id = %s
            """, ('%' + name + '%', user_id))

            return cursor.fetchall()

    finally:
        conn.close()


# --------------------------------
# 6. Update Medicine
# --------------------------------

def update_medicine(medicine_id, name, dosage,
                    frequency, start_date, end_date, stock, user_id):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                UPDATE medicines
                SET medicine_name = %s,
                    dosage = %s,
                    frequency = %s,
                    start_date = %s,
                    end_date = %s,
                    stock = %s
                WHERE medicine_id = %s AND user_id = %s
            """, (name, dosage, frequency, start_date,
                  end_date, stock, medicine_id, user_id))

            updated_rows = cursor.rowcount

        conn.commit()
        return updated_rows

    finally:
        conn.close()


# --------------------------------
# 7. Delete Medicine
# --------------------------------

def delete_medicine(medicine_id, user_id):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                DELETE FROM medicines
                WHERE medicine_id = %s AND user_id = %s
            """, (medicine_id, user_id))

            deleted_rows = cursor.rowcount

        conn.commit()
        return deleted_rows

    finally:
        conn.close()


# --------------------------------
# 8. Main Execution
# --------------------------------

if __name__ == "__main__":
    create_tables()
    print("Medicine Tracker database is ready!")