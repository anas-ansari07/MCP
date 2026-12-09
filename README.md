# DevNotes MCP

![CI](https://github.com/anas-ansari07/mcp-notes/actions/workflows/ci.yml/badge.svg)

An [MCP](https://modelcontextprotocol.io) server that gives AI assistants a
persistent notes memory, backed by SQLite.

## Features

- **Tools:** `add_note`, `list_notes`, `search_notes`, `update_note`, `delete_note`
- **Resources:** `notes://recent` and `notes://{note_id}`
- **Prompts:** `weekly_summary`
- Input validation, parameterized SQL (injection-safe), and a pytest suite

## Requirements

- Python 3.10+
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
git clone https://github.com/YOUR-USERNAME/mcp-notes.git
cd mcp-notes
uv sync
```

## Try it with the MCP Inspector

```bash
uv run mcp dev server.py
```

## Use it with Claude Desktop

Add this to your `claude_desktop_config.json`
(Settings, then Developer, then Edit Config), using the absolute path to
your clone:

```json
{
  "mcpServers": {
    "devnotes": {
      "command": "uv",
      "args": ["--directory", "/absolute/path/to/mcp-notes", "run", "python", "server.py"]
    }
  }
}
```

Restart Claude Desktop, then try: *"Save a note titled 'Ideas' about..."*

## Data storage

Notes are stored in `~/.devnotes/notes.db` on your machine. Nothing is sent
anywhere.

## Development

```bash
uv run pytest -v
```

## Project structure

```
server.py          MCP tools, resources, and prompts
devnotes/db.py     SQLite storage layer
tests/             pytest suite
```

## License

MIT
