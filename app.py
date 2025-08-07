import hashlib
import os
import sqlite3
from datetime import datetime

import pandas as pd
from flask import (Flask, flash, redirect, render_template, request, session,
                   url_for)
from werkzeug.utils import secure_filename

from resume_utils import (calculate_resume_score, extract_resume_text,
                          extract_skills, match_resume_to_jobs)

app = Flask(__name__)
app.secret_key = "your-secret-key"  # Replace this in production!
app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

DATABASE = "jobportal.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        user_type = request.form["user_type"]
        username = request.form["username"]
        email = request.form["email"]
        password = hashlib.sha256(request.form["password"].encode()).hexdigest()

        conn = get_db_connection()
        cur = conn.cursor()

        try:
            cur.execute(
                "INSERT INTO users (username, email, password, user_type) VALUES (?, ?, ?, ?)",
                (username, email, password, user_type),
            )
            conn.commit()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username or email already exists.", "danger")
        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = hashlib.sha256(request.form["password"].encode()).hexdigest()

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ? AND password = ?",
            (username, password),
        ).fetchone()
        conn.close()

        if user:
            session["username"] = user["username"]
            session["user_type"] = user["user_type"]
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid login credentials.", "danger")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    if session["user_type"] == "employer":
        jobs = conn.execute(
            "SELECT * FROM jobs WHERE posted_by = ?", (session["username"],)
        ).fetchall()
    else:
        jobs = conn.execute("SELECT * FROM jobs").fetchall()
    conn.close()

    return render_template("dashboard.html", jobs=jobs)


@app.route("/post-job", methods=["GET", "POST"])
def post_job():
    if "username" not in session or session["user_type"] != "employer":
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        skills = request.form["skills"]

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO jobs (title, description, skills, posted_by) VALUES (?, ?, ?, ?)",
            (title, description, skills, session["username"]),
        )
        conn.commit()
        conn.close()
        flash("Job posted successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template("post_job.html")


@app.route("/upload-resume", methods=["GET", "POST"])
def upload_resume():
    if "username" not in session or session["user_type"] != "user":
        return redirect(url_for("login"))

    if request.method == "POST":
        file = request.files["resume"]
        if file and file.filename.endswith(".pdf"):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            # Extract resume text and skills
            resume_text = extract_resume_text(filepath)
            extracted_skills = extract_skills(resume_text)

            # Fetch job postings from DB
            conn = get_db_connection()
            jobs = conn.execute("SELECT * FROM jobs").fetchall()
            conn.close()

            # Match resume with jobs
            job_matches = match_resume_to_jobs(extracted_skills, jobs)

            # Score resume
            score_data = calculate_resume_score(resume_text, extracted_skills)

            return render_template(
                "resume_results.html",
                extracted_skills=extracted_skills,
                score_data=score_data,
                job_matches=job_matches,
            )

        flash("Please upload a valid PDF file.", "danger")

    return render_template("upload_resume.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


def init_db():
    with get_db_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                user_type TEXT NOT NULL
            )
        """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                skills TEXT,
                posted_by TEXT NOT NULL,
                FOREIGN KEY(posted_by) REFERENCES users(username)
            )
        """
        )
        conn.commit()


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
