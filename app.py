import os, sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-deployment")
DB_PATH = os.environ.get("DATABASE_PATH", "bloodbridge.db")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'Donor'
        );
        CREATE TABLE IF NOT EXISTS requests(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient TEXT NOT NULL, blood_group TEXT NOT NULL,
            units INTEGER NOT NULL, hospital TEXT NOT NULL,
            phone TEXT NOT NULL, urgency TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS inventory(
            blood_group TEXT PRIMARY KEY, units INTEGER NOT NULL DEFAULT 0
        );
        """)
        for group, units in [("A+",12),("A-",4),("B+",9),("B-",3),("AB+",5),("AB-",2),("O+",15),("O-",4)]:
            con.execute("INSERT OR IGNORE INTO inventory VALUES (?,?)", (group, units))

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "info")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return redirect(url_for("dashboard" if "user_id" in session else "login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "Donor")
        if not name or not email or len(password) < 8:
            flash("Enter all details. Password must contain at least 8 characters.", "error")
        elif role not in ("Donor", "Recipient", "Administrator"):
            flash("Choose a valid account type.", "error")
        else:
            try:
                with db() as con:
                    con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                                (name, email, generate_password_hash(password), role))
                flash("Account created. Please log in.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("That email is already registered.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    with db() as con:
        total_donors = con.execute("SELECT COUNT(*) FROM users WHERE role='Donor'").fetchone()[0]
        total_requests = con.execute("SELECT COUNT(*) FROM requests").fetchone()[0]
        pending = con.execute("SELECT COUNT(*) FROM requests WHERE status='Pending'").fetchone()[0]
        inventory = con.execute("SELECT * FROM inventory ORDER BY blood_group").fetchall()
        recent = con.execute("SELECT * FROM requests ORDER BY id DESC LIMIT 5").fetchall()
    return render_template("dashboard.html", donors=total_donors, total=total_requests,
                           pending=pending, inventory=inventory, recent=recent)

@app.route("/requests", methods=["GET", "POST"])
@login_required
def blood_requests():
    if request.method == "POST":
        values = [request.form.get(k, "").strip() for k in
                  ("patient", "blood_group", "units", "hospital", "phone", "urgency")]
        patient, group, units, hospital, phone, urgency = values
        try:
            units = int(units)
            if (not patient or not hospital or not phone or
                group not in ("A+","A-","B+","B-","AB+","AB-","O+","O-") or
                units < 1 or urgency not in ("Normal","Urgent","Emergency")):
                raise ValueError()
            with db() as con:
                con.execute("""INSERT INTO requests(patient,blood_group,units,hospital,phone,urgency)
                               VALUES(?,?,?,?,?,?)""", (patient,group,units,hospital,phone,urgency))
            flash("Blood request submitted successfully.", "success")
            return redirect(url_for("blood_requests"))
        except (ValueError, TypeError):
            flash("Please check the request details.", "error")
    with db() as con:
        rows = con.execute("SELECT * FROM requests ORDER BY id DESC").fetchall()
    return render_template("requests.html", requests=rows)

@app.route("/inventory", methods=["GET", "POST"])
@login_required
def inventory():
    if request.method == "POST":
        if session.get("role") != "Administrator":
            flash("Only administrators can update inventory.", "error")
            return redirect(url_for("inventory"))
        group = request.form.get("blood_group")
        try:
            units = max(0, int(request.form.get("units", "0")))
            with db() as con:
                con.execute("UPDATE inventory SET units=? WHERE blood_group=?", (units, group))
            flash("Inventory updated.", "success")
        except ValueError:
            flash("Enter a valid number of units.", "error")
        return redirect(url_for("inventory"))
    with db() as con:
        rows = con.execute("SELECT * FROM inventory ORDER BY blood_group").fetchall()
    return render_template("inventory.html", inventory=rows)

@app.route("/donors")
@login_required
def donors():
    with db() as con:
        rows = con.execute("SELECT name,email FROM users WHERE role='Donor' ORDER BY name").fetchall()
    return render_template("donors.html", donors=rows)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
