from mcp.server.fastmcp import FastMCP

from devnotes import db

mcp = FastMCP("devnotes")


@mcp.tool()
def add_note(title: str, content: str, tags: str = "") -> str:
    """Save a new note.

    Use this when the user wants to remember something.
    Tags are optional and comma-separated, e.g. "python,mcp".
    """
    title = title.strip()
    content = content.strip()
    if not title:
        raise ValueError("title cannot be empty")
    if not content:
        raise ValueError("content cannot be empty")

    conn = db.get_connection()
    try:
        note_id = db.add_note(conn, title, content, tags.strip())
    finally:
        conn.close()
    return f"Saved note #{note_id}: {title}"


@mcp.tool()
def list_notes(limit: int = 10) -> list[dict]:
    """List the most recent notes, newest first.

    limit is how many notes to return (1 to 50).
    """
    if not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")

    conn = db.get_connection()
    try:
        return db.list_notes(conn, limit)
    finally:
        conn.close()

@mcp.tool()
def search_notes(query: str, limit: int = 10) -> list[dict]:
    """Search notes by keyword in the title, content, or tags.

    Use this when the user asks to find or recall something they saved.
    """
    query = query.strip()
    if not query:
        raise ValueError("query cannot be empty")
    if not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")

    conn = db.get_connection()
    try:
        return db.search_notes(conn, query, limit)
    finally:
        conn.close()


@mcp.tool()
def update_note(
    note_id: int,
    title: str | None = None,
    content: str | None = None,
    tags: str | None = None,
) -> str:
    """Edit an existing note. Only the fields you provide are changed.

    Use list_notes or search_notes first to find the note's id.
    """
    if title is not None and not title.strip():
        raise ValueError("title cannot be empty")
    if content is not None and not content.strip():
        raise ValueError("content cannot be empty")

    conn = db.get_connection()
    try:
        found = db.update_note(
            conn,
            note_id,
            title.strip() if title is not None else None,
            content.strip() if content is not None else None,
            tags.strip() if tags is not None else None,
        )
    finally:
        conn.close()

    if not found:
        raise ValueError(f"No note with id {note_id}")
    return f"Updated note #{note_id}"


@mcp.tool()
def delete_note(note_id: int) -> str:
    """Permanently delete a note by id.

    This cannot be undone, so confirm with the user before calling it.
    """
    conn = db.get_connection()
    try:
        deleted = db.delete_note(conn, note_id)
    finally:
        conn.close()

    if not deleted:
        raise ValueError(f"No note with id {note_id}")
    return f"Deleted note #{note_id}"


@mcp.resource("notes://recent")
def recent_notes() -> str:
    """The 10 most recent notes, formatted as readable text."""
    conn = db.get_connection()
    try:
        notes = db.list_notes(conn, 10)
    finally:
        conn.close()

    if not notes:
        return "No notes yet."
    return "\n\n".join(
        f"#{n['id']} {n['title']} [{n['tags']}]\n{n['content']}" for n in notes
    )


@mcp.resource("notes://{note_id}")
def note_by_id(note_id: int) -> str:
    """A single note, looked up by its id."""
    conn = db.get_connection()
    try:
        note = db.get_note(conn, note_id)
    finally:
        conn.close()

    if note is None:
        raise ValueError(f"No note with id {note_id}")
    return (
        f"#{note['id']} {note['title']}\n"
        f"Tags: {note['tags']}\n"
        f"Created: {note['created_at']}\n\n"
        f"{note['content']}"
    )

@mcp.prompt()
def weekly_summary(topic: str = "everything") -> str:
    """Summarize my notes into a short weekly review."""
    return (
        f"Use the list_notes and search_notes tools to gather my notes about "
        f"{topic}. Then write a weekly review with three sections: "
        f"1) Key things I learned, 2) Open questions, 3) Suggested next steps. "
        f"Keep it under 200 words."
    )

if __name__ == "__main__":
    mcp.run()