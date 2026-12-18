import pytest

import app as web_app
from tracker import add_application, connect, list_applications


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Point the web app at a temporary database, so the real applications.db is never touched.
    db_path = tmp_path / "test.db"
    monkeypatch.setattr(web_app, "connect", lambda: connect(str(db_path)))
    web_app.app.config["TESTING"] = True
    with web_app.app.test_client() as test_client:
        yield test_client


def stored_applications(tmp_path):
    conn = connect(str(tmp_path / "test.db"))
    try:
        return list_applications(conn)
    finally:
        conn.close()


def test_empty_list_shows_message(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"No applications yet" in response.data


def test_add_form_saves_application(client, tmp_path):
    response = client.post(
        "/add", data={"company": "Example Ltd", "role": "Junior Developer", "url": ""}
    )
    assert response.status_code == 302
    rows = stored_applications(tmp_path)
    assert len(rows) == 1
    assert rows[0]["company"] == "Example Ltd"
    assert rows[0]["status"] == "Saved"


def test_add_form_ignores_missing_company(client, tmp_path):
    client.post("/add", data={"company": "", "role": "Junior Developer"})
    assert stored_applications(tmp_path) == []


def test_add_form_ignores_missing_role(client, tmp_path):
    client.post("/add", data={"company": "Example Ltd", "role": "   "})
    assert stored_applications(tmp_path) == []


def test_list_page_shows_added_application(client):
    client.post("/add", data={"company": "Example Ltd", "role": "Junior Developer"})
    response = client.get("/")
    assert b"Example Ltd" in response.data
    assert b"1 application(s)" in response.data


def test_status_change_updates_database(client, tmp_path):
    conn = connect(str(tmp_path / "test.db"))
    app_id = add_application(conn, "Example Ltd", "Junior Developer")
    conn.close()

    response = client.post(f"/status/{app_id}", data={"status": "Interview"})
    assert response.status_code == 302
    assert stored_applications(tmp_path)[0]["status"] == "Interview"


def test_marking_applied_records_date(client, tmp_path):
    conn = connect(str(tmp_path / "test.db"))
    app_id = add_application(conn, "Example Ltd", "Junior Developer")
    conn.close()

    client.post(f"/status/{app_id}", data={"status": "Applied"})
    assert stored_applications(tmp_path)[0]["applied_date"] is not None


def test_invalid_status_is_ignored(client, tmp_path):
    conn = connect(str(tmp_path / "test.db"))
    app_id = add_application(conn, "Example Ltd", "Junior Developer")
    conn.close()

    client.post(f"/status/{app_id}", data={"status": "Maybe"})
    assert stored_applications(tmp_path)[0]["status"] == "Saved"


def test_status_change_for_unknown_id_does_not_crash(client):
    response = client.post("/status/999", data={"status": "Applied"})
    assert response.status_code == 302
