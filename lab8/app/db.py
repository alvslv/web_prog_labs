import sqlite3
from pathlib import Path

from app.config import settings

MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    return conn


def apply_migrations() -> None:
    """Применяет SQL-миграции из папки migrations/ по порядку.
    Таблица migrations помнит, какие уже применены — повторно не выполняются."""
    conn = get_connection()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS migrations (name TEXT PRIMARY KEY, applied_at TEXT DEFAULT CURRENT_TIMESTAMP)"
    )
    applied = {row[0] for row in conn.execute("SELECT name FROM migrations").fetchall()}
    for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
        if path.name not in applied:
            conn.executescript(path.read_text())
            conn.execute("INSERT INTO migrations (name) VALUES (?)", (path.name,))
            conn.commit()
    conn.close()
