# Job Application Tracker

A tool for tracking job applications, with a command-line interface and a web page. Data is stored in a local SQLite database (`applications.db`), created automatically the first time you run it.

![Job application tracker web page](screenshot.png)

Built with Python 3, SQLite and Flask. The command-line tool uses only the standard library. The web page needs Flask, which is installed in the setup steps below.

## Setup

Install Flask and pytest (the testing tool):

```
python3 -m pip install flask pytest
```

## Command-line usage

Add an application:

```
python3 tracker.py add "Example Ltd" "Junior Software Developer" --url https://example.com/job
```

List all applications, or only those with a given status:

```
python3 tracker.py list
python3 tracker.py list --status Interview
```

Change an application's status. The applied date is recorded the first time you mark it as Applied:

```
python3 tracker.py status 1 Applied
```

Statuses: Saved, Applied, Interview, Offer, Rejected.

## Web page

Start the web server:

```
python3 app.py
```

Then open `http://127.0.0.1:5000` in your browser. From the page you can:

- See all applications with their current status and applied date
- Add a new application with the form at the bottom
- Change an application's status using the dropdown and Save button

Press Ctrl + C in the terminal to stop the server.

## Running the tests

```
python3 -m pytest
```

The tests cover the database functions (`test_tracker.py`) and the web routes (`test_app.py`). The web tests use a temporary database, so your own data is not affected.

## Project structure

- `tracker.py`: database functions and the command-line interface
- `app.py`: Flask routes for the web page
- `templates/index.html`: the web page
- `test_tracker.py` and `test_app.py`: automated tests

## What it covers

- Creating a SQLite table with a constrained `status` column
- Inserting, selecting (with a filter), and updating rows
- Parameterised queries, to keep user input out of the SQL text
- A Flask web app with form handling and input validation
- Automated tests for both the database layer and the web routes
