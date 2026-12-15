import database
from datetime import datetime


# --------------------------------
# 1. Validate Reminder Time
# --------------------------------

def valid_time(time_value):

    try:
        datetime.strptime(time_value, "%H:%M")
        return True

    except ValueError:
        return False


# --------------------------------
# 2. Add Medicine Reminder
# --------------------------------

def add_reminder():

    print("\n===== SET MEDICINE REMINDER =====")

    try:
        medicine_id = int(input("Enter Medicine ID: "))

        medicines = database.get_all_medicines()

        medicine = None

        for item in medicines:
            if item[0] == medicine_id:
                medicine = item
                break

        if medicine is None:
            print("Medicine not found!")
            return

        reminder_time = input(
            "Enter reminder time (HH:MM): "
        ).strip()

        if not valid_time(reminder_time):
            print("Invalid time! Example: 08:30")
            return

        conn = database.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO medicine_schedule
        (medicine_id, reminder_time)
        VALUES (?, ?)
        """, (medicine_id, reminder_time))

        conn.commit()
        conn.close()

        print("Reminder saved successfully!")

    except ValueError:
        print("Please enter a valid medicine ID.")

    except Exception as error:
        print("Error:", error)


# --------------------------------
# 3. View All Reminders
# --------------------------------

def view_reminders():

    print("\n===== MEDICINE REMINDERS =====")

    conn = database.get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        medicine_schedule.schedule_id,
        medicines.medicine_name,
        medicines.dosage,
        medicine_schedule.reminder_time
    FROM medicine_schedule
    INNER JOIN medicines
    ON medicine_schedule.medicine_id = medicines.medicine_id
    ORDER BY medicine_schedule.reminder_time
    """)

    reminders = cursor.fetchall()
    conn.close()

    if not reminders:
        print("No reminders available.")
        return

    for reminder in reminders:

        print("\nReminder ID:", reminder[0])
        print("Medicine:", reminder[1])
        print("Dosage:", reminder[2])
        print("Time:", reminder[3])
        print("-------------------------")


# --------------------------------
# 4. Delete Reminder
# --------------------------------

def delete_reminder():

    print("\n===== DELETE REMINDER =====")

    try:
        schedule_id = int(input("Enter Reminder ID: "))

        conn = database.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        DELETE FROM medicine_schedule
        WHERE schedule_id = ?
        """, (schedule_id,))

        deleted = cursor.rowcount

        conn.commit()
        conn.close()

        if deleted:
            print("Reminder deleted successfully!")
        else:
            print("Reminder ID not found!")

    except ValueError:
        print("Enter a valid reminder ID.")

    except Exception as error:
        print("Error:", error)


# --------------------------------
# 5. Reminder Menu
# --------------------------------

def reminder_menu():

    database.create_tables()

    while True:

        print("\n===== REMINDER MANAGEMENT =====")

        print("1. Add Reminder")
        print("2. View Reminders")
        print("3. Delete Reminder")
        print("4. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_reminder()

        elif choice == "2":
            view_reminders()

        elif choice == "3":
            delete_reminder()

        elif choice == "4":
            break

        else:
            print("Invalid choice!")


# --------------------------------
# 6. Run Program
# --------------------------------

if __name__ == "__main__":
    reminder_menu()