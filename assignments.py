#!/usr/bin/env python3
"""Assignment Submission Portal — teachers publish assignments and
students submit their work.

Service layer: pure functions owning the data and rules. The CLI and
the Flask app (``app.py``) both call these functions.

Rules: submissions are only accepted before the due date (late
submissions are flagged, not rejected, so teachers can see them);
a student may resubmit, which replaces the earlier submission;
grading is 0–100 with optional feedback. Data lives in
``assignments.json`` next to this file. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, datetime

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "assignments.json")


class AssignmentError(ValueError):
    """Raised on invalid input or a missing record."""


def demo_data() -> dict:
    """Small realistic demo dataset (clearly marked demo data)."""
    return {
        "teachers": [
            {"id": 1, "name": "Dr. Sara Ali", "subject": "Web Technologies"},
            {"id": 2, "name": "Mr. Ahmed Raza", "subject": "Databases"},
        ],
        "students": [
            {"id": 1, "name": "Arslan Nasir", "roll": "FA23-BSE-020"},
            {"id": 2, "name": "Ayesha Khan", "roll": "FA23-BSE-021"},
            {"id": 3, "name": "Bilal Ahmed", "roll": "FA23-BSE-022"},
        ],
        "assignments": [
            {"id": 1, "title": "Build a REST API", "description":
             "Build a Flask REST API with CRUD endpoints and document it.",
             "course": "CSC337", "teacher_id": 1, "due": "2026-12-05",
             "max_marks": 100, "created": "2026-11-20"},
            {"id": 2, "title": "ER Diagram & SQL Schema", "description":
             "Design an ER diagram for a library system and write the SQL.",
             "course": "CSC302", "teacher_id": 2, "due": "2026-12-10",
             "max_marks": 50, "created": "2026-11-22"},
        ],
        "submissions": [
            {"id": 1, "assignment_id": 1, "student_id": 1,
             "content": "GitHub repo: github.com/arslanchaudhary45/rest-api — "
                        "Flask API with 5 endpoints, Postman collection included.",
             "submitted_on": "2026-11-26", "late": False,
             "marks": 88, "feedback": "Clean code, good docs."},
            {"id": 2, "assignment_id": 1, "student_id": 2,
             "content": "Repo link attached: rest-api-ayesha — all endpoints working.",
             "submitted_on": "2026-11-27", "late": False,
             "marks": None, "feedback": None},
        ],
    }


def empty_data() -> dict:
    """Return an empty store."""
    return {"teachers": [], "students": [], "assignments": [],
            "submissions": []}


def load_data() -> dict:
    """Load the store, seeding demo data on first run."""
    if not os.path.exists(DATA_FILE):
        data = demo_data()
        save_data(data)
        return data
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            print(f"Warning: {DATA_FILE} is corrupted; starting fresh.",
                  file=sys.stderr)
            return empty_data()
    for key in empty_data():
        data.setdefault(key, [])
    return data


def save_data(data: dict) -> None:
    """Persist the store as indented JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _next_id(items: list[dict]) -> int:
    return max((i["id"] for i in items), default=0) + 1


def _find(items: list[dict], item_id: int) -> dict | None:
    return next((i for i in items if i["id"] == item_id), None)


def _require(items: list[dict], item_id: int, what: str) -> dict:
    item = _find(items, item_id)
    if item is None:
        raise AssignmentError(f"No {what} with id {item_id}.")
    return item


def parse_date(value: str) -> date:
    """Parse a YYYY-MM-DD string, raising AssignmentError on bad input."""
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        raise AssignmentError(
            f"Invalid date {value!r}: expected YYYY-MM-DD.")


# ---------------------------------------------------------------------------
# Teachers & students
# ---------------------------------------------------------------------------

def add_teacher(name: str, subject: str) -> dict:
    """Add a teacher and return them."""
    name, subject = (name or "").strip(), (subject or "").strip()
    if not name or not subject:
        raise AssignmentError("Teacher name and subject are required.")
    data = load_data()
    teacher = {"id": _next_id(data["teachers"]), "name": name,
               "subject": subject}
    data["teachers"].append(teacher)
    save_data(data)
    return teacher


def add_student(name: str, roll: str) -> dict:
    """Add a student and return them."""
    name, roll = (name or "").strip(), (roll or "").strip()
    if not name or not roll:
        raise AssignmentError("Student name and roll number are required.")
    data = load_data()
    if any(s["roll"].lower() == roll.lower() for s in data["students"]):
        raise AssignmentError(f"Roll number {roll!r} already exists.")
    student = {"id": _next_id(data["students"]), "name": name, "roll": roll}
    data["students"].append(student)
    save_data(data)
    return student


# ---------------------------------------------------------------------------
# Assignments
# ---------------------------------------------------------------------------

def publish_assignment(title: str, description: str, course: str,
                       teacher_id: int, due: str,
                       max_marks: int = 100) -> dict:
    """Publish an assignment and return it."""
    title, course = (title or "").strip(), (course or "").strip()
    if not title or not course:
        raise AssignmentError("Title and course are required.")
    if max_marks < 1 or max_marks > 1000:
        raise AssignmentError("Max marks must be between 1 and 1000.")
    parse_date(due)
    data = load_data()
    _require(data["teachers"], teacher_id, "teacher")
    assignment = {"id": _next_id(data["assignments"]), "title": title,
                  "description": (description or "").strip(),
                  "course": course, "teacher_id": teacher_id,
                  "due": due, "max_marks": max_marks,
                  "created": date.today().isoformat()}
    data["assignments"].append(assignment)
    save_data(data)
    return assignment


def list_assignments() -> list[dict]:
    """Return all assignments, soonest due first."""
    data = load_data()
    return sorted(data["assignments"], key=lambda a: a["due"])


def assignment_status(assignment: dict, today: date | None = None) -> str:
    """Return 'open', 'due today' or 'closed' for an assignment."""
    today = today or date.today()
    due = parse_date(assignment["due"])
    if due < today:
        return "closed"
    if due == today:
        return "due today"
    return "open"


def delete_assignment(assignment_id: int) -> dict:
    """Delete an assignment and its submissions."""
    data = load_data()
    assignment = _require(data["assignments"], assignment_id, "assignment")
    data["assignments"].remove(assignment)
    data["submissions"] = [s for s in data["submissions"]
                           if s["assignment_id"] != assignment_id]
    save_data(data)
    return assignment


# ---------------------------------------------------------------------------
# Submissions & grading
# ---------------------------------------------------------------------------

def submit_work(assignment_id: int, student_id: int, content: str,
                today: date | None = None) -> dict:
    """Submit (or resubmit) work for an assignment.

    A resubmission replaces the earlier one. Late submissions are
    accepted but flagged ``late: true``.
    """
    content = (content or "").strip()
    if not content:
        raise AssignmentError("Submission content is required.")
    today = today or date.today()
    data = load_data()
    assignment = _require(data["assignments"], assignment_id, "assignment")
    _require(data["students"], student_id, "student")
    existing = next((s for s in data["submissions"]
                     if s["assignment_id"] == assignment_id
                     and s["student_id"] == student_id), None)
    late = today > parse_date(assignment["due"])
    if existing is not None:
        existing["content"] = content
        existing["submitted_on"] = today.isoformat()
        existing["late"] = late
        existing["marks"] = None  # resubmission needs re-grading
        existing["feedback"] = None
        save_data(data)
        return existing
    submission = {"id": _next_id(data["submissions"]),
                  "assignment_id": assignment_id, "student_id": student_id,
                  "content": content, "submitted_on": today.isoformat(),
                  "late": late, "marks": None, "feedback": None}
    data["submissions"].append(submission)
    save_data(data)
    return submission


def grade_submission(submission_id: int, marks: float,
                     feedback: str = "") -> dict:
    """Grade a submission (0 to the assignment's max marks)."""
    data = load_data()
    submission = _require(data["submissions"], submission_id, "submission")
    assignment = _require(data["assignments"],
                          submission["assignment_id"], "assignment")
    if marks < 0 or marks > assignment["max_marks"]:
        raise AssignmentError(
            f"Marks must be between 0 and {assignment['max_marks']}.")
    submission["marks"] = marks
    submission["feedback"] = (feedback or "").strip() or None
    save_data(data)
    return submission


def submissions_for(assignment_id: int) -> list[dict]:
    """Return submissions for an assignment with student attached."""
    data = load_data()
    _require(data["assignments"], assignment_id, "assignment")
    rows = []
    for s in data["submissions"]:
        if s["assignment_id"] == assignment_id:
            rows.append({**s,
                         "student": _find(data["students"],
                                          s["student_id"])})
    return rows


def submissions_by_student(student_id: int) -> list[dict]:
    """Return a student's submissions with assignment attached."""
    data = load_data()
    _require(data["students"], student_id, "student")
    rows = []
    for s in data["submissions"]:
        if s["student_id"] == student_id:
            rows.append({**s,
                         "assignment": _find(data["assignments"],
                                             s["assignment_id"])})
    return rows


def pending_grading() -> list[dict]:
    """Return ungraded submissions with assignment/student attached."""
    data = load_data()
    rows = []
    for s in data["submissions"]:
        if s["marks"] is None:
            rows.append({**s,
                         "assignment": _find(data["assignments"],
                                             s["assignment_id"]),
                         "student": _find(data["students"],
                                          s["student_id"])})
    return rows


def stats() -> dict[str, int]:
    """Return headline counts."""
    data = load_data()
    return {"assignments": len(data["assignments"]),
            "submissions": len(data["submissions"]),
            "pending": len(pending_grading()),
            "students": len(data["students"])}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def cmd_teacher(args) -> int:
    try:
        if args.action == "add":
            t = add_teacher(args.name, args.subject)
            print(f"Added teacher [{t['id']}] {t['name']}.")
        else:
            data = load_data()
            if not data["teachers"]:
                print("No teachers yet.")
            for t in data["teachers"]:
                print(f"[{t['id']}] {t['name']} — {t['subject']}")
    except AssignmentError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_student(args) -> int:
    try:
        if args.action == "add":
            s = add_student(args.name, args.roll)
            print(f"Added student [{s['id']}] {s['name']} ({s['roll']}).")
        else:
            data = load_data()
            if not data["students"]:
                print("No students yet.")
            for s in data["students"]:
                print(f"[{s['id']}] {s['name']} ({s['roll']})")
    except AssignmentError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_assignment(args) -> int:
    try:
        if args.action == "publish":
            a = publish_assignment(args.title, args.description or "",
                                   args.course, args.teacher, args.due,
                                   args.max_marks)
            print(f"Published assignment [{a['id']}] {a['title']} "
                  f"(due {a['due']}).")
        elif args.action == "delete":
            a = delete_assignment(args.id)
            print(f"Deleted assignment [{a['id']}] {a['title']}.")
        else:
            assignments = list_assignments()
            if not assignments:
                print("No assignments yet.")
            for a in assignments:
                print(f"[{a['id']}] {a['title']} ({a['course']}) — due "
                      f"{a['due']}, {assignment_status(a)}, "
                      f"max {a['max_marks']}")
    except AssignmentError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_submit(args) -> int:
    try:
        s = submit_work(args.assignment, args.student, args.content)
        note = " (LATE)" if s["late"] else ""
        print(f"Submitted work for assignment {args.assignment} "
              f"(submission {s['id']}){note}.")
    except AssignmentError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_grade(args) -> int:
    try:
        s = grade_submission(args.id, args.marks, args.feedback or "")
        print(f"Graded submission [{s['id']}]: {s['marks']} marks.")
    except AssignmentError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_submissions(args) -> int:
    try:
        rows = submissions_for(args.assignment)
        if not rows:
            print("No submissions yet.")
            return 0
        for s in rows:
            student = s["student"] or {}
            marks = (f"{s['marks']}" if s["marks"] is not None
                     else "not graded")
            print(f"[{s['id']}] {student.get('name', '?')} — {marks}"
                  f"{' (late)' if s['late'] else ''} "
                  f"on {s['submitted_on']}")
    except AssignmentError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="assignments.py",
        description="Assignment Submission Portal — teachers publish "
                    "assignments and students submit their work.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("teacher", help="Add or list teachers.")
    p.add_argument("action", choices=("add", "list"))
    p.add_argument("--name"); p.add_argument("--subject")
    p.set_defaults(func=cmd_teacher)

    p = sub.add_parser("student", help="Add or list students.")
    p.add_argument("action", choices=("add", "list"))
    p.add_argument("--name"); p.add_argument("--roll")
    p.set_defaults(func=cmd_student)

    p = sub.add_parser("assignment", help="Publish, list or delete assignments.")
    p.add_argument("action", choices=("publish", "list", "delete"))
    p.add_argument("--title"); p.add_argument("--description")
    p.add_argument("--course"); p.add_argument("--teacher", type=int)
    p.add_argument("--due"); p.add_argument("--max-marks", type=int, default=100)
    p.add_argument("--id", type=int)
    p.set_defaults(func=cmd_assignment)

    p = sub.add_parser("submit", help="Submit work for an assignment.")
    p.add_argument("--assignment", type=int, required=True)
    p.add_argument("--student", type=int, required=True)
    p.add_argument("--content", required=True, help="Submission text/link.")
    p.set_defaults(func=cmd_submit)

    p = sub.add_parser("grade", help="Grade a submission.")
    p.add_argument("id", type=int, help="Submission id.")
    p.add_argument("marks", type=float)
    p.add_argument("--feedback")
    p.set_defaults(func=cmd_grade)

    p = sub.add_parser("submissions", help="List submissions for an assignment.")
    p.add_argument("assignment", type=int)
    p.set_defaults(func=cmd_submissions)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point for the command-line app."""
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
