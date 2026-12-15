import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date, datetime
import database


class MedicineDashboard:

    def __init__(self, root):
        self.root = root
        self.root.title("Smart Medicine Tracker")
        self.root.geometry("1150x720")
        self.root.minsize(950, 600)
        self.root.configure(bg="#F4F6F9")

        database.create_tables()

        self.create_header()
        self.create_sidebar()

        self.main_area = tk.Frame(
            self.root,
            bg="#F4F6F9"
        )
        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.show_dashboard()
        self.notified_reminders=set()
        self.active_reminder_popup=None
        self.check_reminders()

    # ================= HEADER =================

    def create_header(self):
        header = tk.Frame(
            self.root,
            bg="#263238",
            height=75
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Smart Medicine Tracker",
            font=("Arial", 22, "bold"),
            bg="#263238",
            fg="white"
        ).pack(side="left", padx=25, pady=18)

        tk.Label(
            header,
            text="Medicine Management System",
            font=("Arial", 11),
            bg="#263238",
            fg="#CFD8DC"
        ).pack(side="right", padx=25)

    # ================= SIDEBAR =================

    def create_sidebar(self):
        self.sidebar = tk.Frame(
            self.root,
            bg="#37474F",
            width=220
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="MAIN MENU",
            font=("Arial", 13, "bold"),
            bg="#37474F",
            fg="white"
        ).pack(pady=25)

        buttons = [
            ("Dashboard", self.show_dashboard),
            ("Add Medicine", self.add_medicine),
            ("View Medicines", self.view_medicines),
            ("Search Medicine", self.search_medicine),
            ("Update Medicine", self.update_medicine),
            ("Delete Medicine", self.delete_medicine),
            ("Add Reminder", self.add_reminder),
            ("View Reminders", self.view_reminders),
            ("view Medicine History",self.view_medicine_history)
        ]

        for text, command in buttons:
            tk.Button(
                self.sidebar,
                text=text,
                font=("Arial", 11),
                bg="#455A64",
                fg="white",
                activebackground="#607D8B",
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=18,
                pady=11,
                command=command
            ).pack(fill="x", padx=10, pady=4)

        tk.Button(
            self.sidebar,
            text="Exit",
            font=("Arial", 11, "bold"),
            bg="#C62828",
            fg="white",
            relief="flat",
            command=self.exit_application
        ).pack(side="bottom", fill="x", padx=10, pady=20)

    # ================= CLEAR SCREEN =================

    def clear_main_area(self):
        for widget in self.main_area.winfo_children():
            widget.destroy()

    # ================= DASHBOARD =================

    def show_dashboard(self):
        self.clear_main_area()

        medicines = database.get_all_medicines()
        total_medicines = len(medicines)
        total_stock = sum(m[6] for m in medicines)

        tk.Label(
            self.main_area,
            text="Dashboard Overview",
            font=("Arial", 23, "bold"),
            bg="#F4F6F9",
            fg="#263238"
        ).pack(anchor="w", padx=30, pady=30)

        cards_frame = tk.Frame(
            self.main_area,
            bg="#F4F6F9"
        )
        cards_frame.pack(fill="x", padx=20)

        self.create_card(
            cards_frame,
            "Total Medicines",
            total_medicines,
            "#1976D2"
        )

        self.create_card(
            cards_frame,
            "Total Stock",
            total_stock,
            "#2E7D32"
        )

        self.create_card(
            cards_frame,
            "Today's Date",
            date.today().strftime("%d-%m-%Y"),
            "#EF6C00"
        )

        tk.Label(
            self.main_area,
            text="Welcome to Smart Medicine Tracker!",
            font=("Arial", 17, "bold"),
            bg="#F4F6F9",
            fg="#37474F"
        ).pack(pady=50)

        tk.Label(
            self.main_area,
            text="Manage your medicines and reminders easily.",
            font=("Arial", 12),
            bg="#F4F6F9",
            fg="#607D8B"
        ).pack()

    def create_card(self, parent, title, value, color):
        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#E0E0E0",
            highlightthickness=1
        )
        card.pack(
            side="left",
            expand=True,
            fill="both",
            padx=10,
            ipady=15
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 12),
            bg="white",
            fg="#607D8B"
        ).pack(pady=10)

        tk.Label(
            card,
            text=str(value),
            font=("Arial", 22, "bold"),
            bg="white",
            fg=color
        ).pack(pady=10)

    # ================= ADD MEDICINE =================

    def add_medicine(self):
        self.clear_main_area()

        tk.Label(
            self.main_area,
            text="Add New Medicine",
            font=("Arial", 22, "bold"),
            bg="#F4F6F9"
        ).pack(pady=20)

        form = tk.Frame(self.main_area, bg="#F4F6F9")
        form.pack(pady=10)

        fields = [
            "Medicine Name",
            "Dosage",
            "Frequency",
            "Start Date (YYYY-MM-DD)",
            "End Date (YYYY-MM-DD)",
            "Stock"
        ]

        entries = {}

        for field in fields:
            
            row = tk.Frame(form, bg="#F4F6F9")
            row.pack(pady=8)

            tk.Label(
                row,
                text=field,
                width=30,
                anchor="w",
                font=("Arial", 12,"bold"),
                bg="#F4F6F9",
                fg="#263238"
            ).pack(side="left")

            entry = tk.Entry(
                row,
                width=30,
                font=("Arial", 12),
                bg="#FFFFFF",
                fg="#000000",
                insertbackground="#000000",
                relief="solid"
            )
            entry.pack(side="left")
            entries[field] = entry

        def save_medicine():
            try:
                name = entries["Medicine Name"].get().strip()
                dosage = entries["Dosage"].get().strip()
                frequency = entries["Frequency"].get().strip()
                start_date = entries["Start Date (YYYY-MM-DD)"].get().strip()
                end_date = entries["End Date (YYYY-MM-DD)"].get().strip()
                stock = int(entries["Stock"].get())

                if not name or not dosage or not frequency or not start_date:
                    messagebox.showerror(
                        "Error",
                        "Please fill all required fields."
                    )
                    return

                date.fromisoformat(start_date)

                if end_date:
                    date.fromisoformat(end_date)

                if end_date and end_date < start_date:
                    raise ValueError("End date cannot be before start date.")

                if stock < 0:
                    raise ValueError("Stock cannot be negative.")

                medicine_id = database.add_medicine(
                    name,
                    dosage,
                    frequency,
                    start_date,
                    end_date if end_date else None,
                    stock
                )

                messagebox.showinfo(
                    "Success",
                    f"Medicine added successfully!\nID: {medicine_id}"
                )
                self.show_dashboard()

            except ValueError as error:
                messagebox.showerror("Invalid Input", str(error))

            except Exception as error:
                messagebox.showerror("Error", str(error))

        tk.Button(
            self.main_area,
            text="Save Medicine",
            font=("Arial", 12, "bold"),
            bg="#1976D2",
            fg="white",
            padx=25,
            pady=10,
            command=save_medicine
        ).pack(pady=20)

    # ================= VIEW MEDICINES =================

    def view_medicines(self):
        self.clear_main_area()

        tk.Label(
            self.main_area,
            text="All Medicines",
            font=("Arial", 22, "bold"),
            bg="#F4F6F9"
        ).pack(pady=20)

        columns = (
            "ID", "Name", "Dosage",
            "Frequency", "Start Date",
            "End Date", "Stock"
        )

        tree = ttk.Treeview(
            self.main_area,
            columns=columns,
            show="headings"
        )

        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=105, anchor="center")

        tree.pack(fill="both", expand=True, padx=20, pady=20)

        for medicine in database.get_all_medicines():
            tree.insert("", "end", values=medicine)

    # ================= SEARCH MEDICINE =================
    def search_medicine(self):
        self.clear_main_area()

        tk.Label(
            self.main_area,
            text="Search Medicine",
            font=("Arial", 22, "bold"),
            bg="#F4F6F9",
            fg="#1E293B"
        ).pack(pady=20)

        search_entry = tk.Entry(
            self.main_area,
            font=("Arial", 13),
            width=30,
            bg="#FFFFFF",
            fg="#000000",
            insertbackground="#000000",
            relief="solid",
            bd=3,
            highlightthickness=2,
            highlightbackground="#1D4ED8",
            highlightcolor="#1D4ED8"
        )
        search_entry.pack(pady=10, ipady=10)
        print("SEARCh BOX CREATED")

        result_frame = tk.Frame(
            self.main_area,
            bg="#F4F6F9"
        )
        result_frame.pack(fill="both", expand=True, padx=20, pady=10)

        def search():
            for widget in result_frame.winfo_children():
                widget.destroy()

            name = search_entry.get().strip()

            if not name:
                messagebox.showwarning(
                    "Warning",
                    "Enter a medicine name."
                )
                return

            results = database.search_medicine(name)

            if not results:
                messagebox.showinfo("Result", "No medicine found.")
                return

            style = ttk.Style()
            style.configure(
                "Treeview",
                background="#FFFFFF",
                foreground="#000000",
                fieldbackground="#FFFFFF",
                rowheight=32,
                font=("Arial", 11)
            )
            style.configure(
                "Treeview.Heading",
                background="#DCE6F1",
                foreground="#1E293B",
                font=("Arial", 11, "bold")
            )

            columns = (
                "ID", "Name", "Dosage",
                "Frequency", "Start Date",
                "End Date", "Stock"
            )

            tree = ttk.Treeview(
                result_frame,
                columns=columns,
                show="headings"
            )

            for column in columns:
                tree.heading(column, text=column)
                tree.column(column, width=120, anchor="center")

            tree.pack(fill="both", expand=True)

            for medicine in results:
                tree.insert("", "end", values=medicine)
        print("SEARCH BUTTON CODE RUNNING")
        tk.Button(
            self.main_area,
            text="SEARCH MEDICINE",
            command=search,
            bg="#0D47A1",
            fg="#FFFFFF",
            activebackground="#002171",
            activeforeground="#FFFFFF",
            font=("Arial", 12, "bold"),
            padx=30,
            pady=12,
            relief="raised",
            bd=2,
            cursor="hand2"
        ).pack(pady=15)
    
    # ================= UPDATE MEDICINE =================

    def update_medicine(self):
        self.clear_main_area()

        medicine_id = simpledialog.askinteger(
            "Medicine ID",
            "Enter Medicine ID:",
            parent=self.root
        )

        if medicine_id is None:
            self.show_dashboard()
            return

        medicines = database.get_all_medicines()

        selected = next(
            (m for m in medicines if m[0] == medicine_id),
            None
        )

        if selected is None:
            messagebox.showerror("Error", "Medicine not found!")
            self.show_dashboard()
            return

        tk.Label(
            self.main_area,
            text="Update Medicine",
            font=("Arial", 22, "bold"),
            bg="#F4F6F9"
        ).pack(pady=20)

        fields = [
            "Medicine Name",
            "Dosage",
            "Frequency",
            "Start Date",
            "End Date",
            "Stock"
        ]

        entries = {}
        form = tk.Frame(self.main_area, bg="#F4F6F9")
        form.pack(pady=10)

        for index, field in enumerate(fields):
            row = tk.Frame(form, bg="#F4F6F9")
            row.pack(pady=7)

            tk.Label(
                row,
                text=field,
                width=22,
                anchor="w",
                bg="#F4F6F9"
            ).pack(side="left")

            entry = tk.Entry(row, width=30)
            entry.pack(side="left")

            value = selected[index + 1]
            entry.insert(0, "" if value is None else str(value))
            entries[field] = entry

        def save_update():
            try:
                name = entries["Medicine Name"].get().strip()
                dosage = entries["Dosage"].get().strip()
                frequency = entries["Frequency"].get().strip()
                start_date = entries["Start Date"].get().strip()
                end_date = entries["End Date"].get().strip()
                stock = int(entries["Stock"].get())

                if not name or not dosage or not frequency or not start_date:
                    raise ValueError("Required fields cannot be empty.")

                date.fromisoformat(start_date)

                if end_date:
                    date.fromisoformat(end_date)

                if end_date and end_date < start_date:
                    raise ValueError("End date cannot be before start date.")

                if stock < 0:
                    raise ValueError("Stock cannot be negative.")

                updated = database.update_medicine(
                    medicine_id,
                    name,
                    dosage,
                    frequency,
                    start_date,
                    end_date if end_date else None,
                    stock
                )

                if updated:
                    messagebox.showinfo(
                        "Success",
                        "Medicine updated successfully!"
                    )
                    self.show_dashboard()
                else:
                    messagebox.showerror("Error", "Medicine not found.")

            except ValueError as error:
                messagebox.showerror("Invalid Input", str(error))

            except Exception as error:
                messagebox.showerror("Error", str(error))

        tk.Button(
            self.main_area,
            text="Save Changes",
            command=save_update,
            bg="#2E7D32",
            fg="white",
            padx=20,
            pady=10
        ).pack(pady=20)

    # ================= DELETE MEDICINE =================

    def delete_medicine(self):
        medicine_id = simpledialog.askinteger(
            "Delete Medicine",
            "Enter Medicine ID:",
            parent=self.root
        )

        if medicine_id is None:
            return

        medicines = database.get_all_medicines()

        selected = next(
            (m for m in medicines if m[0] == medicine_id),
            None
        )

        if selected is None:
            messagebox.showerror("Error", "Medicine not found!")
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete {selected[1]}?"
        )

        if confirm:
            deleted = database.delete_medicine(medicine_id)

            if deleted:
                messagebox.showinfo(
                    "Success",
                    "Medicine deleted successfully!"
                )
                self.show_dashboard()

    # ================= ADD REMINDER =================

    def add_reminder(self):
        self.clear_main_area()

        tk.Label(
            self.main_area,
            text="Add Medicine Reminder",
            font=("Arial", 22, "bold"),
            bg="#F4F6F9"
        ).pack(pady=25)

        form = tk.Frame(self.main_area, bg="#F4F6F9")
        form.pack(pady=20)

        tk.Label(
            form,
            text="Medicine ID",
            font=("Arial", 12),
            bg="#F4F6F9"
        ).grid(row=0, column=0, padx=15, pady=12)

        medicine_entry = tk.Entry(form, width=25)
        medicine_entry.grid(row=0, column=1, pady=12)

        tk.Label(
            form,
            text="Reminder Time (HH:MM)",
            font=("Arial", 12),
            bg="#F4F6F9"
        ).grid(row=1, column=0, padx=15, pady=12)

        time_entry = tk.Entry(form, width=25)
        time_entry.grid(row=1, column=1, pady=12)

        def save_reminder():
            try:
                medicine_id = int(medicine_entry.get())
                reminder_time = time_entry.get().strip()

                datetime.strptime(reminder_time, "%H:%M")

                medicines = database.get_all_medicines()

                if not any(m[0] == medicine_id for m in medicines):
                    messagebox.showerror("Error", "Medicine ID not found!")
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

                messagebox.showinfo(
                    "Success",
                    "Reminder saved successfully!"
                )
                self.show_dashboard()

            except ValueError:
                messagebox.showerror(
                    "Invalid Input",
                    "Enter a valid medicine ID and time (HH:MM)."
                )

            except Exception as error:
                messagebox.showerror("Error", str(error))

        tk.Button(
            self.main_area,
            text="Save Reminder",
            command=save_reminder,
            bg="#1976D2",
            fg="white",
            padx=20,
            pady=10
        ).pack(pady=15)

    # ================= VIEW REMINDERS =================

    def view_reminders(self):
        self.clear_main_area()

        tk.Label(
            self.main_area,
            text="Medicine Reminders",
            font=("Arial", 22, "bold"),
            bg="#F4F6F9"
        ).pack(pady=20)

        columns = (
            "Reminder ID",
            "Medicine Name",
            "Dosage",
            "Reminder Time"
        )

        tree = ttk.Treeview(
            self.main_area,
            columns=columns,
            show="headings"
        )

        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=150, anchor="center")

        tree.pack(fill="both", expand=True, padx=20, pady=20)

        # Fetch reminders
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

        for item in reminders:
            tree.insert("", "end", values=item)

        # Mark reminder status
        def mark_status(status):

            selected_item = tree.selection()

            if not selected_item:
                messagebox.showwarning(
                    "Warning",
                    "Please select a reminder first."
                )
                return

            values = tree.item(selected_item[0], "values")
            schedule_id = int(values[0])

            self.save_reminder_status(
                schedule_id,
                status
            )

        # Delete selected reminder
        def delete_selected():

            selected_item = tree.selection()

            if not selected_item:
                messagebox.showwarning(
                    "Warning",
                    "Select a reminder first."
                )
                return

            values = tree.item(selected_item[0], "values")
            schedule_id = int(values[0])

            confirm = messagebox.askyesno(
                "Confirm",
                "Delete this reminder?"
            )

            if confirm:
                conn = database.get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    DELETE FROM medicine_schedule
                    WHERE schedule_id = ?
                """, (schedule_id,))

                conn.commit()
                conn.close()

                messagebox.showinfo(
                    "Success",
                    "Reminder deleted successfully!"
                )

                self.view_reminders()

        # Status buttons
        button_frame = tk.Frame(
            self.main_area,
            bg="#F4F6F9"
        )
        button_frame.pack(pady=10)

        tk.Button(
            button_frame,
            text="Mark as Taken",
            command=lambda: mark_status("Taken"),
            bg="#2E7D32",
            fg="white",
            padx=15,
            pady=8
        ).pack(side="left", padx=10)

        tk.Button(
            button_frame,
            text="Mark as Missed",
            command=lambda: mark_status("Missed"),
            bg="#C62828",
            fg="white",
            padx=15,
            pady=8
        ).pack(side="left", padx=10)

        tk.Button(
            button_frame,
            text="Delete Selected Reminder",
            command=delete_selected,
            bg="#455A64",
            fg="white",
            padx=15,
            pady=8
        ).pack(side="left", padx=10)
    # ================= VIEW MEDICINE HISTORY =================

    def view_medicine_history(self):
        self.clear_main_area()

        tk.Label(
            self.main_area,
            text="Medicine History",
            font=("Arial", 22, "bold"),
            bg="#F4F6F9"
        ).pack(pady=20)

        columns = (
            "History ID",
            "Medicine Name",
            "Dosage",
            "Scheduled Time",
            "Status",
            "Taken At"
        )

        tree = ttk.Treeview(
            self.main_area,
            columns=columns,
            show="headings"
        )

        for column in columns:
            tree.heading(column, text=column)
            tree.column(
                column,
                width=160,
                anchor="center"
            )

        tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        conn = database.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT
                    medicine_history.history_id,
                    medicines.medicine_name,
                    medicines.dosage,
                    medicine_history.scheduled_time,
                    medicine_history.status,
                    medicine_history.taken_at
                FROM medicine_history
                INNER JOIN medicines
                ON medicine_history.medicine_id =
                   medicines.medicine_id
                ORDER BY medicine_history.history_id DESC
            """)

            records = cursor.fetchall()

            for record in records:
                tree.insert(
                    "",
                    "end",
                    values=record
                )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            conn.close()
    def save_reminder_status(self, reminder_id, status):

        conn = database.get_connection()
        cursor = conn.cursor()

        try:
            # Get medicine ID and actual reminder time
            cursor.execute("""
                SELECT medicine_id, reminder_time
                FROM medicine_schedule
                WHERE schedule_id = ?
            """, (reminder_id,))

            reminder = cursor.fetchone()

            if reminder is None:
                messagebox.showerror(
                    "Error",
                    "Reminder not found!"
                )
                return

            medicine_id = reminder[0]
            reminder_time = reminder[1]

            today = date.today().isoformat()

            scheduled_time = today + " " + reminder_time

            taken_at = (
                datetime.now().isoformat()
                if status == "Taken"
                else None
            )

            # Save reminder status
            cursor.execute("""
                INSERT OR IGNORE INTO medicine_history
                (medicine_id, schedule_id, scheduled_time, status, taken_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                medicine_id,
                reminder_id,
                scheduled_time,
                status,
                taken_at
            ))

            conn.commit()

            if cursor.rowcount == 1:
                messagebox.showinfo(
                    "Success",
                    f"Medicine marked as {status}!"
                )
            else:
                messagebox.showwarning(
                    "Already Recorded",
                    "This reminder's status is already saved today."
                )

        except Exception as error:
            messagebox.showerror("Database Error", str(error))

        finally:
            conn.close()
    # ================= AUTOMATIC REMINDERS =================

    # ================= AUTOMATIC REMINDERS =================

    def check_reminders(self):

        current_time = datetime.now().strftime("%H:%M")
        today = date.today().isoformat()

        if self.active_reminder_popup is not None:
            if self.active_reminder_popup.winfo_exists():
                self.root.after(15000, self.check_reminders)
                return

            self.active_reminder_popup = None

        conn = database.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT
                    medicine_schedule.schedule_id,
                    medicines.medicine_name,
                    medicines.dosage,
                    medicine_schedule.reminder_time
                FROM medicine_schedule
                INNER JOIN medicines
                ON medicine_schedule.medicine_id =
                   medicines.medicine_id
                WHERE medicine_schedule.reminder_time <= ?
                AND NOT EXISTS (
                    SELECT 1
                    FROM medicine_history
                    WHERE medicine_history.schedule_id =
                          medicine_schedule.schedule_id
                    AND medicine_history.scheduled_time =
                        ? || ' ' || medicine_schedule.reminder_time
                )
                ORDER BY medicine_schedule.reminder_time
            """, (current_time, today))

            reminders = cursor.fetchall()

        finally:
            conn.close()

        for reminder in reminders:

            reminder_id = reminder[0]
            medicine_name = reminder[1]
            dosage = reminder[2]
            reminder_time = reminder[3]

            reminder_key = (today, reminder_id)

            if reminder_key in self.notified_reminders:
                continue

            self.notified_reminders.add(reminder_key)

            popup = tk.Toplevel(self.root)
            self.active_reminder_popup = popup

            popup.title("Medicine Reminder")
            popup.geometry("350x250")
            popup.resizable(False, False)

            tk.Label(
                popup,
                text="Time to take your medicine!",
                font=("Arial", 14, "bold")
            ).pack(pady=15)

            tk.Label(
                popup,
                text=f"Medicine: {medicine_name}\n"
                     f"Dosage: {dosage}\n"
                     f"Time: {reminder_time}",
                font=("Arial", 11)
            ).pack(pady=10)

            def handle_status(status, rid=reminder_id, win=popup):
                self.save_reminder_status(rid, status)
                self.notified_reminders.discard((today, rid))
                self.active_reminder_popup = None
                win.destroy()
                self.root.after(500, self.check_reminders)

            tk.Button(
                popup,
                text="Taken",
                bg="green",
                fg="white",
                command=lambda: handle_status("Taken")
            ).pack(pady=5)

            tk.Button(
                popup,
                text="Missed",
                bg="red",
                fg="white",
                command=lambda: handle_status("Missed")
            ).pack(pady=5)

            return

        self.root.after(15000, self.check_reminders)
    def exit_application(self):
        confirm = messagebox.askyesno(
            "Exit",
            "Are you sure you want to exit?"
        )

        if confirm:
            self.root.destroy()



# APPLICATION START

if __name__ == "__main__":
    root = tk.Tk()
    app = MedicineDashboard(root)
    root.mainloop()