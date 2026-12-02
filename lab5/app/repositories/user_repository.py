import sqlite3


class UserRepository:
    """Доступ к данным. Только SQL-запросы, никакой бизнес-логики.
    Все запросы параметризованные (?, ...) — защита от SQL-инъекций."""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def list(self) -> list[dict]:
        rows = self.conn.execute("SELECT id, name, email, age FROM users").fetchall()
        return [dict(r) for r in rows]

    def get(self, user_id: int) -> dict | None:
        row = self.conn.execute(
            "SELECT id, name, email, age FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        return dict(row) if row else None

    def get_by_email(self, email: str) -> dict | None:
        row = self.conn.execute(
            "SELECT id, name, email, age FROM users WHERE email = ?", (email,)
        ).fetchone()
        return dict(row) if row else None

    def create(self, name: str, email: str, age: int) -> dict:
        cur = self.conn.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)", (name, email, age)
        )
        self.conn.commit()
        return self.get(cur.lastrowid)

    def update(self, user_id: int, name: str, email: str, age: int) -> dict | None:
        self.conn.execute(
            "UPDATE users SET name = ?, email = ?, age = ? WHERE id = ?",
            (name, email, age, user_id),
        )
        self.conn.commit()
        return self.get(user_id)

    def delete(self, user_id: int) -> None:
        self.conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
        self.conn.commit()
