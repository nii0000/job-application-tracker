"""A web page that lists, adds and updates job applications, built with Flask."""

from flask import Flask, redirect, render_template, request, url_for

from tracker import STATUSES, add_application, connect, list_applications, update_status

app = Flask(__name__)


@app.route("/")
def index():
    conn = connect()
    try:
        applications = list_applications(conn)
    finally:
        conn.close()
    return render_template("index.html", applications=applications, statuses=STATUSES)


@app.route("/add", methods=["POST"])
def add():
    company = request.form.get("company", "").strip()
    role = request.form.get("role", "").strip()
    url = request.form.get("url", "").strip()

    # Only save when the two required fields are filled in.
    if company and role:
        conn = connect()
        try:
            add_application(conn, company, role, url)
        finally:
            conn.close()

    return redirect(url_for("index"))


@app.route("/status/<int:app_id>", methods=["POST"])
def change_status(app_id):
    new_status = request.form.get("status", "")

    # Ignore anything that isn't one of the allowed statuses.
    if new_status in STATUSES:
        conn = connect()
        try:
            update_status(conn, app_id, new_status)
        finally:
            conn.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
