import os
import sqlite3
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, url_for
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app, path="/metrics")

BASE_DIR = Path(__file__).resolve().parent
DATABASE = Path(os.getenv("DATABASE_PATH", BASE_DIR / "students.db"))


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with get_db() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                course TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                year INTEGER NOT NULL
            )
            """
        )


def serialize_student(row):
    return dict(row) if row else None


def parse_student_payload():
    data = request.get_json(silent=True) or request.form
    name = str(data.get("name", "")).strip()
    course = str(data.get("course", "")).strip()
    email = str(data.get("email", "")).strip()
    year = str(data.get("year", "")).strip()

    if not name or not course or not email or not year:
        return None, jsonify(error="name, course, email and year are required"), 400
    try:
        year_number = int(year)
    except (TypeError, ValueError):
        return None, jsonify(error="year must be a number"), 400
    if year_number < 1 or year_number > 8:
        return None, jsonify(error="year must be between 1 and 8"), 400
    return {"name": name, "course": course, "email": email, "year": year_number}, None, None


initialize_database()

@app.get("/")
def home():
    search = request.args.get("q", "").strip()
    with get_db() as connection:
        if search:
            students = connection.execute(
                "SELECT * FROM students WHERE name LIKE ? OR course LIKE ? OR email LIKE ? ORDER BY id DESC",
                (f"%{search}%", f"%{search}%", f"%{search}%"),
            ).fetchall()
        else:
            students = connection.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
        total = connection.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        courses = connection.execute(
            "SELECT COUNT(DISTINCT course) FROM students"
        ).fetchone()[0]
    return render_template(
        "index.html",
        students=[serialize_student(row) for row in students],
        total=total,
        courses=courses,
        search=search,
    )

@app.get("/health")
def health():
    try:
        with get_db() as connection:
            connection.execute("SELECT 1").fetchone()
        return jsonify(status="healthy", service="student-management", database="connected"), 200
    except sqlite3.Error:
        return jsonify(status="unhealthy", service="student-management", database="disconnected"), 503

@app.get("/students")
def list_students():
    search = request.args.get("q", "").strip()
    with get_db() as connection:
        if search:
            rows = connection.execute(
                "SELECT * FROM students WHERE name LIKE ? OR course LIKE ? OR email LIKE ? ORDER BY id DESC",
                (f"%{search}%", f"%{search}%", f"%{search}%"),
            ).fetchall()
        else:
            rows = connection.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    return jsonify([serialize_student(row) for row in rows]), 200

@app.post("/students")
def add_student():
    payload, error_response, status = parse_student_payload()
    if error_response:
        return error_response, status
    try:
        with get_db() as connection:
            cursor = connection.execute(
                "INSERT INTO students (name, course, email, year) VALUES (?, ?, ?, ?)",
                (payload["name"], payload["course"], payload["email"], payload["year"]),
            )
            student = connection.execute(
                "SELECT * FROM students WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
    except sqlite3.IntegrityError:
        return jsonify(error="email already exists"), 409
    if request.is_json:
        return jsonify(serialize_student(student)), 201
    return redirect(url_for("home"))

@app.route("/students/<int:student_id>/edit", methods=["POST", "PUT"])
def edit_student(student_id):
    payload, error_response, status = parse_student_payload()
    if error_response:
        return error_response, status
    try:
        with get_db() as connection:
            cursor = connection.execute(
                "UPDATE students SET name=?, course=?, email=?, year=? WHERE id=?",
                (payload["name"], payload["course"], payload["email"], payload["year"], student_id),
            )
            student = connection.execute(
                "SELECT * FROM students WHERE id = ?", (student_id,)
            ).fetchone()
    except sqlite3.IntegrityError:
        return jsonify(error="email already exists"), 409
    if cursor.rowcount == 0:
        return jsonify(error="student not found"), 404
    if request.is_json:
        return jsonify(serialize_student(student)), 200
    return redirect(url_for("home"))

@app.route("/students/<int:student_id>/delete", methods=["POST", "DELETE"])
def delete_student(student_id):
    with get_db() as connection:
        cursor = connection.execute("DELETE FROM students WHERE id = ?", (student_id,))
    if request.is_json:
        if cursor.rowcount == 0:
            return jsonify(error="student not found"), 404
        return jsonify(deleted=True, id=student_id), 200
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
