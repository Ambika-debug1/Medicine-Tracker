import database


# --------------------------------
# 1. Add New Medicine
# --------------------------------

def add_new_medicine():

    print("\n===== ADD NEW MEDICINE =====")

    name = input("Enter medicine name: ").strip()
    dosage = input("Enter dosage: ").strip()
    frequency = input("Enter frequency: ").strip()
    start_date = input("Enter start date (DD-MM-YYYY): ").strip()
    end_date = input("Enter end date (DD-MM-YYYY) or leave blank: ").strip()

    try:
        stock = int(input("Enter available stock: "))

        if not name or not dosage or not frequency or not start_date:
            print("Error: Please fill all required details!")
            return

        if stock < 0:
            print("Error: Stock cannot be negative!")
            return

        medicine_id = database.add_medicine(
            name,
            dosage,
            frequency,
            start_date,
            end_date if end_date else None,
            stock
        )

        print("\nMedicine added successfully!")
        print("Medicine ID:", medicine_id)

    except ValueError:
        print("Error: Stock must be a valid number!")

    except Exception as error:
        print("Error:", error)


# --------------------------------
# 2. View All Medicines
# --------------------------------

def view_medicines():

    print("\n===== ALL MEDICINES =====")

    medicines = database.get_all_medicines()

    if not medicines:
        print("No medicines available.")
        return

    for medicine in medicines:

        print("\nMedicine ID:", medicine[0])
        print("Name:", medicine[1])
        print("Dosage:", medicine[2])
        print("Frequency:", medicine[3])
        print("Start Date:", medicine[4])
        print("End Date:", medicine[5])
        print("Available Stock:", medicine[6])
        print("----------------------------")


# --------------------------------
# 3. Search Medicine
# --------------------------------

def search_medicine():

    print("\n===== SEARCH MEDICINE =====")

    name = input("Enter medicine name: ").strip()

    if not name:
        print("Please enter a medicine name.")
        return

    medicines = database.search_medicine(name)

    if medicines:

        for medicine in medicines:
            print("\nMedicine ID:", medicine[0])
            print("Name:", medicine[1])
            print("Dosage:", medicine[2])
            print("Frequency:", medicine[3])
            print("Stock:", medicine[6])

    else:
        print("Medicine not found!")


# --------------------------------
# 4. Update Medicine
# --------------------------------

def update_medicine():

    print("\n===== UPDATE MEDICINE =====")

    try:
        medicine_id = int(input("Enter Medicine ID: "))

        medicines = database.get_all_medicines()

        selected = None

        for medicine in medicines:
            if medicine[0] == medicine_id:
                selected = medicine
                break

        if selected is None:
            print("Medicine ID not found!")
            return

        print("Leave a field blank to keep its current value.")

        name = input("Enter new name: ").strip() or selected[1]
        dosage = input("Enter new dosage: ").strip() or selected[2]
        frequency = input("Enter new frequency: ").strip() or selected[3]
        start_date = input("Enter new start date: ").strip() or selected[4]
        end_date_input = input("Enter new end date: ").strip()

        if end_date_input:
            end_date = end_date_input
        else:
            end_date = selected[5]

        stock_input = input("Enter new stock: ").strip()

        if stock_input:
            stock = int(stock_input)
        else:
            stock = selected[6]

        if stock < 0:
            print("Stock cannot be negative!")
            return

        result = database.update_medicine(
            medicine_id,
            name,
            dosage,
            frequency,
            start_date,
            end_date,
            stock
        )

        if result:
            print("Medicine updated successfully!")
        else:
            print("Medicine could not be updated.")

    except ValueError:
        print("Please enter a valid number for ID and stock.")

    except Exception as error:
        print("Error:", error)


# --------------------------------
# 5. Delete Medicine
# --------------------------------

def delete_medicine():

    print("\n===== DELETE MEDICINE =====")

    try:
        medicine_id = int(input("Enter Medicine ID: "))

        confirm = input("Are you sure? (yes/no): ").strip().lower()

        if confirm != "yes":
            print("Delete operation cancelled.")
            return

        result = database.delete_medicine(medicine_id)

        if result:
            print("Medicine deleted successfully!")
        else:
            print("Medicine ID not found!")

    except ValueError:
        print("Please enter a valid medicine ID.")

    except Exception as error:
        print("Error:", error)


# --------------------------------
# 6. Main Menu
# --------------------------------

def medicine_menu():

    database.create_tables()

    while True:

        print("\n================================")
        print("       SMART MEDICINE TRACKER")
        print("================================")

        print("1. Add Medicine")
        print("2. View All Medicines")
        print("3. Search Medicine")
        print("4. Update Medicine")
        print("5. Delete Medicine")
        print("6. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_new_medicine()

        elif choice == "2":
            view_medicines()

        elif choice == "3":
            search_medicine()

        elif choice == "4":
            update_medicine()

        elif choice == "5":
            delete_medicine()

        elif choice == "6":
            print("Thank you for using Smart Medicine Tracker!")
            break

        else:
            print("Invalid choice! Please try again.")


# --------------------------------
# 7. Run Application
# --------------------------------

if __name__ == "__main__":
    medicine_menu()