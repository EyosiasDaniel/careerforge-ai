"""Local-only SQLite storage with short-lived connections."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path


def database_path() -> Path:
    return Path(os.getenv("CAREERFORGE_DB_PATH") or
                Path(__file__).resolve().parents[2] / "careerforge.db")


@contextmanager
def connection():
    db = sqlite3.connect(database_path(), timeout=5)
    db.row_factory = sqlite3.Row
    try:
        with db:
            db.execute("""CREATE TABLE IF NOT EXISTS analyses (
                id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                payload TEXT NOT NULL
            )""")
            yield db
    finally:
        db.close()
