import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "studyplanner.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            course TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'To Do'
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS deadlines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            assignment_title TEXT NOT NULL,
            course TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending'
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS gpa_courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            credit_hours REAL NOT NULL,
            grade TEXT NOT NULL
        )
        """
    )

    # Seed sample UQU academic data if tables are empty
    if cur.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO tasks (title, course, priority, status) VALUES (?, ?, ?, ?)",
            [
                ("Review Chapter 4 Slides", "Project Management", "High", "In Progress"),
                ("Prepare ER Diagram Draft", "Database Systems", "Medium", "To Do"),
                ("Submit Lab 3 Exercise", "Software Engineering", "Low", "Done"),
            ],
        )

    if cur.execute("SELECT COUNT(*) FROM deadlines").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO deadlines (assignment_title, course, due_date, status) VALUES (?, ?, ?, ?)",
            [
                ("Software Project Report", "Project Management", "2026-12-20", "Pending"),
                ("SQL Normalization Quiz", "Database Systems", "2026-12-18", "Pending"),
                ("UML Sequence Diagram", "Software Engineering", "2026-12-15", "Submitted"),
            ],
        )

    if cur.execute("SELECT COUNT(*) FROM gpa_courses").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO gpa_courses (course_name, credit_hours, grade) VALUES (?, ?, ?)",
            [
                ("Project Management", 3.0, "A+"),
                ("Database Systems", 3.0, "A"),
                ("Software Engineering", 3.0, "B+"),
            ],
        )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"StudyPlanner database ready at: {DB_PATH}")