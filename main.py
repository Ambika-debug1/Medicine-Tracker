
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "medicine.db"

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS medicines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    dosage TEXT NOT NULL,
    reminder_time TEXT NOT NULL,
    start_date TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS medicine_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicine_id INTEGER,
    name TEXT NOT NULL,
    dosage TEXT NOT NULL,
    reminder_time TEXT NOT NULL,
    start_date TEXT NOT NULL,
    status TEXT NOT NULL,
    deleted_at TEXT
)
""")

# Keep history in sync with medicines that existed before this version.
cursor.execute("""
INSERT INTO medicine_history
(medicine_id, name, dosage, reminder_time, start_date, status)
SELECT m.id, m.name, m.dosage, m.reminder_time, m.start_date, 'Active'
FROM medicines AS m
WHERE NOT EXISTS (
    SELECT 1 FROM medicine_history AS h
    WHERE h.medicine_id = m.id AND h.status = 'Active'
)
""")
conn.commit()

root = tk.Tk()
root.title("Medicine Reminder System")
root.geometry("620x500")
root.configure(bg="#F2F6FC")

def valid_time(value):
    try:
        datetime.strptime(value, "%H:%M")
        return True
    except ValueError:
        return False

def valid_date(value):
    try:
        datetime.strptime(value, "%d-%m-%Y")
        return True
    except ValueError:
        return False

def add_medicine():
    form = tk.Toplevel(root)
    form.title("Add Medicine")
    form.geometry("400x410")
    form.configure(bg="#F2F6FC")
    form.transient(root)

    tk.Label(form, text="Add New Medicine", font=("Arial", 18, "bold"),
             bg="#F2F6FC", fg="#183153").pack(pady=18)

    fields = [
        ("Medicine Name", "name"),
        ("Dosage (as prescribed)", "dosage"),
        ("Reminder Time (24-hour HH:MM)", "time"),
        ("Start Date (DD-MM-YYYY)", "date"),
    ]
    entries = {}
    for label, key in fields:
        tk.Label(form, text=label, bg="#F2F6FC").pack()
        entry = tk.Entry(form, width=32)
        entry.pack(pady=5)
        entries[key] = entry

    def save():
        name = entries["name"].get().strip()
        dosage = entries["dosage"].get().strip()
        time_value = entries["time"].get().strip()
        date_value = entries["date"].get().strip()

        if not all([name, dosage, time_value, date_value]):
            messagebox.showwarning("Missing details", "Please fill all fields.", parent=form)
            return
        if not valid_time(time_value):
            messagebox.showwarning("Invalid time", "Enter time in 24-hour HH:MM format, e.g. 08:30.", parent=form)
            return
        if not valid_date(date_value):
            messagebox.showwarning("Invalid date", "Enter date as DD-MM-YYYY, e.g. 08-12-2026.", parent=form)
            return

        try:
            cursor.execute(
                "INSERT INTO medicines (name, dosage, reminder_time, start_date) VALUES (?, ?, ?, ?)",
                (name, dosage, time_value, date_value)
            )
            medicine_id = cursor.lastrowid
            cursor.execute("""
                INSERT INTO medicine_history
                (medicine_id, name, dosage, reminder_time, start_date, status, deleted_at)
                VALUES (?, ?, ?, ?, ?, 'Active', NULL)
            """, (medicine_id, name, dosage, time_value, date_value))
            conn.commit()
            messagebox.showinfo("Saved", "Medicine saved. A daily reminder is scheduled from the start date.", parent=form)
            form.destroy()
        except sqlite3.Error as error:
            conn.rollback()
            messagebox.showerror("Database error", str(error), parent=form)

    tk.Button(form, text="Save Medicine", command=save, bg="#219653", fg="white",
              font=("Arial", 11, "bold"), width=22).pack(pady=18)

def view_medicines():
    win = tk.Toplevel(root)
    win.title("View Medicines")
    win.geometry("780x430")
    win.configure(bg="#F2F6FC")

    tk.Label(win, text="Saved Medicines", font=("Arial", 20, "bold"),
             bg="#F2F6FC", fg="#183153").pack(pady=12)

    frame = tk.Frame(win, bg="#F2F6FC")
    frame.pack(fill="both", expand=True, padx=12, pady=8)

    columns = ("ID", "Name", "Dosage", "Time", "Start Date")
    table = ttk.Treeview(frame, columns=columns, show="headings", height=11)
    for col in columns:
        table.heading(col, text=col)
        table.column(col, width=135, anchor="center")
    scroll = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    table.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    def refresh():
        for item in table.get_children():
            table.delete(item)
        cursor.execute("SELECT id, name, dosage, reminder_time, start_date FROM medicines ORDER BY id DESC")
        for row in cursor.fetchall():
            table.insert("", "end", values=row)

    def delete_selected():
        selected = table.selection()
        if not selected:
            messagebox.showwarning("Select medicine", "Please select a medicine first.", parent=win)
            return
        row = table.item(selected[0])["values"]
        medicine_id = int(row[0])
        if not messagebox.askyesno("Confirm delete", f"Move {row[1]} to history as Deleted?", parent=win):
            return
        try:
            cursor.execute("""
                UPDATE medicine_history
                SET status = 'Deleted', deleted_at = ?
                WHERE medicine_id = ? AND status = 'Active'
            """, (datetime.now().strftime("%d-%m-%Y %H:%M"), medicine_id))
            cursor.execute("DELETE FROM medicines WHERE id = ?", (medicine_id,))
            conn.commit()
            refresh()
            messagebox.showinfo("Deleted", "Medicine removed from active list and kept in history.", parent=win)
        except sqlite3.Error as error:
            conn.rollback()
            messagebox.showerror("Database error", str(error), parent=win)

    tk.Button(win, text="Delete Selected Medicine", command=delete_selected,
              bg="#C0392B", fg="white", font=("Arial", 11, "bold")).pack(pady=10)
    refresh()

def medicine_history():
    win = tk.Toplevel(root)
    win.title("Medicine History")
    win.geometry("900x430")
    win.configure(bg="#F2F6FC")

    tk.Label(win, text="Medicine History", font=("Arial", 20, "bold"),
             bg="#F2F6FC", fg="#183153").pack(pady=12)

    frame = tk.Frame(win, bg="#F2F6FC")
    frame.pack(fill="both", expand=True, padx=12, pady=8)

    columns = ("ID", "Name", "Dosage", "Time", "Start Date", "Status", "Deleted At")
    table = ttk.Treeview(frame, columns=columns, show="headings", height=12)
    widths = (55, 140, 125, 85, 110, 90, 145)
    for col, width in zip(columns, widths):
        table.heading(col, text=col)
        table.column(col, width=width, anchor="center")
    scroll = ttk.Scrollbar(frame, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scroll.set)
    table.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    cursor.execute("""
        SELECT medicine_id, name, dosage, reminder_time, start_date, status,
               COALESCE(deleted_at, '-')
        FROM medicine_history
        ORDER BY id DESC
    """)
    records = cursor.fetchall()
    for row in records:
        table.insert("", "end", values=row)

    if not records:
        tk.Label(win, text="No medicine history available.", bg="#F2F6FC").pack(pady=6)

def close_app():
    conn.close()
    root.destroy()

tk.Label(root, text="Medicine Reminder System", font=("Arial", 23, "bold"),
         bg="#F2F6FC", fg="#183153").pack(pady=34)
tk.Label(root, text="Manage your medicine schedule easily!",
         font=("Arial", 12), bg="#F2F6FC").pack(pady=8)

for label, command, color in [
    ("Add Medicine", add_medicine, "#219653"),
    ("View Medicines", view_medicines, "#2878C8"),
    ("Medicine History", medicine_history, "#8055A5"),
]:
    tk.Button(root, text=label, font=("Arial", 14), width=24,
              bg=color, fg="white", command=command).pack(pady=14)

root.protocol("WM_DELETE_WINDOW", close_app)
root.mainloop()
