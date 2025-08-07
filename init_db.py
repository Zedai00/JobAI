import hashlib
import os
import sqlite3

DB_NAME = "jobportal.db"


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def remove_existing_db():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        print("🗑️ Removed existing database:", DB_NAME)


def create_tables(cursor):
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            user_type TEXT NOT NULL CHECK(user_type IN ('user', 'employer'))
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            skills TEXT NOT NULL,
            posted_by INTEGER,
            FOREIGN KEY(posted_by) REFERENCES users(id)
        )
    """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            resume_path TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY(job_id) REFERENCES jobs(id),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """
    )
    print("📐 Tables created successfully.")


def seed_users(cursor):
    users = [
        # Employers
        ("techcorp_hr", "hr@techcorp.com", hash_password("hr@123"), "employer"),
        ("datasoft_admin", "admin@datasoft.io", hash_password("admin@456"), "employer"),
        # Job seekers
        ("john_doe", "john@example.com", hash_password("john123"), "user"),
        ("ayesha_k", "ayesha.k@gmail.com", hash_password("ayesha456"), "user"),
    ]

    cursor.executemany(
        """
        INSERT INTO users (username, email, password, user_type)
        VALUES (?, ?, ?, ?)
    """,
        users,
    )

    print("👥 Inserted sample employers and job seekers.")

    # Return employer IDs
    cursor.execute("SELECT id FROM users WHERE username = 'techcorp_hr'")
    techcorp_id = cursor.fetchone()[0]

    cursor.execute("SELECT id FROM users WHERE username = 'datasoft_admin'")
    datasoft_id = cursor.fetchone()[0]

    return techcorp_id, datasoft_id


def seed_jobs(cursor, techcorp_id, datasoft_id):
    jobs = [
        # TechCorp jobs
        (
            "Frontend Developer",
            "Design and build modern SPAs using React and Redux.",
            "React, Redux, HTML, CSS, JavaScript",
            techcorp_id,
        ),
        (
            "DevOps Engineer",
            "Maintain CI/CD pipelines and manage AWS infrastructure.",
            "AWS, Docker, Jenkins, Kubernetes",
            techcorp_id,
        ),
        (
            "Data Analyst",
            "Analyze large datasets to generate business insights.",
            "SQL, Excel, Power BI, Python",
            techcorp_id,
        ),
        # DataSoft jobs
        (
            "Backend Developer",
            "Develop REST APIs with Node.js and Express.",
            "Node.js, Express, MongoDB, JavaScript",
            datasoft_id,
        ),
        (
            "ML Engineer",
            "Build predictive models for customer behavior analytics.",
            "Python, Pandas, scikit-learn, TensorFlow",
            datasoft_id,
        ),
        (
            "Cloud Engineer",
            "Manage deployments on GCP and monitor performance.",
            "GCP, Terraform, Docker, Prometheus",
            datasoft_id,
        ),
    ]

    cursor.executemany(
        """
        INSERT INTO jobs (title, description, skills, posted_by)
        VALUES (?, ?, ?, ?)
    """,
        jobs,
    )

    print("💼 Inserted 6 realistic job postings.")


def main():
    remove_existing_db()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    create_tables(cursor)
    techcorp_id, datasoft_id = seed_users(cursor)
    seed_jobs(cursor, techcorp_id, datasoft_id)

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully with meaningful data.")


if __name__ == "__main__":
    main()
