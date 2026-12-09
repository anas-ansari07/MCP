import pytest

from devnotes import db


@pytest.fixture
def conn():
    """A fresh in-memory database for every test."""
    connection = db.get_connection(":memory:")
    yield connection
    connection.close()


def test_add_and_get_note(conn):
    note_id = db.add_note(conn, "Title", "Body", "a,b")
    note = db.get_note(conn, note_id)

    assert note["title"] == "Title"
    assert note["content"] == "Body"
    assert note["tags"] == "a,b"


def test_get_missing_note_returns_none(conn):
    assert db.get_note(conn, 999) is None


def test_list_notes_newest_first(conn):
    db.add_note(conn, "first", "x")
    db.add_note(conn, "second", "x")

    notes = db.list_notes(conn)

    assert [n["title"] for n in notes] == ["second", "first"]


def test_list_notes_respects_limit(conn):
    for i in range(5):
        db.add_note(conn, f"note {i}", "x")

    assert len(db.list_notes(conn, limit=3)) == 3


def test_search_matches_title_content_and_tags(conn):
    db.add_note(conn, "Python tips", "nothing here")
    db.add_note(conn, "Other", "learning about python")
    db.add_note(conn, "Third", "nothing", "python")
    db.add_note(conn, "Unrelated", "cooking")

    results = db.search_notes(conn, "python")

    assert len(results) == 3


def test_search_is_safe_against_sql_injection(conn):
    db.add_note(conn, "Safe", "content")

    results = db.search_notes(conn, "'; DROP TABLE notes; --")

    assert results == []
    assert len(db.list_notes(conn)) == 1  # table still exists


def test_update_changes_only_given_fields(conn):
    note_id = db.add_note(conn, "Old", "Body", "tag")

    assert db.update_note(conn, note_id, title="New") is True

    note = db.get_note(conn, note_id)
    assert note["title"] == "New"
    assert note["content"] == "Body"
    assert note["tags"] == "tag"


def test_update_missing_note_returns_false(conn):
    assert db.update_note(conn, 999, title="x") is False


def test_delete_note(conn):
    note_id = db.add_note(conn, "Temp", "x")

    assert db.delete_note(conn, note_id) is True
    assert db.get_note(conn, note_id) is None
    assert db.delete_note(conn, note_id) is False  # already gone


def test_data_persists_in_file_database(tmp_path):
    path = tmp_path / "test.db"

    first = db.get_connection(path)
    db.add_note(first, "Persisted", "x")
    first.close()

    second = db.get_connection(path)
    assert db.list_notes(second)[0]["title"] == "Persisted"
    second.close()