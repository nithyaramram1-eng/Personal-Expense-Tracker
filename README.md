# Pennywise — Personal Expense Tracker

A responsive Python Flask + SQLite web application for recording and reviewing personal expenses.

## Features
- Add, view, edit and delete expenses (CRUD).
- Monthly spending total, transaction count and category-wise breakdown.
- CSV export for a selected month.
- SQLite persistence, form validation, parameterized SQL, exception handling and logging.
- Responsive HTML/CSS interface and automated tests.

## Technology
Python 3.10+, Flask, SQLite, HTML, CSS, Jinja templates and Gunicorn.

## Structure
```text
app.py
templates/ (base.html, home.html, edit.html)
static/style.css
tests/test_app.py
requirements.txt
Procfile
render.yaml
README.md
```

## Run locally
1. Install Python 3.10+.
2. Run `pip install -r requirements.txt`.
3. Run `python app.py`.
4. Open `http://127.0.0.1:5000`.

## Tests
Run `python -m unittest discover -s tests -v`.

## Database schema
`expenses`: `id` INTEGER PRIMARY KEY, `title` TEXT NOT NULL, `amount` REAL NOT NULL and greater than zero, `category` TEXT NOT NULL, `expense_date` TEXT NOT NULL (YYYY-MM-DD), `note` TEXT optional.

## Architecture
Browser forms send requests to Flask routes. The Flask application validates inputs, executes parameterized SQL statements through SQLite, and renders Jinja templates. Logging records important operations and database errors.

## Deployment
Push this project to GitHub, create a Web Service on Render, set build command `pip install -r requirements.txt` and start command `gunicorn app:app`. Set a strong `SECRET_KEY`. Check the host's current storage rules: temporary filesystems can erase SQLite data after redeploys. Use a persistent disk and set `DATABASE_PATH` to that disk location if available.

## Demo recording
Show dashboard, add two sample expenses, monthly totals and category breakdown, edit one expense, delete one, export CSV, then show the GitHub README. Do not enter sensitive real financial data in a public demo.

This is an educational starter project, not a multi-user financial service. Add authentication and per-user data separation before real public use.
