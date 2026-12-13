import os
from flask import Flask, render_template, request, redirect, url_for, flash
from database import get_connection, init_db

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    root_path=ROOT_DIR,
    instance_path=os.path.join(ROOT_DIR, "instance"),
    template_folder=os.path.join(ROOT_DIR, "templates"),
    static_folder=os.path.join(ROOT_DIR, "static"),
)
app.secret_key = "studyplanner-uqu-secret"

GRADE_POINTS = {
    "A+": 4.00,
    "A": 3.75,
    "B+": 3.50,
    "B": 3.00,
    "C+": 2.50,
    "C": 2.00,
    "D+": 1.50,
    "D": 1.00,
    "F": 0.00,
}

init_db()


# ---------- Screen 1: Tasks Tracker ----------
@app.route("/")
def tasks_page():
    conn = get_connection()
    tasks = conn.execute("SELECT * FROM tasks ORDER BY id DESC").fetchall()
    conn.close()
    total = len(tasks)
    todo_count = sum(1 for t in tasks if t["status"] == "To Do")
    prog_count = sum(1 for t in tasks if t["status"] == "In Progress")
    done_count = sum(1 for t in tasks if t["status"] == "Done")
    return render_template(
        "tasks.html",
        active_page="tasks",
        tasks=tasks,
        total=total,
        todo_count=todo_count,
        prog_count=prog_count,
        done_count=done_count,
    )


@app.route("/tasks/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    course = request.form.get("course", "").strip()
    priority = request.form.get("priority", "Medium").strip()
    if title and course:
        conn = get_connection()
        conn.execute(
            "INSERT INTO tasks (title, course, priority, status) VALUES (?, ?, ?, 'To Do')",
            (title, course, priority),
        )
        conn.commit()
        conn.close()
        flash(f"Added task: {title}", "success")
    return redirect(url_for("tasks_page"))


@app.route("/tasks/status/<int:task_id>", methods=["POST"])
def update_task_status(task_id):
    new_status = request.form.get("status", "To Do")
    conn = get_connection()
    conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (new_status, task_id))
    conn.commit()
    conn.close()
    flash("Task status updated.", "success")
    return redirect(url_for("tasks_page"))


@app.route("/tasks/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    conn = get_connection()
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    flash("Task deleted.", "info")
    return redirect(url_for("tasks_page"))


# ---------- Screen 2: Assignment Deadlines ----------
@app.route("/deadlines")
def deadlines_page():
    conn = get_connection()
    deadlines = conn.execute("SELECT * FROM deadlines ORDER BY due_date ASC").fetchall()
    conn.close()
    total = len(deadlines)
    pending_count = sum(1 for d in deadlines if d["status"] == "Pending")
    submitted_count = sum(1 for d in deadlines if d["status"] == "Submitted")
    return render_template(
        "deadlines.html",
        active_page="deadlines",
        deadlines=deadlines,
        total=total,
        pending_count=pending_count,
        submitted_count=submitted_count,
    )


@app.route("/deadlines/add", methods=["POST"])
def add_deadline():
    assignment_title = request.form.get("assignment_title", "").strip()
    course = request.form.get("course", "").strip()
    due_date = request.form.get("due_date", "").strip()
    if assignment_title and course and due_date:
        conn = get_connection()
        conn.execute(
            "INSERT INTO deadlines (assignment_title, course, due_date, status) VALUES (?, ?, ?, 'Pending')",
            (assignment_title, course, due_date),
        )
        conn.commit()
        conn.close()
        flash(f"Added deadline: {assignment_title}", "success")
    return redirect(url_for("deadlines_page"))


@app.route("/deadlines/toggle/<int:deadline_id>", methods=["POST"])
def toggle_deadline(deadline_id):
    conn = get_connection()
    row = conn.execute("SELECT status FROM deadlines WHERE id = ?", (deadline_id,)).fetchone()
    if row:
        new_status = "Submitted" if row["status"] == "Pending" else "Pending"
        conn.execute("UPDATE deadlines SET status = ? WHERE id = ?", (new_status, deadline_id))
        conn.commit()
    conn.close()
    flash("Deadline status updated.", "success")
    return redirect(url_for("deadlines_page"))


@app.route("/deadlines/delete/<int:deadline_id>", methods=["POST"])
def delete_deadline(deadline_id):
    conn = get_connection()
    conn.execute("DELETE FROM deadlines WHERE id = ?", (deadline_id,))
    conn.commit()
    conn.close()
    flash("Deadline removed.", "info")
    return redirect(url_for("deadlines_page"))


# ---------- Screen 3: GPA Calculator (4.00 Scale) ----------
@app.route("/gpa")
def gpa_page():
    conn = get_connection()
    courses = conn.execute("SELECT * FROM gpa_courses ORDER BY id DESC").fetchall()
    conn.close()
    total_credits = sum(c["credit_hours"] for c in courses)
    total_points = sum(c["credit_hours"] * GRADE_POINTS.get(c["grade"], 0.0) for c in courses)
    gpa = round(total_points / total_credits, 2) if total_credits > 0 else 0.00
    return render_template(
        "gpa.html",
        active_page="gpa",
        courses=courses,
        grade_points=GRADE_POINTS,
        total_credits=total_credits,
        gpa=gpa,
    )


@app.route("/gpa/add", methods=["POST"])
def add_gpa_course():
    course_name = request.form.get("course_name", "").strip()
    credit_hours = request.form.get("credit_hours", "3").strip()
    grade = request.form.get("grade", "A").strip()
    if course_name and grade in GRADE_POINTS:
        try:
            credits_val = float(credit_hours)
        except ValueError:
            credits_val = 3.0
        conn = get_connection()
        conn.execute(
            "INSERT INTO gpa_courses (course_name, credit_hours, grade) VALUES (?, ?, ?)",
            (course_name, credits_val, grade),
        )
        conn.commit()
        conn.close()
        flash(f"Added course: {course_name}", "success")
    return redirect(url_for("gpa_page"))


@app.route("/gpa/delete/<int:course_id>", methods=["POST"])
def delete_gpa_course(course_id):
    conn = get_connection()
    conn.execute("DELETE FROM gpa_courses WHERE id = ?", (course_id,))
    conn.commit()
    conn.close()
    flash("Course removed from GPA calculator.", "info")
    return redirect(url_for("gpa_page"))


if __name__ == "__main__":
    print("StudyPlanner running at http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)