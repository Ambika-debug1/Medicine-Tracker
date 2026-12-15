
from flask import Flask, render_template, request, redirect, url_for, flash,session 
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
import database
from datetime import date,datetime
from functools import wraps
import os
def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view
app = Flask(__name__)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=True
)
app.secret_key = os.environ.get("SECRET_KEY","dev-secret-key-change-later")
csrf=CSRFProtect(app)
bcrypt=Bcrypt(app)
database.create_tables()


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.")
    return redirect(url_for("login"))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        conn = database.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT user_id FROM users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            conn.close()
            flash("Email already registered!")
            return redirect(url_for("signup"))

        password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

        cursor.execute("""
            INSERT INTO users (username, email, password_hash)
            VALUES (%s, %s, %s)
        """, (username, email, password_hash))

        conn.commit()
        conn.close()

        flash("Account created successfully! Please login.")
        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = database.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT user_id, username, password_hash FROM users WHERE email = %s",
            (email,)
        )

        user = cursor.fetchone()
        conn.close()

        if user and bcrypt.check_password_hash(user[2], password):
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect(url_for("home"))

        flash("Invalid email or password!")

    return render_template("login.html")
@app.route("/")
@login_required
def home():
    medicines = database.get_all_medicines(session["user_id"])

    total_medicines = len(medicines)
    total_stock = sum(m[6] for m in medicines)

    conn = database.get_connection()
    cursor = conn.cursor()

    today_date = date.today().isoformat()

    cursor.execute("""
        SELECT COUNT(*) 
        FROM medicine_schedule 
        WHERE medicine_id IN(
            SELECT medicine_id 
                   FROM medicines WHERE user_id=%s)
    """,(session["user_id"],))
    total_reminders = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM medicine_history
        WHERE scheduled_time LIKE %s
        AND status = 'Taken'
        AND medicine_id IN(SELECT medicine_id FROM medicines WHERE user_id=%s)
    """, (today_date + "%",session["user_id"]))
    taken_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM medicine_history
        WHERE scheduled_time LIKE %s
        AND status = 'Missed'
                   AND medicine_id IN(SELECT medicine_id FROM medicines WHERE user_id=%s)
    """, (today_date + "%",session["user_id"]))
    missed_count = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        medicines=medicines,
        total_medicines=total_medicines,
        total_stock=total_stock,
        total_reminders=total_reminders,
        taken_count=taken_count,
        missed_count=missed_count,
        today=date.today().strftime("%d-%m-%Y")
    )

@app.route("/add", methods=["GET", "POST"])
@login_required
def add_medicine():
    if request.method == "POST":
        name = request.form["name"]
        dosage = request.form["dosage"]
        frequency = request.form["frequency"]
        start_date = request.form["start_date"]
        end_date = request.form.get("end_date") or None
        stock = int(request.form["stock"])

        database.add_medicine(
            name, dosage, frequency,
            start_date, end_date, stock,session["user_id"]
        )

        return redirect(url_for("home"))

    return render_template("add_medicine.html")
@app.route("/delete/<int:medicine_id>", methods=["POST"])
@login_required
def delete_medicine(medicine_id):
    database.delete_medicine(medicine_id,session["user_id"])
    return redirect(url_for("home"))
@app.route("/search")
@login_required
def search_medicine():
    name = request.args.get("name", "").strip()

    medicines = database.search_medicine(name,session["user_id"]) if name else []

    return render_template(
        "search_medicine.html",
        medicines=medicines,
        name=name
    )
@app.route("/update/<int:medicine_id>", methods=["GET", "POST"])
@login_required
def update_medicine(medicine_id):

    medicines = database.get_all_medicines(session["user_id"])

    medicine = next(
        (m for m in medicines if m[0] == medicine_id),
        None
    )

    if medicine is None:
        return "Medicine not found", 404

    if request.method == "POST":
        name = request.form["name"]
        dosage = request.form["dosage"]
        frequency = request.form["frequency"]
        start_date = request.form["start_date"]
        end_date = request.form.get("end_date") or None
        stock = int(request.form["stock"])

        database.update_medicine(
            medicine_id,
            name,
            dosage,
            frequency,
            start_date,
            end_date,
            stock,
            session["user_id"]
        )

        return redirect(url_for("home"))

    return render_template(
        "update_medicine.html",
        medicine=medicine
    )
@app.route("/reminders", methods=["GET", "POST"])
@login_required
def reminders():

    user_id = session["user_id"]
    medicines = database.get_all_medicines(user_id)

    if request.method == "POST":
        medicine_id = request.form["medicine_id"]
        reminder_time = request.form["reminder_time"]

        conn = database.get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT medicine_id FROM medicines
            WHERE medicine_id = %s AND user_id = %s
        """, (medicine_id, user_id))

        if cursor.fetchone() is None:
            conn.close()
            return "Medicine not found", 404

        cursor.execute("""
            INSERT INTO medicine_schedule
            (medicine_id, reminder_time)
            VALUES (%s, %s)
        """, (medicine_id, reminder_time))

        conn.commit()
        conn.close()

        return redirect(url_for("reminders"))

    conn = database.get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT medicine_schedule.schedule_id,
               medicines.medicine_name,
               medicines.dosage,
               medicine_schedule.reminder_time
        FROM medicine_schedule
        INNER JOIN medicines
        ON medicine_schedule.medicine_id = medicines.medicine_id
        WHERE medicines.user_id = %s
        ORDER BY medicine_schedule.reminder_time
    """, (user_id,))

    reminder_list = cursor.fetchall()
    conn.close()

    return render_template(
        "reminders.html",
        medicines=medicines,
        reminders=reminder_list
    )
@app.route("/delete_reminder/<int:schedule_id>", methods=["POST"])
@login_required
def delete_reminder(schedule_id):
    conn = database.get_connection()
    cursor = conn.cursor()

    cursor.execute("""DELETE FROM medicine_schedule WHERE schedule_id = %s
        AND medicine_id IN( 
        SELECT medicine_id FROM medicines WHERE user_id=%s
        )""",
        (schedule_id,session["user_id"])
    )

    conn.commit()
    conn.close()

    return redirect(url_for("reminders"))
@app.route("/history")
@login_required
def medicine_history():
    conn = database.get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT history_id, medicine_id, scheduled_time, status, taken_at
        FROM medicine_history
                   WHERE medicine_id IN(
                   SELECT medicine_id FROM medicines
                   WHERE user_id=%s)
        ORDER BY scheduled_time DESC
    """,(session["user_id"],))

    history = cursor.fetchall()
    conn.close()

    return render_template("history.html", history=history)
@app.route("/mark_medicine/<int:schedule_id>/<status>", methods=["POST"])
@login_required
def mark_medicine(schedule_id, status):

    if status not in ["Taken", "Missed"]:
        return "Invalid status", 400

    conn = database.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT medicine_schedule.medicine_id,
           medicine_schedule.reminder_time
    FROM medicine_schedule
    INNER JOIN medicines
    ON medicine_schedule.medicine_id = medicines.medicine_id
    WHERE medicine_schedule.schedule_id = %s
    AND medicines.user_id = %s
""", (schedule_id, session["user_id"]))
    
    reminder = cursor.fetchone()

    if reminder is None:
        conn.close()
        return "Reminder not found", 404

    medicine_id, reminder_time = reminder
    scheduled_time = date.today().isoformat() + " " + reminder_time
    taken_at = datetime.now().isoformat() if status == "Taken" else None

    cursor.execute("""
        INSERT INTO medicine_history
        (medicine_id, schedule_id, scheduled_time,
                    status, taken_at)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (schedule_id,
     scheduled_time)
        WHERE schedule_id IS NOT NULL
        DO NOTHING
    """, (medicine_id, schedule_id, scheduled_time, status, taken_at))

    conn.commit()
    conn.close()

    return redirect(url_for("medicine_history"))
if __name__ == "__main__":
    app.run(debug=True)