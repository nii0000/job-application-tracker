"""A command-line job application tracker backed by SQLite."""

import argparse
import sqlite3
from datetime import date

DB_FILE = "applications.db"
STATUSES = ["Saved", "Applied", "Interview", "Offer", "Rejected"]


def connect(db_path=DB_FILE):
    """Open the database and create the applications table if it doesn't exist."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Saved'
                CHECK (status IN ('Saved', 'Applied', 'Interview', 'Offer', 'Rejected')),
            applied_date TEXT,
            url TEXT,
            notes TEXT
        )
        """
    )
    conn.commit()
    return conn


def add_application(conn, company, role, url="", notes=""):
    """Insert a new application and return its id."""
    cursor = conn.execute(
        "INSERT INTO applications (company, role, url, notes) VALUES (?, ?, ?, ?)",
        (company, role, url, notes),
    )
    conn.commit()
    return cursor.lastrowid


def list_applications(conn, status=None):
    """Return all applications, or only those with the given status."""
    if status:
        rows = conn.execute(
            "SELECT * FROM applications WHERE status = ? ORDER BY id", (status,)
        )
    else:
        rows = conn.execute("SELECT * FROM applications ORDER BY id")
    return rows.fetchall()


def update_status(conn, app_id, status):
    """Change an application's status. Returns 1 if updated, 0 if the id doesn't exist."""
    if status not in STATUSES:
        raise ValueError(f"Status must be one of: {', '.join(STATUSES)}")
    # Record the date the first time an application is marked as Applied.
    cursor = conn.execute(
        """
        UPDATE applications
        SET status = ?,
            applied_date = CASE
                WHEN ? = 'Applied' AND applied_date IS NULL THEN ?
                ELSE applied_date
            END
        WHERE id = ?
        """,
        (status, status, date.today().isoformat(), app_id),
    )
    conn.commit()
    return cursor.rowcount


def print_applications(rows):
    if not rows:
        print("No applications yet.")
        return
    for row in rows:
        applied = row["applied_date"] or "-"
        print(
            f"{row['id']:>3}  {row['status']:<10}  "
            f"{row['company']} - {row['role']}  (applied: {applied})"
        )


def main():
    parser = argparse.ArgumentParser(description="Track your job applications.")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add an application")
    add.add_argument("company")
    add.add_argument("role")
    add.add_argument("--url", default="")
    add.add_argument("--notes", default="")

    lst = sub.add_parser("list", help="list applications")
    lst.add_argument("--status", choices=STATUSES)

    upd = sub.add_parser("status", help="change an application's status")
    upd.add_argument("id", type=int)
    upd.add_argument("new_status", choices=STATUSES)

    args = parser.parse_args()
    conn = connect()

    if args.command == "add":
        app_id = add_application(conn, args.company, args.role, args.url, args.notes)
        print(f"Added application {app_id}.")
    elif args.command == "list":
        print_applications(list_applications(conn, args.status))
    elif args.command == "status":
        if update_status(conn, args.id, args.new_status):
            print(f"Application {args.id} is now {args.new_status}.")
        else:
            print(f"No application with id {args.id}.")

    conn.close()


if __name__ == "__main__":
    main()
