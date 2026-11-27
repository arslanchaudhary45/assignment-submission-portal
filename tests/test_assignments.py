"""Tests for assignments.py core logic."""

from datetime import date

import pytest

import assignments
from assignments import (
    AssignmentError, add_student, add_teacher, grade_submission,
    publish_assignment, submit_work,
)


@pytest.fixture(autouse=True)
def _tmp_data(tmp_path, monkeypatch):
    monkeypatch.setattr(assignments, "DATA_FILE",
                        str(tmp_path / "assignments.json"))
    monkeypatch.setattr(assignments, "demo_data", assignments.empty_data)


def _setup():
    teacher = add_teacher("Dr. Sara Ali", "Web Tech")
    student = add_student("Arslan", "FA23-BSE-020")
    a = publish_assignment("Build a REST API", "Flask API", "CSC337",
                           teacher["id"], "2026-12-05", 100)
    return teacher, student, a


def test_publish_and_submit_on_time():
    _, student, a = _setup()
    sub = submit_work(a["id"], student["id"], "My repo link",
                      date(2026, 11, 26))
    assert sub["late"] is False
    assert sub["marks"] is None


def test_late_submission_flagged():
    _, student, a = _setup()
    sub = submit_work(a["id"], student["id"], "Late work",
                      date(2026, 12, 6))
    assert sub["late"] is True


def test_resubmit_replaces_and_clears_grade():
    _, student, a = _setup()
    sub = submit_work(a["id"], student["id"], "v1", date(2026, 11, 26))
    grade_submission(sub["id"], 80, "Good")
    sub2 = submit_work(a["id"], student["id"], "v2", date(2026, 11, 27))
    assert sub2["id"] == sub["id"]
    assert sub2["marks"] is None
    assert sub2["content"] == "v2"


def test_grade_validates_max_marks():
    _, student, a = _setup()
    sub = submit_work(a["id"], student["id"], "work", date(2026, 11, 26))
    with pytest.raises(AssignmentError):
        grade_submission(sub["id"], 150)
    graded = grade_submission(sub["id"], 88, "Well done")
    assert graded["marks"] == 88


def test_publish_validates_due_date():
    teacher, _, _ = _setup()
    with pytest.raises(AssignmentError):
        publish_assignment("Bad", "", "CSC337", teacher["id"],
                           "not-a-date")
    with pytest.raises(AssignmentError):
        publish_assignment("Bad", "", "CSC337", 999, "2026-12-05")
