# Assignment Submission Portal

Allow teachers to publish assignments and students to submit their work. Data is stored in `assignments.json` next to the code. Use it from the
command line or from the web app below. The project ships with a
small amount of realistic demo data so the interface is not empty
on first run.

## Web app

```bash
cd assignment-submission-portal
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in your browser. Publish assignments with due dates; students submit their work (resubmitting replaces the earlier submission); teachers grade submissions with marks and feedback; see what is still awaiting grading. Set the `PORT`
environment variable to run on a different port.

## Requirements

- Python 3.12+
- Flask (for the web app only; see `requirements.txt`)

## Command line

```bash
cd assignment-submission-portal
python3 assignments.py --help
```

## Commands

### Teachers and students

```bash
python3 assignments.py teacher add --name "Dr. Sara Ali" --subject "Web Technologies"
python3 assignments.py student add --name "Arslan Nasir" --roll FA23-BSE-020
```

### Assignments

```bash
python3 assignments.py assignment publish --title "Build a REST API" --description "Flask CRUD API" --course CSC337 --teacher 1 --due 2026-12-05 --max-marks 100
python3 assignments.py assignment list
python3 assignments.py assignment delete --id 2
```

### Submissions and grading

```bash
python3 assignments.py submit --assignment 1 --student 1 --content "GitHub repo: github.com/.../rest-api"
python3 assignments.py submissions 1
python3 assignments.py grade 1 88 --feedback "Clean code, good docs."
```

## Tests

```bash
pip install pytest
python3 -m pytest tests/ -q
```

## Data

Data is saved in `assignments.json` in this folder: teachers, students, assignments and submissions. Late submissions are accepted but flagged as late; resubmitting clears the earlier grade so the work is re-graded.
