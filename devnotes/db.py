import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path.home() / ".devnotes" / "notes.db"


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open a connection, creating the folder and tables if needed."""
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS notes (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            title      TEXT NOT NULL,
            content    TEXT NOT NULL,
            tags       TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    return conn


def add_note(conn, title: str, content: str, tags: str = "") -> int:
    cur = conn.execute(
        "INSERT INTO notes (title, content, tags) VALUES (?, ?, ?)",
        (title, content, tags),
    )
    conn.commit()
    return cur.lastrowid


def list_notes(conn, limit: int = 20) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM notes ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    return [dict(r) for r in rows]


def get_note(conn, note_id: int) -> dict | None:
    row = conn.execute(
        "SELECT * FROM notes WHERE id = ?", (note_id,)
    ).fetchone()
    return dict(row) if row else None


def search_notes(conn, query: str, limit: int = 10) -> list[dict]:
    pattern = f"%{query}%"
    rows = conn.execute(
        """
        SELECT * FROM notes
        WHERE title LIKE ? OR content LIKE ? OR tags LIKE ?
        ORDER BY id DESC
        LIMIT ?
        """,
        (pattern, pattern, pattern, limit),
    ).fetchall()
    return [dict(r) for r in rows]


def update_note(
    conn,
    note_id: int,
    title: str | None = None,
    content: str | None = None,
    tags: str | None = None,
) -> bool:
    """Update only the fields that are provided. Returns False if no such note."""
    fields = {"title": title, "content": content, "tags": tags}
    updates = {k: v for k, v in fields.items() if v is not None}
    if not updates:
        return get_note(conn, note_id) is not None

    # Column names come from our own fixed dict above, never from user input.
    set_clause = ", ".join(f"{col} = ?" for col in updates)
    cur = conn.execute(
        f"UPDATE notes SET {set_clause} WHERE id = ?",
        (*updates.values(), note_id),
    )
    conn.commit()
    return cur.rowcount > 0


def delete_note(conn, note_id: int) -> bool:
    cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    return cur.rowcount > 0