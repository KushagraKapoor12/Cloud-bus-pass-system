from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# -------------------------
# Initialize Database
# -------------------------
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            password TEXT
        )
    """)

    # Bus Pass table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bus_pass (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT,
            route TEXT,
            duration TEXT,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

# -------------------------
# Home Route
# -------------------------
@app.route("/")
def home():
    return render_template("index.html")


# -------------------------
# Register Route
# -------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, password)
        )
        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# -------------------------
# Login Route
# -------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )
        user = cursor.fetchone()
        conn.close()

        if user:
            return render_template("dashboard.html", name=user[1], email=user[2])
        else:
            return "Invalid Credentials"

    return render_template("login.html")


# -------------------------
# Apply Bus Pass Route
# -------------------------
@app.route("/apply", methods=["GET", "POST"])
def apply_pass():
    if request.method == "POST":
        email = request.form["email"]
        route = request.form["route"]
        duration = request.form["duration"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO bus_pass (user_email, route, duration, status) VALUES (?, ?, ?, ?)",
            (email, route, duration, "Pending")
        )
        conn.commit()
        conn.close()

        return redirect("/status?email=" + email)

    return render_template("apply.html")


# -------------------------
# View Status Route
# -------------------------
@app.route("/status")
def view_status():
    email = request.args.get("email")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute(
        "SELECT route, duration, status FROM bus_pass WHERE user_email=?",
        (email,)
    )
    applications = cursor.fetchall()
    conn.close()

    return render_template("status.html", applications=applications, email=email)


# -------------------------
# Admin Dashboard Route
# -------------------------
@app.route("/admin")
def admin_panel():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT id, user_email, route, duration, status FROM bus_pass")
    applications = cursor.fetchall()

    # Statistics
    cursor.execute("SELECT COUNT(*) FROM bus_pass")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM bus_pass WHERE status='Approved'")
    approved = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM bus_pass WHERE status='Pending'")
    pending = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM bus_pass WHERE status='Rejected'")
    rejected = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "admin.html",
        applications=applications,
        total=total,
        approved=approved,
        pending=pending,
        rejected=rejected
    )


# -------------------------
# Approve Route
# -------------------------
@app.route("/approve/<int:id>")
def approve(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE bus_pass SET status='Approved' WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/admin")


# -------------------------
# Reject Route
# -------------------------
@app.route("/reject/<int:id>")
def reject(id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("UPDATE bus_pass SET status='Rejected' WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/admin")


# -------------------------
# Run Server
# -------------------------
if __name__ == "__main__":
    app.run(debug=True)
