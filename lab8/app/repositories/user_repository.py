import sqlite3


class UserRepository:
    """Доступ к данным. Все запросы параметризованные — защита от SQL-инъекций."""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def list(self) -> list[dict]:
        rows = self.conn.execute("SELECT id, name, email, age, role FROM users").fetchall()
        return [dict(r) for r in rows]

    def get(self, user_id: int) -> dict | None:
        row = self.conn.execute(
            "SELECT id, name, email, age, role FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        return dict(row) if row else None

    def get_by_email(self, email: str) -> dict | None:
        row = self.conn.execute(
            "SELECT id, name, email, age, role, password_hash FROM users WHERE email = ?", (email,)
        ).fetchone()
        return dict(row) if row else None

    def create(self, name: str, email: str, age: int, password_hash: str) -> dict:
        cur = self.conn.execute(
            "INSERT INTO users (name, email, age, password_hash) VALUES (?, ?, ?, ?)",
            (name, email, age, password_hash),
        )
        self.conn.commit()
        return self.get(cur.lastrowid)

    def update_profile(self, user_id: int, name: str, age: int) -> dict | None:
        self.conn.execute(
            "UPDATE users SET name = ?, age = ? WHERE id = ?", (name, age, user_id)
        )
        self.conn.commit()
        return self.get(user_id)
