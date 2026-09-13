import sqlite3
from contextlib import contextmanager
from pathlib import Path

# Resolve the database path as absolute, anchored to the project root —
# same reasoning as every other path in this project (.env, chroma_data,
# uploads): never rely on the current working directory at runtime.
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_DB_PATH = _PROJECT_ROOT / "deepdocs.db"


def init_db() -> None:
    """
    Create all tables if they don't already exist. Safe to call every
    time the app starts — it won't wipe existing data.
    """
    conn = sqlite3.connect(_DB_PATH)

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    # Cache table for generated AI outputs tied to a specific document.
    # (document_id, mode) is the composite primary key — one cached
    # result per document per summary mode. Reused by future features
    # (quiz, mind map) via their own mode values or a separate table,
    # per how each feature is scoped.
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS summaries (
            document_id TEXT NOT NULL,
            mode TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            PRIMARY KEY (document_id, mode)
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS quizzes (
            document_id TEXT PRIMARY KEY,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS mindmaps (
            document_id TEXT PRIMARY KEY,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    

    conn.commit()
    conn.close()


@contextmanager
def get_db_connection():
    """
    Yields a SQLite connection configured to return rows as dict-like
    objects (row['email'] instead of row[1]) for readability. Always
    used as a context manager so the connection is properly closed,
    even if an error occurs mid-query.
    """
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()