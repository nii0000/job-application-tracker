import pytest

from tracker import add_application, connect, list_applications, update_status


@pytest.fixture
def conn():
    # An in-memory database is created fresh for each test and thrown away afterwards.
    connection = connect(":memory:")
    yield connection
    connection.close()


def test_add_and_list(conn):
    add_application(conn, "Example Ltd", "Junior Software Developer")
    rows = list_applications(conn)
    assert len(rows) == 1
    assert rows[0]["company"] == "Example Ltd"
    assert rows[0]["role"] == "Junior Software Developer"
    assert rows[0]["status"] == "Saved"
    assert rows[0]["applied_date"] is None


def test_new_applications_start_as_saved(conn):
    app_id = add_application(conn, "Other Co", "IT Support")
    row = list_applications(conn)[0]
    assert row["id"] == app_id
    assert row["status"] == "Saved"


def test_list_filters_by_status(conn):
    first = add_application(conn, "Example Ltd", "Developer")
    add_application(conn, "Other Co", "IT Support")
    update_status(conn, first, "Applied")

    applied = list_applications(conn, "Applied")
    assert [row["company"] for row in applied] == ["Example Ltd"]
    assert len(list_applications(conn, "Offer")) == 0


def test_update_status_changes_status(conn):
    app_id = add_application(conn, "Example Ltd", "Developer")
    assert update_status(conn, app_id, "Interview") == 1
    assert list_applications(conn)[0]["status"] == "Interview"


def test_applied_date_is_set_when_marked_applied(conn):
    app_id = add_application(conn, "Example Ltd", "Developer")
    update_status(conn, app_id, "Applied")
    assert list_applications(conn)[0]["applied_date"] is not None


def test_applied_date_is_not_overwritten(conn):
    app_id = add_application(conn, "Example Ltd", "Developer")
    update_status(conn, app_id, "Applied")
    first_date = list_applications(conn)[0]["applied_date"]

    update_status(conn, app_id, "Interview")
    update_status(conn, app_id, "Applied")
    assert list_applications(conn)[0]["applied_date"] == first_date


def test_update_unknown_id_returns_zero(conn):
    assert update_status(conn, 999, "Applied") == 0


def test_invalid_status_is_rejected(conn):
    app_id = add_application(conn, "Example Ltd", "Developer")
    with pytest.raises(ValueError):
        update_status(conn, app_id, "Maybe")
