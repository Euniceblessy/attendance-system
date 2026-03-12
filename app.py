from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import date

app = Flask(__name__)

def db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn


# LOGIN
@app.route('/')
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == "POST":

        username = request.form['username']
        password = request.form['password']

        conn = db()

        user = conn.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username,password)
        ).fetchone()

        if user:
            return redirect('/dashboard')

    return render_template("login.html")


# DASHBOARD
@app.route('/dashboard')
def dashboard():

    conn = db()

    present = conn.execute(
    "SELECT COUNT(*) FROM attendance WHERE status='Present'"
    ).fetchone()[0]

    absent = conn.execute(
    "SELECT COUNT(*) FROM attendance WHERE status='Absent'"
    ).fetchone()[0]

    students = conn.execute(
    "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    return render_template(
        "dashboard.html",
        present=present,
        absent=absent,
        students=students
    )


# ADD STUDENTS
@app.route('/students', methods=['GET','POST'])
def students():

    conn = db()

    if request.method == "POST":

        name = request.form['name']

        conn.execute(
        "INSERT INTO students(name) VALUES(?)",
        (name,)
        )

        conn.commit()

    data = conn.execute(
    "SELECT * FROM students"
    ).fetchall()

    return render_template("students.html", data=data)


# MARK ATTENDANCE
@app.route('/mark', methods=['GET','POST'])
def mark():

    conn = db()

    students = conn.execute(
    "SELECT * FROM students"
    ).fetchall()

    if request.method == "POST":

        today = date.today()

        for student in students:

            status = request.form.get(str(student["id"]))

            conn.execute(
            "INSERT INTO attendance(student_id,date,status) VALUES(?,?,?)",
            (student["id"],today,status)
            )

        conn.commit()

        return redirect('/records')

    return render_template("mark.html", students=students)


# VIEW RECORDS
@app.route('/records')
def records():

    conn = db()

    data = conn.execute("""
    SELECT students.name,attendance.date,attendance.status
    FROM attendance
    JOIN students
    ON students.id = attendance.student_id
    """).fetchall()

    return render_template("records.html", data=data)


# ATTENDANCE %
@app.route('/percentage')
def percentage():

    conn = db()

    data = conn.execute("""
    SELECT students.name,
    ROUND(
    100.0 * SUM(CASE WHEN attendance.status='Present' THEN 1 ELSE 0 END)
    / COUNT(attendance.id),2
    )
    FROM attendance
    JOIN students
    ON students.id = attendance.student_id
    GROUP BY students.id
    """).fetchall()

    return render_template("percentage.html", data=data)


if __name__ == "__main__":
    app.run()