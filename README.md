# Todo List

A Django task dashboard for a beginner Docker workshop. It runs locally with
Python 3.12, Django 5.2 LTS, and SQLite.

## Features

- Create, edit, and delete tasks with a title, optional description and due date,
  and low, medium, or high priority. Django records the creation date automatically.
- Move tasks between Pending, In Progress, and Completed. The dashboard shows all
  task counts and the overall completion percentage.
- Search by title, combine status and priority filters, and sort by creation date
  or earliest due date. Tasks without a due date appear last in due date order.
- Unfinished tasks with a due date before today are marked overdue.
- A responsive sidebar, saved light or dark mode, deletion confirmation, and
  feedback on form submissions. The theme preference is kept in the browser.

## Run locally

Install Python 3.12 and open a terminal in the directory containing `manage.py`.
Create a virtual environment and activate it.

**Linux or macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Then install the dependencies, create the database tables, and start Django.

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser. Press
Ctrl+C in the terminal to stop the server.

SQLite stores tasks in `data/db.sqlite3`. The first migration creates the file
in the included `data/` directory. During the container exercise, mount a volume
at the application's `data/` directory so tasks survive container replacement.

If you used the original version, run `python manage.py migrate` on your existing
database. The upgrade preserves task titles and completion state, assigns Medium
priority, and uses the migration time as the creation date for older tasks.

## Project structure

```text
manage.py                  Django command-line entry point
todo_project/              Settings and root URL configuration
tasks/
  models.py                Task model
  forms.py                 Task title validation
  views.py                 Dashboard and task actions
  urls.py                  Task routes
  migrations/              Initial schema and task details upgrade
  templates/tasks/         HTML templates
  static/tasks/            Local stylesheet and JavaScript
  tests.py                 Task workflow and migration tests
data/                      Local SQLite database directory
requirements.txt           Pinned Python dependencies
```

## Run checks and tests

```bash
python manage.py check
python manage.py test
```

Django uses a separate test database, so these tests leave your workshop tasks intact.
