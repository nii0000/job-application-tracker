# Job Application Tracker

A command-line tool for tracking job applications. Data is stored in a local SQLite database (`applications.db`), created automatically the first time you run it.

Built with Python 3 and the standard library only, so there is nothing to install.

## Usage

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

## Running the tests

Install pytest, then run the tests:

```
python3 -m pip install pytest
python3 -m pytest
```

## What it covers

- Creating a SQLite table with a constrained `status` column
- Inserting, selecting (with a filter), and updating rows
- Parameterised queries, to keep user input out of the SQL text
- Unit tests with pytest
