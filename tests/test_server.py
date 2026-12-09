import pytest

import server


def test_add_note_rejects_empty_title():
    with pytest.raises(ValueError, match="title"):
        server.add_note("   ", "content")


def test_add_note_rejects_empty_content():
    with pytest.raises(ValueError, match="content"):
        server.add_note("title", "")


def test_list_notes_rejects_bad_limit():
    with pytest.raises(ValueError, match="limit"):
        server.list_notes(500)


def test_search_rejects_empty_query():
    with pytest.raises(ValueError, match="query"):
        server.search_notes("  ")