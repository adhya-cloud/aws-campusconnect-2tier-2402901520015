import os
import uuid
from pathlib import Path

import mysql.connector
from flask import Flask, abort, flash, redirect, render_template, request, send_from_directory, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.getenv("APP_SECRET", "change-this-before-production")
PHOTO_DIR = Path(os.getenv("PHOTO_DIR", "/mnt/efs/photos"))
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}
schema_ready = False


def db_connection():
    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        user=os.getenv("DB_USER", "admin"),
        password=os.environ["DB_PASSWORD"],
        database=os.getenv("DB_NAME", "studentdb"),
        port=int(os.getenv("DB_PORT", "3306")),
        connection_timeout=5,
    )


def ensure_schema():
    with db_connection() as conn:
        cur = conn.cursor()
        cur.execute("""CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id VARCHAR(30) NOT NULL UNIQUE,
            full_name VARCHAR(120) NOT NULL,
            email VARCHAR(190) NOT NULL,
            course VARCHAR(120) NOT NULL DEFAULT '',
            photo_filename VARCHAR(255) NULL,
            created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
        cur.close()


@app.before_request
def prepare_database():
    global schema_ready
    if not schema_ready:
        ensure_schema()
        schema_ready = True


@app.get("/")
def index():
    query = request.args.get("q", "").strip()
    try:
        with db_connection() as conn:
            cur = conn.cursor(dictionary=True)
            if query:
                pattern = f"%{query}%"
                cur.execute("SELECT * FROM students WHERE full_name LIKE %s OR student_id LIKE %s OR course LIKE %s ORDER BY full_name", (pattern, pattern, pattern))
            else:
                cur.execute("SELECT * FROM students ORDER BY full_name")
            students = cur.fetchall()
            cur.close()
        return render_template("index.html", students=students, query=query, db_ok=True, photo_ok=PHOTO_DIR.is_dir())
    except mysql.connector.Error:
        app.logger.exception("Database query failed")
        return render_template("index.html", students=[], query=query, db_ok=False, photo_ok=PHOTO_DIR.is_dir()), 503


@app.post("/students")
def add_student():
    student_id = request.form.get("student_id", "").strip()
    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip()
    course = request.form.get("course", "").strip()
    photo = request.files.get("photo")
    if not all((student_id, full_name, email)):
        flash("Student ID, name and email are required.", "error")
        return redirect(url_for("index"))
    photo_filename = None
    if photo and photo.filename:
        safe_name = secure_filename(photo.filename)
        extension = safe_name.rsplit(".", 1)[-1].lower() if "." in safe_name else ""
        if extension not in ALLOWED_EXTENSIONS:
            flash("Use a JPG, PNG, GIF or WebP photo.", "error")
            return redirect(url_for("index"))
        PHOTO_DIR.mkdir(parents=True, exist_ok=True)
        photo_filename = f"{uuid.uuid4().hex}.{extension}"
        photo.save(PHOTO_DIR / photo_filename)
    try:
        with db_connection() as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO students (student_id, full_name, email, course, photo_filename) VALUES (%s, %s, %s, %s, %s)", (student_id, full_name, email, course, photo_filename))
            conn.commit()
            cur.close()
        flash("Student added.", "success")
    except mysql.connector.IntegrityError:
        if photo_filename:
            (PHOTO_DIR / photo_filename).unlink(missing_ok=True)
        flash("That student ID is already in use.", "error")
    except mysql.connector.Error:
        app.logger.exception("Student insert failed")
        if photo_filename:
            (PHOTO_DIR / photo_filename).unlink(missing_ok=True)
        flash("Could not save the student. Check the database connection.", "error")
    return redirect(url_for("index"))


@app.get("/photos/<path:filename>")
def photo(filename):
    if Path(filename).name != filename:
        abort(404)
    return send_from_directory(PHOTO_DIR, filename)


@app.get("/health")
def health():
    try:
        with db_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        return {"database": "connected", "efs": "mounted" if PHOTO_DIR.is_dir() else "missing"}, 200
    except mysql.connector.Error:
        app.logger.exception("Health check database failure")
        return {"database": "disconnected", "efs": "mounted" if PHOTO_DIR.is_dir() else "missing"}, 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")))
