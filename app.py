#!/usr/bin/env python3
"""Assignment Submission Portal — web UI (Flask).

Reuses the logic in assignments.py; this file only adds HTTP routes
and pages. Run it with:

    pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000 in your browser.
Set the PORT environment variable to use a different port.
The command-line app still works: python3 assignments.py --help
"""

import os
import sys
from datetime import date

from flask import Flask, flash, redirect, render_template, request, url_for

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import assignments

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-key")

APP_NAME = "Assignment Submission Portal"
APP_TAGLINE = "Teachers publish assignments, students submit their work"


@app.context_processor
def inject_globals():
    return {"app_name": APP_NAME, "app_tagline": APP_TAGLINE}


@app.route("/")
def index():
    data = assignments.load_data()
    today = date.today()
    rows = []
    for a in assignments.list_assignments():
        subs = assignments.submissions_for(a["id"])
        graded = sum(1 for s in subs if s["marks"] is not None)
        rows.append({**a, "status": assignments.assignment_status(a, today),
                     "submissions": len(subs), "graded": graded})
    return render_template("index.html", stats=assignments.stats(),
                           assignments=rows, teachers=data["teachers"],
                           students=data["students"],
                           pending=assignments.pending_grading())


@app.route("/teacher/add", methods=["POST"])
def add_teacher():
    try:
        teacher = assignments.add_teacher(request.form.get("name", ""),
                                          request.form.get("subject", ""))
        flash(f"Added teacher [{teacher['id']}] {teacher['name']}.",
              "success")
    except assignments.AssignmentError as exc:
        flash(str(exc), "error")
    return redirect(url_for("index"))


@app.route("/student/add", methods=["POST"])
def add_student():
    try:
        student = assignments.add_student(request.form.get("name", ""),
                                          request.form.get("roll", ""))
        flash(f"Added student [{student['id']}] {student['name']}.",
              "success")
    except assignments.AssignmentError as exc:
        flash(str(exc), "error")
    return redirect(url_for("index"))


@app.route("/assignment/publish", methods=["POST"])
def publish():
    try:
        a = assignments.publish_assignment(
            request.form.get("title", ""),
            request.form.get("description", ""),
            request.form.get("course", ""),
            int(request.form.get("teacher_id", 0) or 0),
            request.form.get("due", ""),
            int(request.form.get("max_marks", 100) or 100))
        flash(f"Published assignment [{a['id']}] {a['title']}.", "success")
    except (assignments.AssignmentError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("index"))


@app.route("/assignment/<int:assignment_id>")
def assignment_detail(assignment_id):
    data = assignments.load_data()
    assignment = next((a for a in data["assignments"]
                       if a["id"] == assignment_id), None)
    if assignment is None:
        flash(f"No assignment with id {assignment_id}.", "error")
        return redirect(url_for("index"))
    return render_template(
        "assignment.html", assignment=assignment,
        status=assignments.assignment_status(assignment),
        submissions=assignments.submissions_for(assignment_id),
        students=data["students"])


@app.route("/assignment/<int:assignment_id>/delete", methods=["POST"])
def delete_assignment(assignment_id):
    try:
        a = assignments.delete_assignment(assignment_id)
        flash(f"Deleted assignment [{a['id']}] {a['title']}.", "success")
    except assignments.AssignmentError as exc:
        flash(str(exc), "error")
    return redirect(url_for("index"))


@app.route("/assignment/<int:assignment_id>/submit", methods=["POST"])
def submit(assignment_id):
    try:
        s = assignments.submit_work(
            assignment_id, int(request.form.get("student_id", 0) or 0),
            request.form.get("content", ""))
        note = " (marked late)" if s["late"] else ""
        flash(f"Submission saved{note}.", "success")
    except (assignments.AssignmentError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("assignment_detail",
                            assignment_id=assignment_id))


@app.route("/submission/<int:submission_id>/grade", methods=["POST"])
def grade(submission_id):
    try:
        s = assignments.grade_submission(
            submission_id, float(request.form.get("marks", "") or 0),
            request.form.get("feedback", ""))
        flash(f"Graded submission [{s['id']}]: {s['marks']} marks.",
              "success")
    except (assignments.AssignmentError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port)
